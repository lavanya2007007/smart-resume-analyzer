# Smart Resume Analyzer and Job Matching System with Skill Gap and Career Recommendations

## 1. Live link — use this in the JioCoder form
https://muse.ai/s/smart-resume-analyzer-xfxh6zdlxbdg7t/tTBxa5SesNiEBfg1ufs0-0pSos6nNCODA_L2IqNyeq4

Tested live: all 10 modules pass. Samples: Weak 19, Average 60, Strong 94.

## 2. This folder — upload all of it to GitHub
Repo name: smart-resume-analyzer, Public.

### index.html — the live demo
The same 10-tab website as the live link. Double-click it to open it.
Tabs: Dashboard, Resume Analyzer, Job Matching, Skill Gap, Career Roadmap, ATS Keywords, Learning Hub, Interview Prep, Cover Letter, My Profile.
No install needed. Profiles and history save only in that browser session.

### app.py and the Python files — the original Flask project
Run it on your laptop:
```
pip install -r requirements.txt
python app.py
```
Then open http://127.0.0.1:5000

Note: the Flask code and the live demo use different ATS formulas.
Flask: checklist 70 + skills 20 + length 10.
Live demo: Contact 15, Summary 10, Skills 20, Education 8, Projects 15, Experience 12, Action verbs 10, Length 10.

## Tech stack
Python + Flask, HTML, CSS, JavaScript, PyPDF2, PDF.js, JSON data.

## Folder
```
smart-resume-analyzer-final/
  index.html            Live demo, 10 tabs, double-click to open
  README.md             This file
  app.py                Flask app
  resume_parser.py      Parse resume, ATS score
  job_matcher.py        Match jobs
  skill_gap.py          Skill gap + recommendations
  requirements.txt      Flask==3.0.0, PyPDF2==3.0.1
  data/                 jobs.json (12 jobs), skills.json
  sample_resumes/       frontend.txt, data_ml.txt, iot.txt
  templates/index.html  Flask main page
  static/css/style.css
  static/js/app.js
```
