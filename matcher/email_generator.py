"""
email_generator.py - Fill an email template for a job application.

The app NEVER sends email. It only builds the text; the user copies it or
opens it in their own email app via a mailto: link.
"""

SUBJECT_TEMPLATE = "Application for {job_title} at {company}"

BODY_TEMPLATE = """Dear {hr_name},

I came across the {job_title} opening at {company} and I'm excited to apply. {skills_sentence}

I enjoy learning quickly and working in small teams, and I'd love the chance to contribute to {company}. I have attached my resume for your review and would be happy to discuss how I can help.

Thank you for your time and consideration.

Best regards,
{user_name}
{user_email}"""


def _join_skills(skills):
    """['A'] -> 'A';  ['A','B'] -> 'A and B';  ['A','B','C'] -> 'A, B and C'."""
    if len(skills) <= 1:
        return "".join(skills)
    return ", ".join(skills[:-1]) + " and " + skills[-1]


def _skills_sentence(skills):
    top = list(skills)[:3]  # the top 3 matched skills
    if not top:
        return "I'm eager to learn the skills this role needs and grow with your team."
    return ("I have hands-on experience with %s, which match the role well."
            % _join_skills(top))


def generate_email(user_name, user_email, matched_skills, job_title, company, hr_name):
    """Return a dict with 'subject' and 'body' ready to show in the preview page."""
    values = {
        "user_name": user_name or "Your Name",
        "user_email": user_email or "your.email@example.com",
        "job_title": job_title,
        "company": company,
        "hr_name": hr_name or "Hiring Manager",
        "skills_sentence": _skills_sentence(matched_skills),
    }
    return {
        "subject": SUBJECT_TEMPLATE.format(**values),
        "body": BODY_TEMPLATE.format(**values),
    }
