"""
Tests for job_matcher.py.  Run all tests with:  pytest
"""
from datetime import date

from matcher.job_matcher import match_jobs


def make_job(job_id, skills, location="Pune", job_type="internship", posted=date(2026, 1, 1)):
    """Build a job dict in the shape app.py passes to match_jobs()."""
    return {"id": job_id, "title": "Job %d" % job_id, "company": "Co",
            "location": location, "job_type": job_type,
            "skills": skills, "posted_date": posted}


JOBS = [
    make_job(1, ["Python", "SQL", "Flask"]),
    make_job(2, ["Java", "Spring Boot", "MySQL"]),
    make_job(3, ["Python", "Machine Learning", "Pandas", "NumPy"], location="Bengaluru"),
    make_job(4, ["Python", "Git"], location="Remote", job_type="full-time"),
]


def test_best_match_comes_first():
    results = match_jobs(["python", "sql", "flask"], JOBS)
    assert results[0]["id"] == 1
    assert results[0]["score"] == 100  # every required skill matched


def test_scores_are_sorted_descending():
    results = match_jobs(["Python", "SQL"], JOBS)
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_jobs_with_no_common_skills_are_dropped():
    results = match_jobs(["Python"], JOBS)
    assert 2 not in [r["id"] for r in results]  # the Java job shares nothing


def test_matched_and_missing_skills():
    result = match_jobs(["Python", "Pandas"], JOBS, location="Bengaluru")[0]
    assert result["id"] == 3
    assert result["matched_skills"] == ["Python", "Pandas"]
    assert result["missing_skills"] == ["Machine Learning", "NumPy"]
    assert result["overlap"] == 0.5


def test_score_formula():
    result = match_jobs(["Python", "Pandas"], JOBS, location="Bengaluru")[0]
    expected = round((0.6 * result["overlap"] + 0.4 * result["cosine"]) * 100)
    assert result["score"] == expected


def test_location_filter_keeps_remote_jobs():
    ids = [r["id"] for r in match_jobs(["Python"], JOBS, location="Pune")]
    assert 1 in ids        # in Pune
    assert 4 in ids        # remote, open to everyone
    assert 3 not in ids    # Bengaluru only


def test_job_type_filter():
    ids = [r["id"] for r in match_jobs(["Python"], JOBS, job_type="full-time")]
    assert ids == [4]


def test_top_n_limit():
    many = [make_job(i, ["Python"]) for i in range(25)]
    assert len(match_jobs(["Python"], many)) == 10


def test_no_skills_returns_empty():
    assert match_jobs([], JOBS) == []
