"""
skill_gap.py
Smart Resume Analyzer - Step 3 & 4: Skill gap + career recommendations

- Skill gap = skills a job needs, but the resume does not have.
- Career recommendations = best-fit role + next roles to aim for,
  plus a week-by-week learning roadmap for the missing skills.
"""

from collections import Counter

# Simple learning resources for common missing skills
LEARN_LINKS = {
    "react": "Learn React - react.dev + build 3 small projects",
    "node.js": "Learn Node.js - nodejs.dev + build a REST API",
    "aws": "Learn AWS basics - AWS free tier + Cloud Practitioner course",
    "docker": "Learn Docker - docker.com/get-started + containerise one app",
    "machine learning": "Learn ML - Andrew Ng ML course + scikit-learn practice",
    "python": "Learn Python - python.org tutorial + 10 practice programs",
    "sql": "Learn SQL - SQLBolt + practice on MySQL",
    "java": "Learn Java - Oracle Java tutorials + build a CRUD app",
    "android": "Learn Android - developer.android.com + build 2 apps",
    "arduino": "Learn Arduino - arduino.cc + build a sensor project",
    "raspberry pi": "Learn Raspberry Pi - raspberrypi.org + GPIO project",
    "embedded c": "Learn Embedded C - practice 8051 programs + Keil",
    "mongodb": "Learn MongoDB - mongodb.com university free course",
    "typescript": "Learn TypeScript - typescriptlang.org handbook",
    "tensorflow": "Learn TensorFlow - tensorflow.org tutorials",
    "kubernetes": "Learn Kubernetes - kubernetes.io basics + Minikube",
    "figma": "Learn Figma - Figma YouTube tutorials + redesign one app",
    "power bi": "Learn Power BI - Microsoft Learn free course",
}


def get_skill_gap(matched_job):
    """Return missing skills for one matched job."""
    return {
        "job": matched_job["title"],
        "missing_required": matched_job["missing_required"],
        "missing_preferred": matched_job["missing_preferred"],
        "missing_all": matched_job["missing_skills"],
    }


def get_recommendations(matched_jobs, resume_skills):
    """Build career recommendations from the top 3 matched jobs."""
    top = matched_jobs[:3]
    best = top[0] if top else None

    # Count missing skills across top jobs - most common first
    counter = Counter()
    for job in top:
        for skill in job["missing_skills"]:
            counter[skill] += 1
    top_missing = [skill for skill, _ in counter.most_common(6)]

    # Week-by-week roadmap (2 skills per week, simple and doable)
    roadmap = []
    for i in range(0, len(top_missing), 2):
        week_skills = top_missing[i:i + 2]
        week_no = i // 2 + 1
        roadmap.append({
            "week": week_no,
            "skills": week_skills,
            "tasks": [LEARN_LINKS.get(s, f"Learn {s} - take a free online course and build one small project") for s in week_skills],
            "for_roles": [j["title"] for j in top if any(s in j["missing_skills"] for s in week_skills)],
        })

    return {
        "best_role": best["title"] if best else "",
        "best_match_percent": best["match_percent"] if best else 0,
        "best_role_advice": (
            f"Apply for {best['title']} now - you already match {best['match_percent']}%."
            if best and best["match_percent"] >= 70
            else f"Your best fit is {best['title']} ({best['match_percent']}%). Learn the missing skills below first, then apply."
        ) if best else "",
        "next_roles": [j["title"] for j in top[1:]],
        "top_missing_skills": top_missing,
        "roadmap": roadmap,
    }


if __name__ == "__main__":
    from resume_parser import parse_resume
    from job_matcher import load_jobs, match_jobs
    sample = open("sample_resumes/frontend.txt").read()
    parsed = parse_resume(sample)
    matched = match_jobs(parsed["skills"], load_jobs())
    print(get_recommendations(matched, parsed["skills"]))
