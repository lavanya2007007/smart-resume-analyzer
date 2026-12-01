"""
job_matcher.py
Smart Resume Analyzer - Step 2: Match the resume to jobs

How matching works (easy English):
- Every job has required skills (weight = 2) and preferred skills (weight = 1)
- Match % = (matched required x 2 + matched preferred x 1)
            / (all required x 2 + all preferred x 1) x 100
- Jobs are ranked from highest match % to lowest.
"""

import json
import os


def load_jobs(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(__file__), "data", "jobs.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def match_one_job(resume_skills, job):
    resume = set(s.lower() for s in resume_skills)
    required = [s.lower() for s in job.get("required_skills", [])]
    preferred = [s.lower() for s in job.get("preferred_skills", [])]

    matched_required = [s for s in required if s in resume]
    matched_preferred = [s for s in preferred if s in resume]
    missing_required = [s for s in required if s not in resume]
    missing_preferred = [s for s in preferred if s not in resume]

    total_weight = len(required) * 2 + len(preferred) * 1
    got_weight = len(matched_required) * 2 + len(matched_preferred) * 1
    score = round((got_weight / total_weight) * 100) if total_weight else 0

    return {
        "title": job["title"],
        "company": job.get("company", ""),
        "location": job.get("location", ""),
        "description": job.get("description", ""),
        "match_percent": score,
        "matched_skills": matched_required + matched_preferred,
        "missing_skills": missing_required + missing_preferred,
        "missing_required": missing_required,
        "missing_preferred": missing_preferred,
    }


def match_jobs(resume_skills, jobs):
    results = [match_one_job(resume_skills, job) for job in jobs]
    results.sort(key=lambda x: x["match_percent"], reverse=True)
    return results


if __name__ == "__main__":
    from resume_parser import parse_resume
    jobs = load_jobs()
    sample = open("sample_resumes/frontend.txt").read()
    parsed = parse_resume(sample)
    for r in match_jobs(parsed["skills"], jobs)[:5]:
        print(r["title"], r["match_percent"], "%  |  missing:", r["missing_skills"])
