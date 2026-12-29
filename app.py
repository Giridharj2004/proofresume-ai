"""
ProofResume AI — Streamlit tool
Claiming a skill is not enough. Show the proof.

Run locally:  streamlit run app.py
Deploy free:  share.streamlit.io (connect this GitHub repo, main file app.py)
"""

import io

import streamlit as st

from proofresume import analyse, extract_skills

ROLES = [
    {
        "name": "Data Analyst",
        "skills": ["python", "sql", "excel", "power bi", "data analysis", "statistics"],
        "jd": "Data Analyst Intern, Bengaluru. Strong Python and SQL skills. "
        "Build dashboards in Power BI, prepare reports in Excel, present insights. "
        "Statistics and data analysis required. Communication skills a plus. "
        "Git and machine learning basics an advantage.",
    },
    {
        "name": "ML Intern",
        "skills": ["python", "machine learning", "statistics", "sql"],
        "jd": "Machine Learning Intern. Python, machine learning models, statistics "
        "and SQL required. Build and evaluate prediction models, clean data, "
        "present results. Communication skills a plus.",
    },
    {
        "name": "Frontend Developer",
        "skills": ["html", "css", "javascript", "git"],
        "jd": "Frontend Developer Intern. HTML, CSS and JavaScript required. "
        "Build responsive web pages, use Git for version control. "
        "Communication skills a plus.",
    },
    {
        "name": "Java Developer",
        "skills": ["java", "sql", "git"],
        "jd": "Java Developer Intern. Core Java and SQL required. Build backend "
        "features, use Git, write clean code. Communication skills a plus.",
    },
    {
        "name": "Business Analyst",
        "skills": ["excel", "sql", "power bi", "communication", "data analysis"],
        "jd": "Business Analyst Intern. Excel, SQL and Power BI required. Analyse "
        "business data, build dashboards, communicate insights to stakeholders.",
    },
]

COMPANY_TIPS = {
    "startup": "Startup style: put GitHub projects and demo links first, show you learn fast.",
    "tcs": "TCS style: highlight certifications and academics, use a formal summary, explain gaps.",
    "amazon": "Amazon style: show results with numbers (STAR format), add ownership examples.",
}


def read_uploaded_resume(uploaded):
    if uploaded.name.lower().endswith(".pdf"):
        try:
            from pypdf import PdfReader
        except ImportError:
            st.error("PDF support needs pypdf. Install it or paste the resume text.")
            return ""
        reader = PdfReader(io.BytesIO(uploaded.getvalue()))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    return uploaded.getvalue().decode("utf-8", errors="ignore")


st.set_page_config(page_title="ProofResume AI", page_icon="🩺", layout="centered")
st.title("🩺 ProofResume AI")
st.caption("Claiming a skill is not enough. Show the proof.")

# ------------------------------------------------ Step 1: upload resume ---
st.header("Step 1 — Upload your resume first")
uploaded = st.file_uploader("Resume PDF / TXT", type=["pdf", "txt"])
resume_text = ""
if uploaded is not None:
    resume_text = read_uploaded_resume(uploaded)
    if resume_text:
        st.success(f"✅ {uploaded.name} read successfully.")
resume_text = st.text_area(
    "Or paste your resume text here", value=resume_text, height=160
)

if st.button("Analyse Resume →", type="primary"):
    if not resume_text.strip():
        st.warning("Please upload your resume or paste the text first.")
    else:
        st.session_state["resume_text"] = resume_text
        st.session_state["claimed"] = extract_skills(resume_text)

# ------------------------------------------------ Step 2: related roles ---
if "claimed" in st.session_state:
    claimed = st.session_state["claimed"]
    st.header("Step 2 — Roles related to your resume")
    st.write("Skills found in your resume:")
    st.write(" ".join(f"`{s.title()}`" for s in claimed) or "No skills found.")

    ranked = sorted(
        (
            {**r, "pct": round(100 * len([s for s in r["skills"] if s in claimed]) / len(r["skills"]))}
            for r in ROLES
        ),
        key=lambda r: -r["pct"],
    )
    cols = st.columns(len(ranked))
    for col, role in zip(cols, ranked):
        with col:
            st.metric(role["name"], f"{role['pct']}%")
    choice = st.radio(
        "Select a role",
        [r["name"] for r in ranked],
        horizontal=True,
    )
    selected = next(r for r in ranked if r["name"] == choice)

    # -------------------------------------------- Step 3: proof check ---
    st.header("Step 3 — Compare with the job and check proof")
    jd_text = st.text_area("Job description", value=selected["jd"], height=120)
    github_user = st.text_input("GitHub username (for proof check)", value="Giridharj2004")
    company = st.selectbox("Company mode", ["startup", "tcs", "amazon"])

    if st.button("Check My Proof Score", type="primary"):
        with st.spinner("Checking GitHub proof..."):
            r = analyse(
                st.session_state["resume_text"], jd_text, github_user or None, company
            )

        col1, col2 = st.columns(2)
        col1.metric("Match Score", f"{r['match_score']}%")
        col2.metric("Proof Score", f"{r['proof_score']}%")

        st.subheader("Proof Checker")
        for skill in r["claimed"]:
            ok, evidence = r["proof"][skill]
            if ok:
                st.markdown(f"✅ **PROOF** — {skill.title()} → {evidence}")
            else:
                st.markdown(f"⚠️ **NO PROOF** — {skill.title()} → claimed, but no proof found")

        st.subheader("Missing skills")
        st.write(
            ", ".join(s.title() for s in r["missing"]) if r["missing"] else "None 🎉"
        )

        st.subheader("One-Change Simulator")
        if r["unproven"]:
            st.write(
                f"Add one project as proof for '{r['unproven'][0].title()}': "
                f"Proof Score {r['proof_score']}% → {r['simulated_proof_score']}%"
            )
        else:
            st.write("All skills have proof!")

        st.subheader("Recruiter 30-Second View")
        seen = ", ".join(s.title() for s in r["proven"][:3]) or "nothing clear yet"
        st.write(f"Seen first: **{seen}** (with proof)")
        if r["unproven"]:
            doubt = ", ".join(s.title() for s in r["unproven"][:3])
            st.write(f"Creates doubt: **{doubt}** (no proof)")

        st.subheader("Company Mode")
        st.write(COMPANY_TIPS[company])

        st.subheader("Simple explanation")
        explanation = (
            f"Your resume matches this job by {r['match_score']}%. "
            f"Claimed skills with GitHub proof: {len(r['proven'])}; "
            f"without proof: {len(r['unproven'])}. "
        )
        if r["unproven"]:
            explanation += (
                f"First, build one small project for '{r['unproven'][0].title()}' "
                "and put it on GitHub. That builds recruiter trust."
            )
        else:
            explanation += "All skills have proof. Excellent!"
        st.info(explanation)
