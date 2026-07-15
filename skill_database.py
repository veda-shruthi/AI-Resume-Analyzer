"""
skill_database.py
------------------
Loads the categorized skill taxonomy (data/skills.json) and provides
utilities to detect which skills are present in a given block of text.

Detection is done with word-boundary regex matching rather than naive
substring search, so "r" doesn't match inside "regression" and
"c" doesn't match inside "communication".
"""

import json
import re
from pathlib import Path

# Path to the skill taxonomy, resolved relative to this file so the app
# works regardless of the current working directory it's launched from.
SKILLS_JSON_PATH = Path(__file__).resolve().parent / "data" / "skills.json"


def load_skill_database() -> dict:
    """
    Load the categorized skill database from disk.

    Returns:
        dict: {category_name: [skill1, skill2, ...]}
    """
    with open(SKILLS_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _build_flat_skill_list(skill_db: dict) -> list:
    """
    Flatten the categorized skill database into a single list of
    (skill, category) tuples for easy lookup during detection.
    """
    flat = []
    for category, skills in skill_db.items():
        for skill in skills:
            flat.append((skill, category))
    return flat


def _compile_skill_pattern(skill: str) -> re.Pattern:
    """
    Build a case-insensitive, word-boundary-safe regex for a skill.

    Special characters in skill names (e.g. "c++", "c#", "node.js")
    are escaped so they don't break the regex, but we still need
    custom boundary handling since \\b doesn't work well around
    symbols like '+' and '#'.
    """
    escaped = re.escape(skill.lower())
    # Use lookaround boundaries instead of \b so skills containing
    # punctuation (c++, c#, .net) still match correctly. The trailing
    # lookahead also excludes '+' and '#' so a bare "c" doesn't get
    # falsely matched inside "c++" or "c#" (those have their own
    # explicit entries in the taxonomy and match separately).
    # An optional trailing 's' is allowed so plurals like "APIs"
    # still match "api".
    pattern = r"(?<![a-zA-Z0-9]){}s?(?![a-zA-Z0-9+#])".format(escaped)
    return re.compile(pattern, re.IGNORECASE)


def detect_skills(text: str) -> dict:
    """
    Detect which skills from the taxonomy appear in the given text.

    Args:
        text (str): Raw resume text (already extracted from PDF).

    Returns:
        dict: {
            "matched_by_category": {category: [skills found]},
            "all_matched": [flat list of all matched skills],
        }
    """
    if not text:
        return {"matched_by_category": {}, "all_matched": []}

    skill_db = load_skill_database()
    text_lower = text.lower()

    matched_by_category = {}
    all_matched = []

    for category, skills in skill_db.items():
        found_in_category = []
        for skill in skills:
            pattern = _compile_skill_pattern(skill)
            if pattern.search(text_lower):
                found_in_category.append(skill)

        if found_in_category:
            matched_by_category[category] = sorted(found_in_category)
            all_matched.extend(found_in_category)

    return {
        "matched_by_category": matched_by_category,
        "all_matched": sorted(set(all_matched)),
    }


def get_all_known_skills() -> list:
    """
    Convenience function returning every skill in the taxonomy as a
    flat, lowercase list. Used by the JD matcher to restrict matching
    to recognized technical/soft skills rather than arbitrary words.
    """
    skill_db = load_skill_database()
    all_skills = []
    for skills in skill_db.values():
        all_skills.extend(s.lower() for s in skills)
    return all_skills
