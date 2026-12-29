# ProofResume AI 2.0

**Don't Just Claim Skills. Prove Them.**

AI-powered resume intelligence, skill verification and career readiness
platform — developed by **Giridhar**.

🌐 Live tool: https://giridharj2004.github.io/proofresume-ai/

Most resume screeners only read the resume and give a match score.
ProofResume AI goes further: it verifies whether each claimed skill has
real evidence in the candidate's public GitHub projects, and produces a
**Proof Score** alongside the Match Score.

## 💸 100% free stack

Everything in this project uses **free sources only** — no paid APIs,
no API keys, no paid courses, no paid icon packs:

| Layer | Free source |
|---|---|
| Hosting | GitHub Pages (free) |
| PDF reading | pdf.js (free open-source CDN) |
| DOCX reading | mammoth.js (free open-source CDN) |
| Skill evidence | GitHub public REST API (free, no key) |
| Fonts / icons | System fonts + inline emoji/SVG (free) |
| Learning resources | freeCodeCamp, MDN Web Docs, Microsoft Learn, Kaggle Learn, W3Schools, SQLBolt, Python.org, GitHub Skills, AWS Skill Builder, MongoDB University — all free |

## Features (2.0)

1. **Premium landing + dashboard** — dark navy/black glassmorphism UI,
   blue/violet/cyan accents, light/dark mode, collapsible sidebar,
   responsive mobile/tablet/desktop, toast notifications.
2. **Resume Analyzer** — drag-and-drop PDF/DOCX/TXT upload (read locally
   in the browser) or paste text; extracts skills, education, experience,
   projects and certifications.
3. **Transparent scores** — Overall Job Readiness, ATS Compatibility
   (estimate), Job Match, Skill Evidence (Proof Score), Readability,
   Keyword Coverage, Project Relevance. Click any score to see its exact
   calculation. These are estimates, **not official ATS scores** and not
   hiring probabilities.
4. **Job Matcher** — 9 roles (Data Analyst, Business Analyst, Python
   Developer, Data Engineer, AI Engineer, ML Engineer, Software
   Developer, Frontend Developer, Power BI Developer) with compatibility
   %, plus paste-your-own job descriptions compared side by side,
   match verdict and keyword fixes (where to change).
5. **GitHub Skill Verification** — the unique feature. Each claimed skill
   is classified **Strong / Moderate / Limited / No Public Evidence Found**
   with supporting repository, explanation and improvement suggestion.
   Missing public evidence is never treated as dishonesty.
6. **AI Resume Builder** — editable fields, live preview, 7 templates,
   summary generator, bullet improvement (action verbs only — facts are
   never invented), print / save PDF.
7. **Before vs After** — highlighted changes, accept/reject each
   improvement, estimated score before/after.
8. **Interview Simulator** — 10 modes, 3 difficulties, timer, questions
   generated from your resume/role/missing skills, keyword-based answer
   evaluation, final performance report.
9. **Skill Gap Analysis** — radar chart, coverage bars, priority sequence.
10. **Learning Roadmap** — 7/14/30/60/90-day plans from your actual gaps,
    free resources only, completion tracking in localStorage.
11. **Score Simulator** — toggle improvements, see estimated score change.
12. **Recruiter Portal** — local workspace (no fake login): add multiple
    candidates, compare vs a job description, shortlist, notes, CSV export.
13. **ProofResume Assistant** — floating chat, honest rule-based answers
    using your current analysis context.
14. **Recruiter 30-Second View + premium printable report** and
    downloadable report, share tool, WhatsApp share, star review.
15. **Report History** — saved in your browser only, with consent;
    rename, delete, search, readiness progress chart.
16. **Demo Mode** — fictional sample resumes (Data Analyst, Python
    Developer, AI Engineer, Fresher), clearly labelled DEMO.
17. **Privacy first** — resumes are read locally and never uploaded;
    the only network calls are free CDN libraries and GitHub's public API
    for public repositories.

## Architecture

- `index.html` — the complete 2.0 web app: single self-contained file,
  client-side only, deployable on GitHub Pages as-is.
- `proofresume.py` — command-line version (pure Python standard library):
  skill extraction, TF-IDF match score, GitHub proof checker,
  one-change simulator, recruiter view, company mode.
- `app.py` — Streamlit tool version (resume upload → related roles →
  Proof Score, review, Excel data storage in `proofresume_data.xlsx`).
- `sample/` — sample resume, job description and demo output.

### Run locally

```bash
# Web app: just open index.html, or serve it
python3 -m http.server 8000   # then open http://localhost:8000

# Command line
python3 proofresume.py --resume sample/resume_giridhar.txt \
    --jd sample/jd_data_analyst.txt --github Giridharj2004 --company startup

# Streamlit tool
pip install -r requirements.txt
streamlit run app.py
```

### Deploy (free)

GitHub Pages: repository **Settings → Pages → Deploy from a branch →
main / root**. No build step, no environment variables, no API keys.

## Honest limitations & roadmap

- **No accounts yet.** Real authentication (candidate/recruiter login,
  email verification, password reset) needs a backend + auth provider
  such as Supabase Auth; GitHub Pages alone cannot run a Python backend.
  The tool therefore has **no fake login** — everything works in local
  mode, and the Recruiter Portal is a local workspace.
- **Assistant is rule-based**, not an LLM. A future backend (FastAPI on a
  free tier such as Render/Railway + Supabase PostgreSQL) could add a
  configurable LLM API with keys kept server-side only.
- **GitHub evidence** covers public repositories only and is subject to
  the free GitHub API rate limit; the tool reports this clearly and the
  CLI falls back to a local proof cache when available.
- **Scores are transparent estimates** from rules shown in the tool —
  not official ATS scores, not guaranteed hiring outcomes.
- Roadmap: backend + Supabase Auth, LLM assistant, LinkedIn evidence,
  voice answers in interviews, server-side PDF reports.

## Sample result

For the sample Data Analyst resume: Match Score 76%, Proof Score 56%
(5 of 9 claimed skills verified in the retail-sales-analysis project).
See `sample/demo_output.txt`.

---

Developed by **Giridhar** ❤️
