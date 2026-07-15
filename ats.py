"""
ats.py
------
Core ATS (Applicant Tracking System) scoring engine.

The score is built from 8 weighted components rather than a single
black-box number, because:
  1. It mirrors how real ATS/recruiter screening tools reason about
     resumes (section-by-section, not holistically).
  2. It lets the dashboard show *why* a resume scored the way it did,
     which is the actual value of this feature over just printing
     a number.

Weights were chosen based on which sections most commonly cause
resumes to get filtered out at the shortlisting stage: missing
contact info or a wall of text with no measurable content scores
low; a resume with clear sections, quantifiable projects, and
detected skills scores high.
"""

import re

from skill_database import detect_skills

# Component weights — must sum to 100.
WEIGHTS = {
    "contact_info": 10,
    "skills": 20,
    "education": 10,
    "projects": 15,
    "experience": 15,
    "certifications": 10,
    "resume_length": 10,
    "keywords": 10,
}

# Section header keywords used to detect whether a resume contains
# each section at all. Matching is case-insensitive and looks for
# these as whole words/phrases, not section formatting, since resume
# layouts vary too much to rely on font size or bold detection from
# plain extracted text.
SECTION_KEYWORDS = {
    "education": ["education", "academic background", "qualification"],
    "projects": ["projects", "personal projects", "academic projects"],
    "experience": ["experience", "internship", "work history", "employment"],
    "certifications": ["certification", "certifications", "certificate", "licenses"],
}

# Words that signal quantifiable, achievement-oriented writing —
# the kind of language ATS/recruiter guides consistently recommend
# over vague duty descriptions.
IMPACT_KEYWORDS = [
    "increased", "decreased", "reduced", "improved", "optimized",
    "achieved", "built", "developed", "designed", "implemented",
    "led", "managed", "automated", "launched", "delivered",
    "%", "percent",
]

# General resume "quality" keywords that ATS systems commonly scan
# for regardless of role/domain.
GENERAL_KEYWORDS = [
    "github", "linkedin", "portfolio", "team", "collaborated",
    "problem solving", "communication",
]


def _score_contact_info(candidate_info: dict) -> float:
    """Full marks only if name, email, AND phone are all present."""
    fields_present = sum(
        1 for value in candidate_info.values() if value and value != "Not Found"
    )
    return WEIGHTS["contact_info"] * (fields_present / 3)


def _score_skills(detected_skills: dict) -> float:
    """
    Scaled score based on number of distinct technical skills found,
    capped at a reasonable ceiling (12+ skills = full marks) so the
    score isn't dominated by resumes that just list every buzzword.
    """
    skill_count = len(detected_skills.get("all_matched", []))
    ceiling = 12
    ratio = min(skill_count / ceiling, 1.0)
    return WEIGHTS["skills"] * ratio


def _section_present(text_lower: str, keywords: list) -> bool:
    return any(keyword in text_lower for keyword in keywords)


def _score_section(text_lower: str, section_key: str) -> float:
    """Binary-ish score: full marks if the section header is present."""
    present = _section_present(text_lower, SECTION_KEYWORDS[section_key])
    return WEIGHTS[section_key] if present else 0


def _score_resume_length(text: str) -> float:
    """
    Resumes that are too short usually lack substance; resumes that
    are extremely long (3+ pages of plain text) tend to bury key
    information. We approximate "ideal length" using word count
    since page count isn't reliable from extracted text alone.
    """
    word_count = len(text.split())

    if 300 <= word_count <= 900:
        return WEIGHTS["resume_length"]
    elif 150 <= word_count < 300 or 900 < word_count <= 1200:
        return WEIGHTS["resume_length"] * 0.6
    else:
        return WEIGHTS["resume_length"] * 0.3


def _score_keywords(text_lower: str) -> float:
    """
    Scores presence of impact/achievement language and general
    ATS-friendly keywords (GitHub, LinkedIn, etc.). This is the
    component most directly tied to the "improvement suggestions"
    feature — a resume heavy on duties and light on impact words
    scores low here.
    """
    impact_hits = sum(1 for kw in IMPACT_KEYWORDS if kw in text_lower)
    general_hits = sum(1 for kw in GENERAL_KEYWORDS if kw in text_lower)

    # Cap contributions so no single keyword list dominates.
    impact_ratio = min(impact_hits / 6, 1.0)
    general_ratio = min(general_hits / 3, 1.0)

    combined_ratio = (impact_ratio * 0.7) + (general_ratio * 0.3)
    return WEIGHTS["keywords"] * combined_ratio


def calculate_ats_score(text: str, candidate_info: dict) -> dict:
    """
    Calculate the full ATS score breakdown for a resume.

    Args:
        text (str): Raw extracted resume text.
        candidate_info (dict): Output of parser.extract_candidate_info.

    Returns:
        dict: {
            "total_score": int (0-100),
            "breakdown": {component: score, ...},
            "max_breakdown": {component: max_possible_score, ...},
        }
    """
    text_lower = text.lower()
    detected_skills = detect_skills(text)

    breakdown = {
        "Contact Information": round(_score_contact_info(candidate_info), 1),
        "Skills": round(_score_skills(detected_skills), 1),
        "Education": round(_score_section(text_lower, "education"), 1),
        "Projects": round(_score_section(text_lower, "projects"), 1),
        "Experience": round(_score_section(text_lower, "experience"), 1),
        "Certifications": round(_score_section(text_lower, "certifications"), 1),
        "Resume Length": round(_score_resume_length(text), 1),
        "Keywords & Impact": round(_score_keywords(text_lower), 1),
    }

    max_breakdown = {
        "Contact Information": WEIGHTS["contact_info"],
        "Skills": WEIGHTS["skills"],
        "Education": WEIGHTS["education"],
        "Projects": WEIGHTS["projects"],
        "Experience": WEIGHTS["experience"],
        "Certifications": WEIGHTS["certifications"],
        "Resume Length": WEIGHTS["resume_length"],
        "Keywords & Impact": WEIGHTS["keywords"],
    }

    total_score = round(sum(breakdown.values()))

    return {
        "total_score": min(total_score, 100),
        "breakdown": breakdown,
        "max_breakdown": max_breakdown,
        "detected_skills": detected_skills,
    }
