"""
skill_extractor.py - Find known skills (and their aliases) inside resume text.

Input:  the resume text + a list of skills from the database.
Output: a unique list of canonical skill names, e.g. ["Python", "SQL", "Git"].

This module does not touch the database itself; app.py passes the skills in.
That keeps it easy to test with a hand-made skill list.
"""
import re

# Characters that count as "part of a word" for skill names. We include + # .
# so that "C++", "C#" and ".NET" work, and so "js" is not found inside "node.js".
_WORD_CHARS = "a-z0-9+#"


def _term_to_regex(term):
    """
    Build a regex for one skill spelling, e.g. "machine learning".

    (?<![...])  -> the character BEFORE must not be a letter/digit/+/#/.
    (?![...])   -> the character AFTER must not be a letter/digit/+/#
    These act like \\b (word boundary) but also work for C++ and .NET,
    where \\b fails because + # . are not "word" characters.
    """
    escaped = re.escape(term.lower())
    # Allow any whitespace (spaces, newlines) between words of multi-word skills.
    escaped = escaped.replace(r"\ ", r"\s+").replace(" ", r"\s+")
    return r"(?<![%s.])%s(?![%s])" % (_WORD_CHARS, escaped, _WORD_CHARS)


def build_patterns(skills):
    """
    Compile one regex per skill that matches its name OR any alias.

    `skills` is a list of (name, aliases) pairs, where aliases is either a
    list or a comma-separated string. Returns a list of (name, pattern).
    """
    patterns = []
    for name, aliases in skills:
        if isinstance(aliases, str):
            aliases = [a.strip() for a in aliases.split(",")]
        terms = [name] + [a for a in aliases if a]
        # Longest spellings first, so "react native" is tried before "react".
        terms.sort(key=len, reverse=True)
        regex = "|".join(_term_to_regex(t) for t in terms)
        patterns.append((name, re.compile(regex)))
    return patterns


def extract_skills(text, skills):
    """Return the unique canonical skill names found in `text`."""
    text = (text or "").lower()
    found = []
    for name, pattern in build_patterns(skills):
        if pattern.search(text) and name not in found:
            found.append(name)
    return found
