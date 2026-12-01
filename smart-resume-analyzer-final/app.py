"""
app.py - Flask web app
Smart Resume Analyzer and Job Matching System

Run it:
    pip install -r requirements.txt
    python app.py
Then open: http://127.0.0.1:5000

Pages:
    /           - home page (paste resume / upload PDF / try samples)
    /analyze    - POST resume text, returns JSON with ATS, jobs, gap, recommendations
    /api/jobs   - list of all 12 jobs
"""

import os
from flask import Flask, render_template, request, jsonify
from resume_parser import parse_resume, read_pdf_text
from job_matcher import load_jobs, match_jobs
from skill_gap import get_skill_gap, get_recommendations

app = Flask(__name__)
JOBS = load_jobs()


@app.route("/")
def home():
    return render_template("index.html", jobs=JOBS)


@app.route("/api/jobs")
def api_jobs():
    return jsonify(JOBS)


@app.route("/sample/<name>")
def sample(name):
    path = os.path.join("sample_resumes", f"{name}.txt")
    if not os.path.exists(path):
        return jsonify({"error": "Sample not found"}), 404
    with open(path, encoding="utf-8") as f:
        return jsonify({"text": f.read()})


@app.route("/analyze", methods=["POST"])
def analyze():
    text = ""

    # 1) PDF upload
    if "resume_file" in request.files:
        file = request.files["resume_file"]
        if file and file.filename.lower().endswith(".pdf"):
            tmp = os.path.join("uploads", file.filename)
            os.makedirs("uploads", exist_ok=True)
            file.save(tmp)
            text = read_pdf_text(tmp)

    # 2) Pasted text (form or JSON)
    if not text.strip():
        if request.is_json:
            text = request.json.get("resume_text", "")
        else:
            text = request.form.get("resume_text", "")

    if not text.strip():
        return jsonify({"error": "Please paste your resume or upload a PDF."}), 400

    parsed = parse_resume(text)
    matched = match_jobs(parsed["skills"], JOBS)
    gaps = [get_skill_gap(job) for job in matched[:5]]
    recommendations = get_recommendations(matched, parsed["skills"])

    return jsonify({
        "parsed": parsed,
        "matched_jobs": matched,
        "skill_gaps": gaps,
        "recommendations": recommendations,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)
