"""
app.py
------
AI Resume Screening System — Flask web application.

Flow:
1. GET  /            -> show upload form (job description + resume files)
2. POST /screen      -> parse resumes, score them against the JD,
                         render a ranked results table
3. GET  /download    -> download the last results as a CSV

Run locally:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

import io
import csv

from flask import Flask, render_template, request, send_file, flash, redirect, url_for

from utils.parser import extract_text
from utils.matcher import score_resumes

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}

# Simple in-memory cache of the last run's results so /download can
# reuse them without recomputing. Fine for a demo/portfolio project;
# a production version would use a database or session storage.
LAST_RESULTS = []


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/screen", methods=["POST"])
def screen():
    global LAST_RESULTS

    jd_text = request.form.get("job_description", "").strip()
    files = request.files.getlist("resumes")

    if not jd_text:
        flash("Please paste a job description.")
        return redirect(url_for("index"))

    if not files or files[0].filename == "":
        flash("Please upload at least one resume.")
        return redirect(url_for("index"))

    resumes = {}
    skipped = []

    for f in files:
        if f and allowed_file(f.filename):
            try:
                text = extract_text(f.filename, f.stream)
                if text.strip():
                    resumes[f.filename] = text
                else:
                    skipped.append(f"{f.filename} (no readable text found)")
            except Exception as e:
                skipped.append(f"{f.filename} ({e})")
        else:
            skipped.append(f"{f.filename} (unsupported file type)")

    if not resumes:
        flash("None of the uploaded files could be read. Please upload PDF, DOCX, or TXT resumes.")
        return redirect(url_for("index"))

    results = score_resumes(jd_text, resumes)
    LAST_RESULTS = results

    return render_template(
        "results.html",
        results=results,
        skipped=skipped,
        jd_preview=jd_text[:400],
    )


@app.route("/download")
def download_csv():
    if not LAST_RESULTS:
        flash("No results to download yet — run a screening first.")
        return redirect(url_for("index"))

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Rank", "Filename", "Match Score (%)", "Matched Skills", "Missing Skills"])
    for i, r in enumerate(LAST_RESULTS, start=1):
        writer.writerow([
            i,
            r["filename"],
            r["match_score"],
            ", ".join(r["matched_skills"]),
            ", ".join(r["missing_skills"]),
        ])

    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    return send_file(
        mem,
        mimetype="text/csv",
        as_attachment=True,
        download_name="resume_screening_results.csv",
    )


if __name__ == "__main__":
    app.run(debug=True)
