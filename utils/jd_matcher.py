"""
utils/jd_matcher.py
--------------------
Compares a resume against a pasted job description (JD) in two ways:

1. Skill-level diffing (the part that matters most to the user):
   which known technical/soft skills from the taxonomy appear in the
   JD, and which of those the resume already has vs. is missing.

2. Overall textual similarity using TF-IDF + cosine similarity
   (scikit-learn), which gives a general "how close is this resume's
   language to this JD's language" percentage — a rougher signal than
   the skill diff, but useful as a single headline number.

Keeping these separate (rather than only reporting one blended score)
is intentional: skill match percentage is more interpretable and
actionable, while the TF-IDF score reflects overall wording alignment
that keyword lists alone miss.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skill_database import detect_skills


def compute_skill_match(resume_text: str, jd_text: str) -> dict:
    """
    Determine which skills mentioned in the JD are present vs. missing
    in the resume.

    Returns:
        dict: {
            "match_percentage": float,
            "matched_skills": [skills present in both],
            "missing_skills": [skills in JD but not in resume],
        }
    """
    resume_skills = set(detect_skills(resume_text)["all_matched"])
    jd_skills = set(detect_skills(jd_text)["all_matched"])

    if not jd_skills:
        # JD didn't mention any recognized skills from the taxonomy —
        # can't compute a meaningful percentage.
        return {
            "match_percentage": 0.0,
            "matched_skills": [],
            "missing_skills": [],
        }

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)

    match_percentage = round((len(matched) / len(jd_skills)) * 100, 1)

    return {
        "match_percentage": match_percentage,
        "matched_skills": matched,
        "missing_skills": missing,
    }


def compute_text_similarity(resume_text: str, jd_text: str) -> float:
    """
    Compute overall textual similarity between resume and JD using
    TF-IDF vectorization + cosine similarity.

    Returns:
        float: Similarity percentage (0-100).
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        return round(similarity * 100, 1)
    except ValueError:
        # Happens if, after stopword removal, one document has zero
        # meaningful tokens (e.g. JD pasted was just whitespace/symbols).
        return 0.0


def match_resume_to_jd(resume_text: str, jd_text: str) -> dict:
    """
    Full JD match report combining skill-level diffing and overall
    text similarity.

    Returns:
        dict: {
            "skill_match_percentage": float,
            "text_similarity_percentage": float,
            "matched_skills": list,
            "missing_skills": list,
        }
    """
    skill_result = compute_skill_match(resume_text, jd_text)
    text_similarity = compute_text_similarity(resume_text, jd_text)

    return {
        "skill_match_percentage": skill_result["match_percentage"],
        "text_similarity_percentage": text_similarity,
        "matched_skills": skill_result["matched_skills"],
        "missing_skills": skill_result["missing_skills"],
    }
