# ProofResume AI

**"Claiming a skill is not enough. Show the proof."**
Claiming a skill is not enough. Show the proof.

Most resume screeners only read the resume and give a match score.
ProofResume AI goes one step further: it verifies whether each claimed
skill has real proof in the candidate's public GitHub projects, and
produces a **Proof Score** alongside the Match Score.

## Features

1. **Match Score** — TF-IDF cosine similarity between resume and job
   description, combined with required-skill overlap.
2. **Proof Checker** — checks GitHub repositories (names, descriptions,
   languages, file paths) for evidence of each claimed skill.
3. **Proof Score** — percentage of claimed skills backed by real projects.
4. **One-Change Simulator** — shows how much the Proof Score rises if
   one unproven skill gets a project added.
5. **Recruiter 30-Second View** — what a recruiter sees first, and what
   creates doubt.
6. **Company Mode** — TCS / Amazon / Startup style resume tips.
7. **Simple Explanation** — the result explained in plain words.

## Streamlit tool

The tool version is `app.py` — upload your resume first, see roles
related to your resume, select one, then check your Proof Score.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Deploy free on Streamlit Community Cloud (share.streamlit.io):
connect this repository and set the main file to `app.py`.

## How to run (command line)

```bash
python3 proofresume.py \
  --resume sample/resume_giridhar.txt \
  --jd sample/jd_data_analyst.txt \
  --github Giridharj2004 \
  --company startup
```

No external libraries needed — pure Python standard library.
If the GitHub API rate limit is hit, it falls back to a local proof
cache file (`proof_cache_<username>.json`) when available.

## Sample result

See `sample/demo_output.txt`. For the sample Data Analyst resume:
Match Score 76%, Proof Score 56% (5 of 9 claimed skills verified in
the retail-sales-analysis GitHub project).

## Roadmap

- PDF resume upload
- Simple web UI
- LinkedIn proof checking
- Voice explanation
- Bullet-point rewriting
