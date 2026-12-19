"""
Tests for skill_extractor.py.  Run all tests with:  pytest
"""
from matcher.skill_extractor import extract_skills

# A tiny skill list in the same (name, aliases) shape the database provides.
SKILLS = [
    ("Python", "python3"),
    ("Java", "core java"),
    ("JavaScript", "js, ecmascript"),
    ("SQL", ""),
    ("MySQL", ""),
    ("C++", "cpp"),
    ("C#", "c sharp"),
    (".NET", "dotnet"),
    ("Node.js", "nodejs"),
    ("Machine Learning", "ml"),
    ("React", "reactjs"),
    ("React Native", ""),
    ("Git", ""),
    ("GitHub", ""),
]


def test_finds_simple_skills_case_insensitive():
    text = "Skills: PYTHON, sql and Git."
    assert extract_skills(text, SKILLS) == ["Python", "SQL", "Git"]


def test_aliases_map_to_canonical_name():
    text = "Built dashboards in JS and trained ML models."
    found = extract_skills(text, SKILLS)
    assert "JavaScript" in found
    assert "Machine Learning" in found


def test_word_boundaries_prevent_partial_matches():
    # "java" must not match inside "javascript", "sql" not inside "mysql",
    # "git" not inside "github".
    found = extract_skills("Worked with JavaScript, MySQL and GitHub.", SKILLS)
    assert "Java" not in found
    assert "SQL" not in found
    assert "Git" not in found
    assert set(found) == {"JavaScript", "MySQL", "GitHub"}


def test_symbols_in_skill_names():
    found = extract_skills("Languages: C++, C#; frameworks: .NET and Node.js", SKILLS)
    assert {"C++", "C#", ".NET", "Node.js"} <= set(found)
    # "js" inside "node.js" must not count as JavaScript.
    assert "JavaScript" not in found


def test_multi_word_skill_across_line_break():
    found = extract_skills("Interested in machine\nlearning research", SKILLS)
    assert found == ["Machine Learning"]


def test_results_are_unique():
    found = extract_skills("python Python PYTHON python3", SKILLS)
    assert found == ["Python"]


def test_empty_text_returns_empty_list():
    assert extract_skills("", SKILLS) == []
    assert extract_skills(None, SKILLS) == []
