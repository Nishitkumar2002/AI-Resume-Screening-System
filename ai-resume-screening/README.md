# 🤖 AI Resume Screening System

A web app that ranks candidate resumes against a job description using **TF-IDF vectorization + cosine similarity** (scikit-learn), with automatic technical skill extraction and gap analysis.

Built with **Flask, scikit-learn, pdfplumber, and python-docx**.

---

## ✨ Features

- Upload multiple resumes at once (**PDF, DOCX, or TXT**)
- Paste any job description as plain text
- Get each resume's **match score (0–100%)** ranked highest first
- See exactly which required skills each resume **matched** vs. is **missing**
- Export ranked results as a **CSV** for sharing with a hiring team
- Clean, responsive UI — no frontend framework required

---

## 🧠 How It Works

1. **Text extraction** — `utils/parser.py` reads the uploaded PDF/DOCX/TXT files and extracts raw text using `pdfplumber` (PDF) and `python-docx` (DOCX).
2. **Text cleaning** — `utils/matcher.py` lowercases text, strips punctuation, and removes common stopwords, while preserving tokens like `c++`, `c#`, and `node.js`.
3. **Vectorization** — The job description and all resumes are converted into **TF-IDF vectors** using `sklearn.feature_extraction.text.TfidfVectorizer`. TF-IDF weights words by how important/rare they are across the document set, so common filler words matter less than distinctive skill terms.
4. **Similarity scoring** — `sklearn.metrics.pairwise.cosine_similarity` computes the angle between the job description's vector and each resume's vector. A score close to 100% means the resume's content closely overlaps with the JD's; a low score means little overlap.
5. **Skill extraction** — `utils/skills_data.py` holds a curated list of ~100 common tech skills. Each resume and the JD are scanned for these skills (word-boundary matching), and the app reports the intersection (matched) and the difference (missing).
6. **Ranking & export** — Results are sorted by match score, rendered in a table with visual score bars, and can be downloaded as CSV.

---

## 📂 Project Structure

```
ai-resume-screening/
├── app.py                  # Flask routes: /, /screen, /download
├── requirements.txt
├── .gitignore
├── utils/
│   ├── parser.py           # PDF/DOCX/TXT text extraction
│   ├── matcher.py          # TF-IDF + cosine similarity scoring
│   └── skills_data.py      # Skill keyword list + extraction logic
├── templates/
│   ├── base.html
│   ├── index.html          # Upload form
│   └── results.html        # Ranked results table
├── static/
│   └── style.css
└── sample_data/
    └── sample_jd.txt       # Example job description for testing
```

---

## 🚀 Running Locally

```bash
# 1. Clone the repo
git clone https://github.com/<your-username>/ai-resume-screening.git
cd ai-resume-screening

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

Try it with `sample_data/sample_jd.txt` as the job description and a couple of your own resumes as PDF/DOCX to see it in action.

---

## 🛣️ Possible Improvements (Future Work)

- Swap TF-IDF for sentence embeddings (e.g. `sentence-transformers`) for more semantic matching
- Add named-entity extraction to pull candidate name, email, and years of experience automatically
- Persist results in a database instead of in-memory storage
- Add authentication for recruiter accounts and saved job postings
- Dockerize for one-command deployment

---

## 🛠️ Tech Stack

`Python` · `Flask` · `scikit-learn` · `pdfplumber` · `python-docx` · `HTML/CSS`

---

## 📄 License

This project is open source and available under the MIT License.
