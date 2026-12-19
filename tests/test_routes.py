"""
End-to-end tests of the Flask routes using Flask's test client
(a fake browser) and an in-memory database.
"""
import io
import os

import pytest

from app import create_app
from config import TestConfig
from models import Company, Job, Skill, db
from tests.test_resume_parser import write_pdf


@pytest.fixture
def client(tmp_path):
    class Cfg(TestConfig):
        UPLOAD_FOLDER = str(tmp_path / "uploads")

    app = create_app(Cfg)
    with app.app_context():
        for name, aliases in [("Python", ""), ("SQL", ""), ("Flask", ""),
                              ("JavaScript", "js"), ("Docker", "")]:
            db.session.add(Skill(name=name, aliases=aliases))
        co = Company(name="TestCo", location="Pune", hr_name="Riya",
                     hr_email="hr@testco.example.com")
        db.session.add(co)
        db.session.flush()
        db.session.add(Job(company_id=co.id, title="Python Intern", location="Pune",
                           job_type="internship", experience_level="fresher",
                           required_skills="Python, SQL, Flask, Docker"))
        db.session.commit()
    app.upload_dir = Cfg.UPLOAD_FOLDER
    with app.test_client() as c:
        c.app = app
        yield c


def upload(client, tmp_path, text="Skills: Python, SQL and Flask. Built a REST app.", filename="cv.pdf"):
    pdf = tmp_path / "cv.pdf"
    write_pdf(pdf, text)
    data = {"name": "Asha", "email": "asha@example.com", "location": "Any", "job_type": "Any",
            "resume": (io.BytesIO(pdf.read_bytes()), filename)}
    return client.post("/upload", data=data, content_type="multipart/form-data")


def test_home_page(client):
    assert b"Upload your resume" in client.get("/").data


def test_full_flow(client, tmp_path):
    resp = upload(client, tmp_path)
    assert resp.status_code == 302 and resp.location.endswith("/results")
    # The uploaded file must be deleted immediately.
    assert os.listdir(client.app.upload_dir) == []

    page = client.get("/results").data.decode()
    assert "Python Intern" in page
    assert "80%" in page  # 0.6*(3/4) + 0.4*cosine(0.866) = 0.80

    with client.session_transaction() as sess:
        assert sess["skills"] == ["Python", "SQL", "Flask"]

    # Email uses the user's name, HR name and the matched skills.
    email_page = client.get("/email/1").data.decode()
    assert "Application for Python Intern at TestCo" in email_page
    assert "Dear Riya," in email_page
    assert "Python, SQL and Flask" in email_page


def test_rematch_adds_skill_and_resolves_alias(client, tmp_path):
    upload(client, tmp_path)
    resp = client.post("/rematch", json={"skills": ["Python", "SQL", "Flask", "Docker", "js"]})
    data = resp.get_json()
    assert resp.status_code == 200
    assert data["skills"] == ["Python", "SQL", "Flask", "Docker", "JavaScript"]
    assert data["count"] == 1
    assert "100%" in data["html"]


def test_rematch_rejects_bad_input(client, tmp_path):
    upload(client, tmp_path)
    assert client.post("/rematch", json={"skills": "Python"}).status_code == 400


def test_rejects_non_pdf(client, tmp_path):
    resp = upload(client, tmp_path, filename="cv.txt")
    assert resp.status_code == 302 and resp.location.endswith("/")


def test_scanned_pdf_shows_friendly_error(client, tmp_path):
    resp = upload(client, tmp_path, text="")
    assert resp.location.endswith("/")
    with client.session_transaction() as sess:
        flashes = sess.get("_flashes", [])
    assert any("scanned" in msg for _, msg in flashes)
    assert os.listdir(client.app.upload_dir) == []


def test_results_without_upload_redirects(client):
    assert client.get("/results").status_code == 302


def test_unknown_job_is_404(client):
    assert client.get("/job/999").status_code == 404
