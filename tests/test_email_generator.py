"""Tests for email_generator.py."""
from matcher.email_generator import generate_email


def test_fills_template():
    email = generate_email("Asha", "asha@example.com", ["Python", "SQL", "Git", "Flask"],
                           "Backend Intern", "FinNest", "Arjun Kapoor")
    assert email["subject"] == "Application for Backend Intern at FinNest"
    assert email["body"].startswith("Dear Arjun Kapoor,")
    # Only the top 3 skills are mentioned, joined naturally.
    assert "experience with Python, SQL and Git," in email["body"]
    assert "Flask" not in email["body"]
    assert email["body"].rstrip().endswith("Asha\nasha@example.com")


def test_handles_few_or_no_skills():
    one = generate_email("A", "a@example.com", ["Python"], "Dev", "Co", "HR")
    assert "experience with Python, which" in one["body"]
    none = generate_email("A", "a@example.com", [], "Dev", "Co", "")
    assert "Dear Hiring Manager," in none["body"]
    assert "eager to learn" in none["body"]
