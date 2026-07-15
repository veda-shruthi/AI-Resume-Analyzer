"""
utils/suggestions.py
---------------------
Turns the raw ATS score breakdown into specific, actionable
improvement suggestions — the difference between "your score is 62"
and "here's exactly what to fix."

Each rule below checks one weak area and emits a suggestion only if
that area actually needs work, so the list stays relevant instead of
showing the same 10 generic tips to every resume.
"""

IMPACT_KEYWORDS = [
    "increased", "decreased", "reduced", "improved", "optimized",
    "achieved", "%", "percent",
]


def generate_suggestions(text: str, ats_result: dict, candidate_info: dict) -> list:
    """
    Generate a prioritized list of improvement suggestions.

    Args:
        text (str): Raw resume text.
        ats_result (dict): Output of ats.calculate_ats_score.
        candidate_info (dict): Output of parser.extract_candidate_info.

    Returns:
        list[str]: Suggestions, most impactful first.
    """
    text_lower = text.lower()
    breakdown = ats_result["breakdown"]
    max_breakdown = ats_result["max_breakdown"]
    suggestions = []

    # --- Contact info ---
    if not candidate_info.get("email"):
        suggestions.append(
            "Add a professional email address near the top of your resume — "
            "ATS systems and recruiters both look for it first."
        )
    if not candidate_info.get("phone"):
        suggestions.append("Add a phone number so recruiters can reach you directly.")

    # --- GitHub / LinkedIn presence ---
    if "github" not in text_lower:
        suggestions.append(
            "Add your GitHub profile link — for a CS resume, it's often the "
            "first thing a recruiter checks after your project section."
        )
    if "linkedin" not in text_lower:
        suggestions.append("Add your LinkedIn profile link for professional visibility.")

    # --- Skills ---
    if breakdown["Skills"] < max_breakdown["Skills"] * 0.5:
        suggestions.append(
            "List more of your technical skills explicitly (languages, "
            "frameworks, tools) — vague phrases like 'various technologies' "
            "don't get picked up by ATS keyword scans."
        )

    # --- Projects ---
    if breakdown["Projects"] == 0:
        suggestions.append(
            "Add a dedicated Projects section — for students without full-time "
            "experience, this is usually the most heavily weighted section."
        )
    else:
        # Projects section exists — check if it actually names technologies.
        if not any(kw in text_lower for kw in ["using", "built with", "stack"]):
            suggestions.append(
                "Explicitly mention the technologies used in each project "
                "(e.g. 'Built with React, Node.js, and MongoDB') rather than "
                "just describing what the project does."
            )

    # --- Experience ---
    if breakdown["Experience"] == 0:
        suggestions.append(
            "If you've done any internship, freelance work, or research "
            "assistantship, add it under an Experience section — even short "
            "or unpaid roles count."
        )

    # --- Certifications ---
    if breakdown["Certifications"] == 0:
        suggestions.append(
            "Include any certifications (even in-progress ones) in a dedicated "
            "Certifications section — they're an easy way to add credibility."
        )

    # --- Measurable achievements / impact language ---
    impact_hits = sum(1 for kw in IMPACT_KEYWORDS if kw in text_lower)
    if impact_hits < 2:
        suggestions.append(
            "Add measurable achievements using numbers or percentages "
            "(e.g. 'Reduced page load time by 30%') instead of only "
            "describing responsibilities — this is one of the highest-impact "
            "changes you can make."
        )

    # --- Resume length ---
    word_count = len(text.split())
    if word_count < 150:
        suggestions.append(
            "Your resume looks too short — expand on your projects and "
            "skills with more specific detail."
        )
    elif word_count > 1200:
        suggestions.append(
            "Your resume looks long for a student/entry-level profile — "
            "trim it to the most relevant, recent, and impactful content."
        )

    # --- Education ---
    if breakdown["Education"] == 0:
        suggestions.append(
            "Add an Education section with your degree, institution, and CGPA."
        )

    # If everything looks solid, say so instead of forcing filler advice.
    if not suggestions:
        suggestions.append(
            "Your resume covers all major sections well. Focus next on "
            "tailoring keywords to each specific job description you apply to."
        )

    return suggestions
