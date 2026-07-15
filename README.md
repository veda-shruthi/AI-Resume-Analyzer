# 📄 AI Resume Analyzer

An intelligent resume screening tool that extracts candidate information, scores resumes against an 8-component ATS rubric, detects technical skills across 140+ recognized terms, and matches resumes against job descriptions — all through a clean, dashboard-style Streamlit interface.

Built as a resume-worthy project to demonstrate practical application of NLP, text processing, and applied ML concepts beyond a tutorial clone.

---

## ✨ Features

- **PDF Resume Upload** — drag-and-drop upload with dual-engine extraction (`pdfplumber` primary, `PyPDF2` fallback) for reliability across different resume layouts.
- **Candidate Info Extraction** — name (via spaCy NER), email, and phone number pulled automatically.
- **Skill Detection** — boundary-safe regex matching against a curated taxonomy of 140+ skills across 9 categories (Programming Languages, Web Dev, Databases, Data Science/ML, Cloud/DevOps, Mobile, Tools, Soft Skills).
- **ATS Score (0–100)** — transparent, 8-component weighted scoring:
  - Contact Information
  - Skills
  - Education
  - Projects
  - Experience
  - Certifications
  - Resume Length
  - Keywords & Impact Language
- **Resume Improvement Suggestions** — rule-based, context-aware suggestions (only shown when actually relevant — no generic filler advice for sections that are already strong).
- **Job Description Matching** — paste any JD and get:
  - Skill match percentage
  - Overall TF-IDF/cosine text similarity score
  - Skills already present vs. missing skills
- **Interactive Dashboard** — Plotly gauge chart for the ATS score, horizontal bar chart for the score breakdown, and a clean two-column results layout.
- **Professional UI** — custom navy/teal theme, sidebar navigation, responsive layout — built to not look like default Streamlit.

---

## 🛠️ Tech Stack

| Layer                 | Technology                          |
|------------------------|--------------------------------------|
| UI Framework           | Streamlit                           |
| PDF Parsing             | pdfplumber, PyPDF2                  |
| NLP / NER               | spaCy (`en_core_web_sm`)            |
| Similarity Scoring      | scikit-learn (TF-IDF + cosine sim)  |
| Data Handling           | pandas                              |
| Charts                  | Plotly                              |

---

## 📂 Project Structure

```
AI-Resume-Analyzer/
│
├── app.py                  # Main Streamlit app (UI, navigation, dashboard)
├── parser.py                # PDF text extraction + candidate info extraction
├── skill_database.py        # Skill taxonomy loading + detection logic
├── ats.py                   # ATS scoring engine (8-component rubric)
├── utils/
│   ├── __init__.py
│   ├── suggestions.py         # Resume improvement suggestion engine
│   └── jd_matcher.py          # Job description matching (skills + TF-IDF)
├── data/
│   └── skills.json            # Categorized skill taxonomy (140+ skills)
├── assets/
│   └── style.css               # Custom UI theming
├── requirements.txt
└── README.md
```

---

## 🚀 Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/AI-Resume-Analyzer.git
   cd AI-Resume-Analyzer
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download the spaCy language model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Run the app**
   ```bash
   streamlit run app.py
   ```

6. Open the local URL Streamlit prints (typically `http://localhost:8501`) in your browser.

---

## 📸 Screenshots

> _Add screenshots here after running the app locally:_
> - `assets/screenshot_dashboard.png` — Upload & Analyze dashboard
> - `assets/screenshot_jd_match.png` — JD Match results
> - `assets/screenshot_suggestions.png` — Improvement suggestions panel

---

## 🧠 Design Notes

- **Why a rule-based ATS score instead of an ML model?** Transparency. A student using this tool needs to know *why* they scored a 62, not just that they did. Each component is independently explainable and traceable to specific resume content.
- **Why boundary-safe regex for skill detection instead of naive substring search?** Naive matching produces false positives (e.g. "C" matching inside "C++" or "Excel"). The detection logic uses lookaround boundaries and explicitly excludes trailing symbols like `+`/`#` to avoid this.
- **Why both skill-diffing and TF-IDF similarity for JD matching?** They answer different questions. Skill diffing tells you exactly which keywords to add. TF-IDF cosine similarity gives a rougher "how aligned is the overall language" signal that catches things a fixed skill list would miss.

---

## 🔮 Future Improvements

- OCR support for scanned/image-based PDF resumes (via `pytesseract`)
- Support for `.docx` resume uploads
- Resume section detection using layout/formatting cues (bold, font size) instead of keyword-only detection
- Persistent history of analyzed resumes (SQLite backend)
- Downloadable PDF report of the analysis
- Multi-JD comparison (match one resume against several job postings at once)
- Fine-tuned NER model trained specifically on resume data for more robust name/section extraction

---

## 📜 License

This project is open-source and available for educational and portfolio use.
