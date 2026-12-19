"""
job_matcher.py - Rank jobs by how well they fit the user's skills.

Two scores are combined:
  overlap = (skills the user has that the job needs) / (skills the job needs)
  cosine  = cosine similarity between TF-IDF vectors of the two skill lists
  final   = 0.6 * overlap + 0.4 * cosine          (shown as a percentage)

Why TF-IDF? It gives rare skills (e.g. "PyTorch") more weight than skills
that almost every job lists (e.g. "Git"), so a match on a rare skill counts more.

This module never touches the database: app.py passes in plain dicts.
Each job dict needs: id, title, company, location, job_type, skills (list),
posted_date. Anything else is passed through untouched.
"""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

OVERLAP_WEIGHT = 0.6
COSINE_WEIGHT = 0.4


def _normalise(skills):
    """Lowercase + strip, so 'Python ' and 'python' are the same skill."""
    return [s.strip().lower() for s in skills if s and s.strip()]


def _passes_filters(job, location, job_type):
    """True if the job fits the user's location and job-type choices."""
    if job_type and job_type != "Any" and job["job_type"] != job_type:
        return False
    if location and location != "Any":
        # Remote jobs are open to everyone, whatever city they picked.
        if job["location"] not in (location, "Remote"):
            return False
    return True


def match_jobs(user_skills, jobs, location="Any", job_type="Any", top_n=10):
    """Return up to `top_n` matching jobs, best first, each with score details."""
    user = _normalise(user_skills)
    candidates = [j for j in jobs if _passes_filters(j, location, job_type)]
    if not user or not candidates:
        return []

    job_skill_lists = [_normalise(j["skills"]) for j in candidates]

    # analyzer=lambda: each "document" is already a list of skill tokens, so we
    # tell scikit-learn to use it as-is instead of splitting text into words.
    # This keeps multi-word skills like "machine learning" as ONE token.
    vectorizer = TfidfVectorizer(analyzer=lambda skill_list: skill_list)
    # fit = learn the vocabulary and IDF weights from the JOBS only. Then the
    # user's list is transformed with those weights, so a user skill that no
    # job asks for (e.g. "Blender") is simply ignored instead of lowering scores.
    job_vectors = vectorizer.fit_transform(job_skill_lists)
    user_vector = vectorizer.transform([user])
    cosines = cosine_similarity(user_vector, job_vectors)[0]

    user_set = set(user)
    results = []
    for job, required, cos in zip(candidates, job_skill_lists, cosines):
        if not required:
            continue
        # Keep the job's original spelling (e.g. "Machine Learning") for display.
        matched = [s for s in job["skills"] if s.strip().lower() in user_set]
        missing = [s for s in job["skills"] if s.strip().lower() not in user_set]
        overlap = len(matched) / len(required)
        score = OVERLAP_WEIGHT * overlap + COSINE_WEIGHT * float(cos)
        if score <= 0:
            continue  # nothing in common: don't show it
        result = dict(job)
        result.update(
            matched_skills=matched,
            missing_skills=missing,
            overlap=round(overlap, 3),
            cosine=round(float(cos), 3),
            score=round(score * 100),  # percentage, e.g. 72
        )
        results.append(result)

    # Best score first; newer jobs win ties.
    results.sort(key=lambda r: (r["score"], str(r.get("posted_date", ""))), reverse=True)
    return results[:top_n]
