"""
app.py - The Flask web app: routes (URLs) that connect the pages to the
matcher package and the database.

Flow:  /  (upload form)  ->  POST /upload  ->  /results  ->  /job/<id>
                                                   |            |
                                          POST /rematch    /email/<id>

User data (name, email, skills, filters) lives in the Flask session (a signed
cookie in the browser), never in the database.
"""
import os
import uuid
from datetime import date

from flask import (Flask, abort, flash, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.utils import secure_filename

from config import Config
from matcher.email_generator import generate_email
from matcher.job_matcher import match_jobs
from matcher.resume_parser import ResumeParseError, extract_text
from matcher.skill_extractor import extract_skills
from models import Job, Skill, db

MAX_SKILLS = 50          # stop anyone stuffing the session cookie
MAX_SKILL_LENGTH = 40


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def allowed_file(filename):
    """Only accept names ending in .pdf (checked again by pdfplumber later)."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in Config.ALLOWED_EXTENSIONS


def skills_from_db():
    """All skills as (name, aliases) pairs, the shape skill_extractor expects."""
    return [(s.name, s.aliases or "") for s in Skill.query.order_by(Skill.id).all()]


def canonical_skill_lookup():
    """Map every lowercase name/alias to its canonical name: 'js' -> 'JavaScript'."""
    lookup = {}
    for skill in Skill.query.all():
        lookup[skill.name.lower()] = skill.name
        for alias in skill.alias_list():
            lookup.setdefault(alias, skill.name)
    return lookup


def clean_skill_list(raw_skills):
    """Validate skills sent from the browser: strings only, trimmed, canonical, unique."""
    lookup = canonical_skill_lookup()
    cleaned, seen = [], set()
    for item in raw_skills:
        if not isinstance(item, str):
            continue
        text = " ".join(item.split())[:MAX_SKILL_LENGTH]  # collapse spaces + cap length
        if not text:
            continue
        name = lookup.get(text.lower(), text)  # unknown skills are kept as typed
        if name.lower() not in seen:
            seen.add(name.lower())
            cleaned.append(name)
    return cleaned[:MAX_SKILLS]


def job_to_dict(job):
    """Turn a Job row into the plain dict job_matcher works with."""
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company.name,
        "location": job.location,
        "job_type": job.job_type,
        "experience_level": job.experience_level,
        "skills": [s.strip() for s in (job.required_skills or "").split(",") if s.strip()],
        "posted_date": job.posted_date,
    }


def run_matching(skills):
    """Match the given skills against every job, using the filters in the session."""
    jobs = [job_to_dict(j) for j in Job.query.all()]
    return match_jobs(skills, jobs,
                      location=session.get("location", "Any"),
                      job_type=session.get("job_type", "Any"))


def split_skills_for_job(job):
    """(matched, missing) skills for one job, based on the skills in the session."""
    user = {s.lower() for s in session.get("skills", [])}
    required = job_to_dict(job)["skills"]
    matched = [s for s in required if s.lower() in user]
    missing = [s for s in required if s.lower() not in user]
    return matched, missing


# ---------------------------------------------------------------------------
# App factory: builds and configures the app. Tests call it with TestConfig.
# ---------------------------------------------------------------------------
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)
    with app.app_context():
        db.create_all()  # creates missing tables; never deletes data

    @app.context_processor
    def inject_globals():
        """Variables available in every template."""
        return {"current_year": date.today().year}

    @app.template_filter("nice_date")
    def nice_date(value):
        return value.strftime("%d %b %Y") if value else ""

    # ------------------------------------------------------------------ pages
    @app.route("/")
    def index():
        return render_template("index.html",
                               locations=app.config["LOCATIONS"],
                               job_types=app.config["JOB_TYPES"],
                               form=session)  # pre-fill name/email if known

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/upload", methods=["POST"])
    def upload():
        name = request.form.get("name", "").strip()[:100]
        email = request.form.get("email", "").strip()[:200]
        location = request.form.get("location", "Any")
        job_type = request.form.get("job_type", "Any")
        file = request.files.get("resume")

        # --- Server-side validation (never trust the browser's checks alone) ---
        if not name or "@" not in email:
            flash("Please enter your name and a valid email address.", "danger")
            return redirect(url_for("index"))
        if location not in app.config["LOCATIONS"]:
            location = "Any"
        if job_type not in app.config["JOB_TYPES"]:
            job_type = "Any"
        if not file or file.filename == "":
            flash("Please choose a resume PDF to upload.", "danger")
            return redirect(url_for("index"))
        if not allowed_file(file.filename):
            flash("Only PDF files are accepted.", "danger")
            return redirect(url_for("index"))

        # secure_filename strips things like "../" so nobody can write outside
        # the uploads folder; the random prefix stops two users clashing.
        filename = "%s_%s" % (uuid.uuid4().hex, secure_filename(file.filename))
        path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(path)
        try:
            text = extract_text(path)
        except ResumeParseError as err:
            flash(str(err), "danger")
            return redirect(url_for("index"))
        finally:
            # Always delete the resume straight away, success or failure.
            if os.path.exists(path):
                os.remove(path)

        skills = extract_skills(text, skills_from_db())

        # Store everything about the user in the session, not the database.
        session.update(name=name, email=email, location=location,
                       job_type=job_type, skills=skills)

        if skills:
            flash("Resume processed! We found %d skills." % len(skills), "success")
        else:
            flash("We couldn't spot any known skills. Add some below to see matches.", "warning")
        return redirect(url_for("results"))

    @app.route("/results")
    def results():
        if "skills" not in session:
            flash("Upload your resume first to see matches.", "info")
            return redirect(url_for("index"))
        skills = session["skills"]
        return render_template("results.html",
                               skills=skills,
                               matches=run_matching(skills),
                               all_skills=[name for name, _ in skills_from_db()])

    @app.route("/rematch", methods=["POST"])
    def rematch():
        """JSON endpoint used by main.js after the user edits their skills."""
        if "skills" not in session:
            return jsonify(error="Your session expired. Please upload your resume again."), 400
        data = request.get_json(silent=True) or {}
        if not isinstance(data.get("skills"), list):
            return jsonify(error="Expected a JSON body like {\"skills\": [...]}."), 400

        skills = clean_skill_list(data["skills"])
        session["skills"] = skills
        matches = run_matching(skills)
        return jsonify(
            skills=skills,
            count=len(matches),
            # Re-use the same Jinja partial as the results page, so the card
            # HTML is defined in exactly one place.
            html=render_template("_job_cards.html", matches=matches),
        )

    @app.route("/job/<int:job_id>")
    def job_detail(job_id):
        job = db.session.get(Job, job_id) or abort(404)
        matched, missing = split_skills_for_job(job)
        return render_template("job_detail.html", job=job, matched=matched,
                               missing=missing, has_session="skills" in session)

    @app.route("/email/<int:job_id>")
    def email_preview(job_id):
        job = db.session.get(Job, job_id) or abort(404)
        if "name" not in session:
            flash("Upload your resume first so we can personalise your email.", "info")
            return redirect(url_for("index"))
        matched, _ = split_skills_for_job(job)
        email = generate_email(session["name"], session["email"], matched,
                               job.title, job.company.name, job.company.hr_name)
        return render_template("email_preview.html", job=job, email=email)

    # --------------------------------------------------------------- errors
    @app.errorhandler(413)
    def too_large(_error):
        """Flask raises 413 when an upload is bigger than MAX_CONTENT_LENGTH."""
        flash("That file is too large. The maximum size is 5 MB.", "danger")
        return redirect(url_for("index"))

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    return app


# `flask run` and `gunicorn app:app` both look for this variable.
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
