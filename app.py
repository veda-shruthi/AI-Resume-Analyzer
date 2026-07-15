"""
app.py
------
Main Streamlit entry point for the AI Resume Analyzer.

The app is organized as a single-page dashboard with sidebar
navigation between three views:
  - Upload & Analyze : upload a PDF, see extracted info + ATS score
  - JD Match          : paste a job description, see match analysis
  - About             : project overview (useful for interview demos)

State (parsed resume text, candidate info, ATS results) is kept in
st.session_state so switching between sidebar views doesn't force
the user to re-upload or re-parse the resume each time.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from parser import extract_text_from_pdf, extract_candidate_info
from ats import calculate_ats_score
from utils.suggestions import generate_suggestions
from utils.jd_matcher import match_resume_to_jd


# ----------------------------------------------------------------------
# Page configuration & global styling
# ----------------------------------------------------------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)


def load_custom_css():
    """Inject the project's custom stylesheet into the Streamlit app."""
    with open("assets/style.css", "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


load_custom_css()


# ----------------------------------------------------------------------
# Session state initialization
# ----------------------------------------------------------------------

def init_session_state():
    """Ensure all keys used across views exist before they're accessed."""
    defaults = {
        "resume_text": None,
        "candidate_info": None,
        "ats_result": None,
        "suggestions": None,
        "resume_filename": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()


# ----------------------------------------------------------------------
# Sidebar navigation
# ----------------------------------------------------------------------

with st.sidebar:
    st.markdown("## 📄 AI Resume Analyzer")
    st.caption("Parse. Score. Improve. Match.")
    st.markdown("---")

    page = st.radio(
        "Navigate",
        options=["🏠 Upload & Analyze", "🎯 JD Match", "ℹ️ About"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    if st.session_state.resume_text:
        st.success(f"Loaded: **{st.session_state.resume_filename}**")
    else:
        st.info("No resume uploaded yet.")


# ----------------------------------------------------------------------
# Shared helper: score gauge chart
# ----------------------------------------------------------------------

def render_score_gauge(score: int):
    """Render the ATS score as a Plotly gauge chart."""
    if score >= 75:
        bar_color = "#2E8B57"      # strong score — green
    elif score >= 50:
        bar_color = "#D4A017"      # moderate score — amber
    else:
        bar_color = "#C0392B"      # weak score — red

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": " / 100", "font": {"size": 40}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar": {"color": bar_color, "thickness": 0.3},
                "bgcolor": "white",
                "steps": [
                    {"range": [0, 50], "color": "#FBEAEA"},
                    {"range": [50, 75], "color": "#FDF3E0"},
                    {"range": [75, 100], "color": "#E8F5EC"},
                ],
                "threshold": {
                    "line": {"color": "#1A2E44", "width": 3},
                    "thickness": 0.75,
                    "value": score,
                },
            },
        )
    )
    fig.update_layout(height=280, margin=dict(t=10, b=10, l=20, r=20))
    st.plotly_chart(fig, use_container_width=True)


def render_breakdown_chart(breakdown: dict, max_breakdown: dict):
    """Render the ATS component breakdown as a horizontal bar chart."""
    df = pd.DataFrame(
        {
            "Component": list(breakdown.keys()),
            "Score": list(breakdown.values()),
            "Max": [max_breakdown[k] for k in breakdown.keys()],
        }
    )
    df["Percentage"] = (df["Score"] / df["Max"] * 100).round(1)

    fig = px.bar(
        df.sort_values("Percentage"),
        x="Percentage",
        y="Component",
        orientation="h",
        text="Percentage",
        color="Percentage",
        color_continuous_scale=["#C0392B", "#D4A017", "#2E8B57"],
        range_color=[0, 100],
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    fig.update_layout(
        height=350,
        margin=dict(t=10, b=10, l=10, r=10),
        xaxis_title="Score (%)",
        yaxis_title="",
        coloraxis_showscale=False,
    )
    st.plotly_chart(fig, use_container_width=True)


# ----------------------------------------------------------------------
# View: Upload & Analyze
# ----------------------------------------------------------------------

def render_upload_view():
    st.markdown("# Upload & Analyze")
    st.write(
        "Upload your resume as a PDF to get an instant ATS score, "
        "extracted details, detected skills, and improvement suggestions."
    )

    uploaded_file = st.file_uploader("Upload your resume (PDF only)", type=["pdf"])

    if uploaded_file is not None:
        with st.spinner("Extracting and analyzing your resume..."):
            text = extract_text_from_pdf(uploaded_file)

            if not text or len(text.strip()) < 20:
                st.error(
                    "Couldn't extract readable text from this PDF. "
                    "It may be a scanned image rather than a text-based PDF."
                )
                return

            candidate_info = extract_candidate_info(text)
            ats_result = calculate_ats_score(text, candidate_info)
            suggestions = generate_suggestions(text, ats_result, candidate_info)

            # Persist to session state so JD Match view can reuse it
            # without re-parsing.
            st.session_state.resume_text = text
            st.session_state.candidate_info = candidate_info
            st.session_state.ats_result = ats_result
            st.session_state.suggestions = suggestions
            st.session_state.resume_filename = uploaded_file.name

    if st.session_state.resume_text is None:
        st.markdown(
            '<div class="empty-state">📎 Upload a resume above to get started.</div>',
            unsafe_allow_html=True,
        )
        return

    # ---- Results dashboard ----
    text = st.session_state.resume_text
    info = st.session_state.candidate_info
    ats_result = st.session_state.ats_result
    suggestions = st.session_state.suggestions

    st.markdown("---")

    col_left, col_right = st.columns([1, 1.3])

    with col_left:
        st.markdown("### 🎯 ATS Score")
        render_score_gauge(ats_result["total_score"])

        st.markdown("### 👤 Candidate Details")
        detail_cols = st.columns(3)
        detail_cols[0].metric("Name", info["name"] or "Not found")
        detail_cols[1].metric("Email", "✅ Found" if info["email"] else "❌ Missing")
        detail_cols[2].metric("Phone", "✅ Found" if info["phone"] else "❌ Missing")

        if info["email"]:
            st.caption(f"📧 {info['email']}")
        if info["phone"]:
            st.caption(f"📞 {info['phone']}")

    with col_right:
        st.markdown("### 📊 Score Breakdown")
        render_breakdown_chart(ats_result["breakdown"], ats_result["max_breakdown"])

    st.markdown("---")

    col_skills, col_suggestions = st.columns([1, 1])

    with col_skills:
        st.markdown("### 🛠️ Detected Skills")
        matched_by_category = ats_result["detected_skills"]["matched_by_category"]

        if not matched_by_category:
            st.warning("No recognized technical skills were detected.")
        else:
            for category, skills in matched_by_category.items():
                st.markdown(f"**{category}**")
                st.markdown(
                    " ".join(f"`{skill}`" for skill in skills),
                )

    with col_suggestions:
        st.markdown("### 💡 Improvement Suggestions")
        for suggestion in suggestions:
            st.markdown(
                f'<div class="suggestion-card">✔ {suggestion}</div>',
                unsafe_allow_html=True,
            )

    with st.expander("📄 View extracted resume text"):
        st.text(text)


# ----------------------------------------------------------------------
# View: JD Match
# ----------------------------------------------------------------------

def render_jd_match_view():
    st.markdown("# Job Description Match")

    if st.session_state.resume_text is None:
        st.warning("Upload a resume first in the **Upload & Analyze** tab.")
        return

    st.write(
        "Paste a job description below to see how well your resume "
        "aligns with it, and which skills you're missing."
    )

    jd_text = st.text_area(
        "Paste job description here",
        height=220,
        placeholder="Paste the full job description text...",
    )

    if st.button("🔍 Analyze Match", type="primary"):
        if not jd_text.strip():
            st.error("Please paste a job description first.")
            return

        with st.spinner("Comparing resume against job description..."):
            match_result = match_resume_to_jd(st.session_state.resume_text, jd_text)

        st.markdown("---")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Skill Match", f"{match_result['skill_match_percentage']}%")
        with col2:
            st.metric(
                "Overall Text Similarity",
                f"{match_result['text_similarity_percentage']}%",
            )

        st.markdown("---")

        col_match, col_missing = st.columns(2)

        with col_match:
            st.markdown("### ✅ Skills Already Present")
            if match_result["matched_skills"]:
                st.markdown(
                    " ".join(f"`{s}`" for s in match_result["matched_skills"])
                )
            else:
                st.info("No overlapping skills detected.")

        with col_missing:
            st.markdown("### ❌ Missing Skills")
            if match_result["missing_skills"]:
                st.markdown(
                    " ".join(f"`{s}`" for s in match_result["missing_skills"])
                )
                st.caption(
                    "Consider adding these to your resume if you genuinely "
                    "have experience with them."
                )
            else:
                st.success("No missing skills detected — strong match!")


# ----------------------------------------------------------------------
# View: About
# ----------------------------------------------------------------------

def render_about_view():
    st.markdown("# About This Project")
    st.markdown(
        """
        <div style="color:#1F2937;">

        **AI Resume Analyzer** is a resume screening and improvement tool
        that combines NLP-based information extraction with a rule-based
        ATS scoring engine and TF-IDF-based job description matching.

        ### How it works
        - **Text extraction:** `pdfplumber` (primary) with a `PyPDF2` fallback
          handles layout differences across resume formats.
        - **Entity extraction:** `spaCy`'s NER model identifies the
          candidate's name; regex handles email and phone extraction.
        - **Skill detection:** a curated taxonomy of 140+ skills across
          9 categories is matched against resume text using
          boundary-safe regex (avoids false positives like "C" matching
          inside "C++").
        - **ATS scoring:** an 8-component weighted rubric scores contact
          info, skills, education, projects, experience, certifications,
          resume length, and keyword/impact language.
        - **JD matching:** combines direct skill-set diffing with
          TF-IDF + cosine similarity (`scikit-learn`) for an overall
          textual alignment score.

        ### Why these design choices
        The scoring is intentionally rule-based and transparent rather
        than a black-box ML classifier — for a tool that's telling
        students what to fix on their resume, being able to explain
        *why* a score is what it is matters more than squeezing out
        marginal accuracy from a model trained on limited labeled data.
        </div>
        """, unsafe_allow_html=True
    )


# ----------------------------------------------------------------------
# Router
# ----------------------------------------------------------------------

if page == "🏠 Upload & Analyze":
    render_upload_view()
elif page == "🎯 JD Match":
    render_jd_match_view()
else:
    render_about_view()
