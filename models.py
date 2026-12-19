"""
models.py - Database tables, defined as Python classes (the "ORM" way).

Flask-SQLAlchemy turns each class into a table and each attribute into a
column, so we can write Job.query.filter_by(...) instead of raw SQL.
The same code works on SQLite (local) and PostgreSQL (Neon).
"""
from datetime import date

from flask_sqlalchemy import SQLAlchemy

# One shared database object. app.py connects it to the Flask app.
db = SQLAlchemy()


class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    industry = db.Column(db.String(80))
    location = db.Column(db.String(80))
    website = db.Column(db.String(200))
    hr_name = db.Column(db.String(120))
    hr_email = db.Column(db.String(200))
    description = db.Column(db.Text)

    # One company has many jobs. `backref` adds a `job.company` attribute too.
    jobs = db.relationship("Job", backref="company", lazy=True)


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    # Foreign key: every job points at the company that posted it.
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    location = db.Column(db.String(80))
    job_type = db.Column(db.String(20))           # "internship" or "full-time"
    experience_level = db.Column(db.String(20))   # "fresher", "junior" or "mid"
    required_skills = db.Column(db.Text)          # comma-separated, e.g. "python, sql, git"
    description = db.Column(db.Text)
    posted_date = db.Column(db.Date, default=date.today)

    def skill_list(self):
        """Turn the comma-separated text into a clean list of lowercase skills."""
        return [s.strip().lower() for s in (self.required_skills or "").split(",") if s.strip()]


class Skill(db.Model):
    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)  # canonical name, e.g. "javascript"
    aliases = db.Column(db.Text)  # other spellings, comma-separated, e.g. "js, ecmascript"

    def alias_list(self):
        return [a.strip().lower() for a in (self.aliases or "").split(",") if a.strip()]
