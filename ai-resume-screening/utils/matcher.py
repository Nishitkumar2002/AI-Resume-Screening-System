"""
matcher.py
----------
Core "AI" of the AI Resume Screening System.

How it works (in plain terms):
1. Clean the job description and every resume's text (lowercase, strip
   punctuation, remove common stopwords).
2. Convert the JD + all resumes into TF-IDF vectors — a numeric
   representation where each word is weighted by how important/rare it is
   across the document set (scikit-learn's TfidfVectorizer).
3. Compute cosine similarity between the JD vector and each resume
   vector. Cosine similarity measures the angle between two vectors —
   1.0 means identical direction (very similar content), 0 means
   unrelated. We convert this to a 0-100 "match score".
4. Separately extract known technical skills from both the JD and each
   resume (utils/skills_data.py) so recruiters can see *which* skills
   matched, not just an opaque score.
5. Rank resumes by match score, descending.
"""

import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .skills_data import extract_skills

# A small built-in stopword list (kept dependency-free — no nltk download
# required). Covers common English filler words that add noise to TF-IDF.
STOPWORDS = set("""
a an the and or but if while is are was were be been being to of in on
at by for with about against between into through during before after
above below from up down out off over under again further then once
here there all any both each few more most other some such no nor not
only own same so than too very s t can will just don should now i me
my myself we our ours you your yours he him his she her it its they
them their this that these those am
""".split())


def clean_text(text: str) -> str:
    """Lowercase, strip non-alphanumeric chars, and remove stopwords."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s]", " ", text)  # keep + # . for c++, c#, node.js
    tokens = [t for t in text.split() if t not in STOPWORDS and len(t) > 1]
    return " ".join(tokens)


def score_resumes(jd_text: str, resumes: dict[str, str]) -> list[dict]:
    """
    jd_text: raw job description text
    resumes: dict of {filename: raw_resume_text}

    Returns a list of dicts, sorted by match_score descending:
    [{
        "filename": str,
        "match_score": float (0-100),
        "matched_skills": [str],
        "missing_skills": [str],   # skills in JD but not in resume
    }, ...]
    """
    if not resumes:
        return []

    jd_clean = clean_text(jd_text)
    filenames = list(resumes.keys())
    resume_texts_clean = [clean_text(resumes[f]) for f in filenames]

    # Fit TF-IDF on the JD + all resumes together so vocabulary/IDF
    # weights are shared and comparable.
    corpus = [jd_clean] + resume_texts_clean
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(corpus)

    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]

    similarities = cosine_similarity(jd_vector, resume_vectors)[0]

    jd_skills = set(extract_skills(jd_text))

    results = []
    for filename, sim_score in zip(filenames, similarities):
        resume_skills = set(extract_skills(resumes[filename]))
        matched = sorted(jd_skills & resume_skills)
        missing = sorted(jd_skills - resume_skills)

        results.append({
            "filename": filename,
            "match_score": round(float(sim_score) * 100, 2),
            "matched_skills": matched,
            "missing_skills": missing,
        })

    results.sort(key=lambda r: r["match_score"], reverse=True)
    return results
