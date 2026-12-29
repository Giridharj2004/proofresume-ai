"""
ProofResume AI — "Skill cheppadam kaadhu, proof chupinchadam"
(Claiming a skill is not enough. Show the proof.)

What it does
------------
1. Reads a resume (plain text) and a job description.
2. Extracts the skills claimed in the resume and required by the job.
3. Computes a Match Score (TF-IDF cosine similarity + skill overlap).
4. PROOF CHECKER (the unique part): checks the candidate's public GitHub
   repositories to verify whether each claimed skill has real proof
   (a project that actually uses it). Produces a Proof Score.
5. One-Change Simulator: shows how much the score rises if the weakest
   unproven skill gets proof added.
6. Recruiter 30-Second View: what a recruiter sees / misses at a glance.
7. Company Mode: TCS / Amazon / Startup style tips.
8. Telugu explanation of the result in simple words.

Usage
-----
    python3 proofresume.py --resume sample/resume_giridhar.txt \
        --jd sample/jd_data_analyst.txt --github Giridharj2004 \
        --company startup
"""

import argparse
import json
import math
import re
import sys
import urllib.request
from collections import Counter

# ---------------------------------------------------------------- skills ---
SKILL_BANK = {
    "python": ["python"],
    "sql": ["sql", "mysql", "postgresql"],
    "excel": ["excel", "microsoft excel"],
    "power bi": ["power bi", "powerbi"],
    "tableau": ["tableau"],
    "machine learning": ["machine learning", "ml model", "scikit-learn", "sklearn"],
    "data analysis": ["data analysis", "data analytics", "eda"],
    "statistics": ["statistics", "statistical"],
    "java": ["java"],
    "html": ["html"],
    "css": ["css"],
    "javascript": ["javascript"],
    "git": ["git", "github"],
    "aws": ["aws", "amazon web services"],
    "communication": ["communication"],
}

# Words in a GitHub repo (name, description, language, file names) that
# count as proof for a skill.
PROOF_HINTS = {
    "python": ["python", ".py"],
    "sql": ["sql", "queries"],
    "excel": ["excel", ".xlsx", "workbook"],
    "power bi": ["power bi", "powerbi", "dashboard"],
    "tableau": ["tableau"],
    "machine learning": ["machine learning", "ml", "model", "prediction"],
    "data analysis": ["analysis", "analytics", "eda", "insights"],
    "statistics": ["statistics", "statistical"],
    "java": ["java"],
    "html": ["html"],
    "css": ["css"],
    "javascript": ["javascript", ".js"],
    "git": ["github"],
    "aws": ["aws"],
    "communication": [],
}


def extract_skills(text):
    text = text.lower()
    found = []
    for skill, aliases in SKILL_BANK.items():
        if any(re.search(r"\b" + re.escape(a) + r"\b", text) for a in aliases):
            found.append(skill)
    return found


# ------------------------------------------------------------- TF-IDF ------
def tokenize(text):
    return re.findall(r"[a-z][a-z0-9+#.]{1,}", text.lower())


def tfidf_cosine(doc_a, doc_b):
    docs = [tokenize(doc_a), tokenize(doc_b)]
    vocab = sorted(set(docs[0]) | set(docs[1]))
    if not vocab:
        return 0.0
    vectors = []
    for doc in docs:
        counts = Counter(doc)
        vec = []
        for word in vocab:
            tf = counts.get(word, 0) / max(len(doc), 1)
            df = sum(1 for d in docs if word in d)
            idf = math.log((1 + len(docs)) / (1 + df)) + 1
            vec.append(tf * idf)
        vectors.append(vec)
    dot = sum(a * b for a, b in zip(*vectors))
    norm = math.sqrt(sum(a * a for a in vectors[0])) * math.sqrt(
        sum(b * b for b in vectors[1])
    )
    return dot / norm if norm else 0.0


# ---------------------------------------------------------- GitHub proof ---
def fetch_github_proof(username):
    """Return list of repos with name, description, language, file names."""
    headers = {"User-Agent": "ProofResumeAI", "Accept": "application/vnd.github+json"}

    def get(url):
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode())

    repos = get(f"https://api.github.com/users/{username}/repos?per_page=100")
    proof_repos = []
    for repo in repos:
        if repo.get("fork"):
            continue
        files = []
        try:
            tree = get(
                f"https://api.github.com/repos/{username}/{repo['name']}"
                f"/git/trees/{repo['default_branch']}?recursive=1"
            )
            files = [t["path"].lower() for t in tree.get("tree", [])]
        except Exception:
            pass
        proof_repos.append(
            {
                "name": repo["name"],
                "description": (repo.get("description") or "").lower(),
                "language": (repo.get("language") or "").lower(),
                "files": files,
                "url": repo["html_url"],
            }
        )
    return proof_repos


def check_proof(skill, repos):
    """Return (has_proof, evidence_text)."""
    hints = PROOF_HINTS.get(skill, [skill])
    for repo in repos:
        haystack = " ".join(
            [repo["name"].lower(), repo["description"], repo["language"]]
            + repo["files"]
        )
        for hint in hints:
            if hint in haystack:
                return True, f"{repo['name']} ({repo['url']})"
    return False, ""


# ------------------------------------------------------------- analysis ----
COMPANY_TIPS = {
    "tcs": "TCS style: certifications + academics strong ga chupinchu, "
    "formal summary pettu, gaps explain chey.",
    "amazon": "Amazon style: numbers tho results chupinchu (STAR format), "
    "ownership examples pettu.",
    "startup": "Startup style: GitHub projects + demo links mundu pettu, "
    "speed ga nerchukuntav ani chupinchu.",
}


def analyse(resume_text, jd_text, github_user=None, company="startup"):
    claimed = extract_skills(resume_text)
    required = extract_skills(jd_text)
    matched = [s for s in required if s in claimed]
    missing = [s for s in required if s not in claimed]

    similarity = tfidf_cosine(resume_text, jd_text)
    skill_ratio = len(matched) / len(required) if required else 0
    match_score = round(100 * (0.55 * skill_ratio + 0.45 * min(similarity * 2.2, 1)))

    repos = []
    proof = {}
    if github_user:
        try:
            repos = fetch_github_proof(github_user)
        except Exception as exc:  # offline / rate limit: fall back to cache
            cache_file = f"proof_cache_{github_user.lower()}.json"
            try:
                with open(cache_file, encoding="utf-8") as f:
                    repos = json.load(f)
                print(f"(GitHub API unavailable: {exc} — using cached proof data)")
            except Exception:
                print(f"(GitHub check failed: {exc} — proof marked unknown)")
    for skill in claimed:
        proof[skill] = check_proof(skill, repos) if repos else (False, "")

    proven = [s for s in claimed if proof[s][0]]
    unproven = [s for s in claimed if not proof[s][0]]
    proof_score = round(100 * len(proven) / len(claimed)) if claimed else 0

    # One-change simulator: adding proof for one unproven skill
    simulated = None
    if unproven and claimed:
        simulated = round(100 * (len(proven) + 1) / len(claimed))

    return {
        "claimed": claimed,
        "required": required,
        "matched": matched,
        "missing": missing,
        "match_score": match_score,
        "proof": proof,
        "proven": proven,
        "unproven": unproven,
        "proof_score": proof_score,
        "simulated_proof_score": simulated,
        "company": company,
        "repos_checked": len(repos),
    }


def report(r):
    lines = []
    lines.append("=" * 62)
    lines.append("ProofResume AI — Result")
    lines.append("=" * 62)
    lines.append(f"Match Score : {r['match_score']}%")
    lines.append(
        f"Proof Score : {r['proof_score']}%  "
        f"({len(r['proven'])}/{len(r['claimed'])} claimed skills have GitHub proof, "
        f"{r['repos_checked']} repos checked)"
    )
    lines.append("")
    lines.append("PROOF CHECKER")
    for skill in r["claimed"]:
        ok, evidence = r["proof"][skill]
        if ok:
            lines.append(f"  [PROOF]   {skill.title():<18} -> {evidence}")
        else:
            lines.append(f"  [NO PROOF] {skill.title():<18} -> cheppav kani proof ledu")
    if r["missing"]:
        lines.append("")
        lines.append("JOB KI KAVALSI RESUME LO LENI SKILLS")
        for skill in r["missing"]:
            lines.append(f"  - {skill.title()}")
    if r["simulated_proof_score"] is not None and r["unproven"]:
        lines.append("")
        lines.append("ONE-CHANGE SIMULATOR")
        lines.append(
            f"  '{r['unproven'][0].title()}' ki okka project proof add chesthe: "
            f"Proof Score {r['proof_score']}% -> {r['simulated_proof_score']}%"
        )
    lines.append("")
    lines.append("RECRUITER 30-SECOND VIEW")
    seen = ", ".join(s.title() for s in r["proven"][:3]) or "emi clear ga ledu"
    lines.append(f"  Mundu kanipisthundi : {seen} (proof tho)")
    if r["unproven"]:
        lines.append(
            "  Doubt vastundi      : "
            + ", ".join(s.title() for s in r["unproven"][:3])
            + " (proof ledu)"
        )
    lines.append("")
    lines.append("COMPANY MODE")
    lines.append("  " + COMPANY_TIPS.get(r["company"], COMPANY_TIPS["startup"]))
    lines.append("")
    lines.append("TELUGU LO SIMPLE GA")
    lines.append(
        f"  Nee resume job ki {r['match_score']}% match avuthundi. "
        f"Cheppina skills lo {len(r['proven'])} ki GitHub lo proof undi, "
        f"{len(r['unproven'])} ki ledu. "
        + (
            f"Mundu '{r['unproven'][0].title()}' ki okka chinna project chesi "
            "GitHub lo pettu, appudu recruiter ki nammakam peruguthundi."
            if r["unproven"]
            else "Anni skills ki proof undi, super!"
        )
    )
    lines.append("=" * 62)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="ProofResume AI")
    parser.add_argument("--resume", required=True)
    parser.add_argument("--jd", required=True)
    parser.add_argument("--github", default=None)
    parser.add_argument("--company", default="startup",
                        choices=["tcs", "amazon", "startup"])
    args = parser.parse_args()

    with open(args.resume, encoding="utf-8") as f:
        resume_text = f.read()
    with open(args.jd, encoding="utf-8") as f:
        jd_text = f.read()

    result = analyse(resume_text, jd_text, args.github, args.company)
    print(report(result))


if __name__ == "__main__":
    sys.exit(main())
