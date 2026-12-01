"""
resume_parser.py
Smart Resume Analyzer - Step 1: Parse a resume

What it does (easy English):
- Takes resume text (pasted, or read from a .txt / .pdf file)
- Finds name, email, phone, education and experience
- Finds skills from a fixed list of 8 categories
- Gives an ATS score with an 8-point checklist

Run it alone to test:
    python resume_parser.py
"""

import re
import json
import os

# --- 8 skill categories (same as in the report) ---
SKILL_CATEGORIES = {
    "Programming Languages": ["python", "java", "c", "c++", "javascript", "typescript", "kotlin", "sql"],
    "Web Development": ["html", "css", "react", "angular", "vue", "node.js", "express", "flask", "django"],
    "Data & AI": ["pandas", "numpy", "machine learning", "deep learning", "tensorflow", "scikit-learn", "data analysis", "statistics"],
    "Cloud & DevOps": ["aws", "azure", "docker", "kubernetes", "git", "github", "linux", "ci/cd"],
    "Databases": ["mysql", "postgresql", "mongodb", "sqlite", "oracle"],
    "Embedded & IoT": ["embedded c", "8051", "arduino", "raspberry pi", "iot", "rtos", "sensors"],
    "Mobile": ["android", "flutter", "react native", "swift"],
    "Tools & Others": ["excel", "power bi", "figma", "communication", "teamwork", "problem solving"],
}

ALL_SKILLS = []
for _skills in SKILL_CATEGORIES.values():
    ALL_SKILLS.extend(_skills)


def repair_split_email_text(text):
    """Fix a two-column PDF that splits an email across lines.

    Lavanya's real PDF was read as:
        lavanyasethuraman2k7@g
        LAVANYA S
        mail.com
    i.e. the domain 'gmail.com' was split into 'g' + 'mail.com',
    with the name line in between (two-column layout). Joining
    '@g' + 'mail.com' gives the correct '@gmail.com'.
    Also handles '@gm' + 'ail.com', '@y' + 'ahoo.com', etc.,
    and the simpler case with no line in between.
    """
    repaired = text
    # Case 1: '@xx' newline [name line] newline 'yy.com'
    repaired = re.sub(
        r"([A-Za-z0-9._%+-]+@[a-z]{1,4})\s*\n\s*(?:[A-Z][A-Z .'-]{1,40}\n\s*)?([a-z]{2,}\.com)",
        r"\1\2",
        repaired,
    )
    # Case 2: '@xx' newline 'yy.com' with nothing in between
    repaired = re.sub(
        r"([A-Za-z0-9._%+-]+@[a-z]{1,4})\s*\n\s*([a-z]+\.com)",
        r"\1\2",
        repaired,
    )
    return repaired


def extract_email(text):
    # Try the text as-is first, then the repaired version.
    for candidate in (text, repair_split_email_text(text)):
        m = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", candidate)
        if m:
            return m.group(0)
    return ""


def extract_phone(text):
    m = re.search(r"(\+91[\s-]?)?[6-9]\d{9}", text)
    return m.group(0) if m else ""


def extract_name(text):
    # Skip email fragments and handles that a two-column PDF
    # puts before the real name, e.g. 'lavanyasethuraman2k7@g'
    # or 'mail.com'. Prefer a short 2-4 word name line.
    for line in text.strip().splitlines():
        line = line.strip()
        if not line or len(line) >= 50:
            continue
        if "@" in line or line.lower().endswith(".com"):
            continue
        if line.lower() in ("resume", "curriculum vitae", "cv"):
            continue
        # A name line: 2-4 words, letters/spaces only, no digits.
        if re.fullmatch(r"[A-Za-z][A-Za-z .'-]{1,40}", line) and len(line.split()) in (2, 3, 4):
            # Skip known section headings and job titles.
            if line.lower() not in ("skills", "education", "projects", "internships"):
                return line
    return ""


def has_summary(text):
    """A summary counts even with no 'Summary' heading.

    Lavanya's resume has no heading — the summary is the paragraph
    under her name/title: 'Passionate and motivated Information
    Technology student ...'. Detect it as a long sentence/paragraph
    (20+ words) before the first section heading, or by heading.
    """
    low = text.lower()
    if "summary" in low or "objective" in low or "profile" in low:
        return True
    # Text before the first real section heading.
    head = re.split(r"\n\s*(education|skills|internships|projects|experience)\b",
                    text, flags=re.IGNORECASE)[0]
    # Remove LinkedIn/GitHub handles that a two-column PDF drops
    # into the middle of the summary sentence.
    head = re.sub(r"\b[a-z][a-z0-9_-]*-[a-z0-9-]+\b", " ", head)
    head = re.sub(r"\b[a-z]+\d{7,}\b", " ", head)
    words = head.split()
    return len(words) >= 20


def extract_skills(text):
    """Find skills by simple keyword matching (case-insensitive)."""
    low = " " + text.lower() + " "
    found = []
    by_category = {}
    for category, skills in SKILL_CATEGORIES.items():
        cat_found = []
        for skill in skills:
            # Use word boundaries so 'c' does not match every word
            pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
            if re.search(pattern, low):
                found.append(skill)
                cat_found.append(skill)
        if cat_found:
            by_category[category] = cat_found
    return found, by_category


def extract_education(text):
    low = text.lower()
    edu = []
    for word in ["b.tech", "btech", "be ", "b.sc", "bsc", "m.tech", "mtech", "m.sc", "msc", "mba", "diploma", "12th", "10th"]:
        if word.strip() in low:
            edu.append(word.strip().upper())
    return edu


def extract_experience_years(text):
    m = re.search(r"(\d+)\+?\s*(years?|yrs?)\s*(of\s*)?(experience|exp)", text.lower())
    if m:
        return int(m.group(1))
    if "fresher" in text.lower():
        return 0
    return 0


def ats_checklist(text, skills):
    """8-point ATS checklist. Returns list of {item, passed}."""
    low = text.lower()
    words = len(text.split())
    checks = [
        ("Email address present", bool(extract_email(text))),
        ("Phone number present", bool(extract_phone(text))),
        ("At least 5 skills found", len(skills) >= 5),
        ("Education mentioned", len(extract_education(text)) > 0),
        ("Experience / Fresher mentioned", "experience" in low or "fresher" in low or "intern" in low),
        ("Resume length 150-800 words", 150 <= words <= 800),
        ("Summary or Objective present", has_summary(text)),
        ("Action words used (developed, built, managed)", any(w in low for w in ["developed", "built", "managed", "created", "designed"])),
    ]
    return [{"item": item, "passed": passed} for item, passed in checks]


def parse_resume(text):
    text = text or ""
    skills, by_category = extract_skills(text)
    checklist = ats_checklist(text, skills)
    passed = sum(1 for c in checklist if c["passed"])
    # Score: checklist 70 + skills 20 + length 10 (same formula as the web app)
    checklist_score = (passed / 8) * 70
    skills_score = min(len(skills) / 10, 1) * 20
    words = len(text.split())
    length_score = 10 if 150 <= words <= 800 else (5 if words > 50 else 0)
    ats_score = round(checklist_score + skills_score + length_score)

    return {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": skills,
        "skills_by_category": by_category,
        "education": extract_education(text),
        "experience_years": extract_experience_years(text),
        "word_count": words,
        "ats_score": ats_score,
        "ats_breakdown": {
            "checklist": round(checklist_score),
            "skills": round(skills_score),
            "length": length_score,
        },
        "ats_checklist": checklist,
    }


def read_pdf_text(path):
    """Read a PDF resume. Needs PyPDF2 (in requirements.txt)."""
    try:
        from PyPDF2 import PdfReader
    except ImportError:
        return ""
    reader = PdfReader(path)
    return "\n".join((p.extract_text() or "") for p in reader.pages)


if __name__ == "__main__":
    sample = open("sample_resumes/frontend.txt").read()
    result = parse_resume(sample)
    print(json.dumps(result, indent=2))
