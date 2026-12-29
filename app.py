"""
ProofResume AI — Streamlit tool
Claiming a skill is not enough. Show the proof.

Run locally:  streamlit run app.py
Deploy free:  share.streamlit.io (connect this GitHub repo, main file app.py)
"""

import io
import os
from datetime import datetime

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


DATA_FILE = "proofresume_data.xlsx"


def save_to_excel(sheet, row):
    """Append one row to an Excel sheet, creating the workbook if needed."""
    from openpyxl import Workbook, load_workbook

    if os.path.exists(DATA_FILE):
        wb = load_workbook(DATA_FILE)
    else:
        wb = Workbook()
        wb.remove(wb.active)
    if sheet not in wb.sheetnames:
        ws = wb.create_sheet(sheet)
        ws.append(list(row.keys()))
    else:
        ws = wb[sheet]
    ws.append(list(row.values()))
    wb.save(DATA_FILE)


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
st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(135deg, #0f2027, #203a43, #2c5364); }
    .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3 {
        color: #f5f7fa !important;
    }
    div[data-testid="stMetric"] {
        background: rgba(255,255,255,0.08);
        border: 1px solid rgba(212,175,55,0.55);
        border-radius: 14px; padding: 14px;
    }
    .stButton > button {
        background: linear-gradient(90deg, #d4af37, #f5d76e);
        color: #1c1c1c !important; font-weight: 700; border: 0;
        border-radius: 24px; padding: 10px 28px;
    }
    .premium-hero {
        text-align: center; padding: 34px 18px; margin-bottom: 10px;
        background: rgba(255,255,255,0.06);
        border: 1px solid rgba(212,175,55,0.55);
        border-radius: 20px;
    }
    .premium-hero h1 { font-size: 44px; margin: 0; letter-spacing: 1px; }
    .premium-hero .gold { color: #f5d76e; }
    .premium-hero p { opacity: .9; margin: 10px 0 0; }
    .premium-footer {
        text-align: center; margin-top: 42px; padding: 20px;
        border-top: 1px solid rgba(212,175,55,0.4); opacity: .95;
    }
    .premium-footer .gold { color: #f5d76e; font-weight: 700; }
    </style>
    <div class="premium-hero">
      <h1>🩺 ProofResume <span class="gold">AI</span></h1>
      <p>Claiming a skill is not enough. Show the proof.</p>
      <p>✨ Premium Resume Proof Checker ✨</p>
    </div>
    """,
    unsafe_allow_html=True,
)
with st.sidebar:
    st.markdown("## 🩺 ProofResume AI")
    st.markdown("✨ Premium Edition")
    st.markdown("---")
    st.markdown("**Developed by Giridhar**")
    st.caption("Python • Streamlit • GitHub Proof Checker")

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

        save_to_excel("Analyses", {
            "Date & Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "GitHub Username": github_user,
            "Role": selected["name"],
            "Company Mode": company,
            "Match Score %": r["match_score"],
            "Proof Score %": r["proof_score"],
            "Claimed Skills": ", ".join(r["claimed"]),
            "Proven Skills": ", ".join(r["proven"]),
            "Unproven Skills": ", ".join(r["unproven"]),
            "Missing Skills": ", ".join(r["missing"]),
        })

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

        st.subheader("⭐ Review")
        st.write("How was your experience with ProofResume AI?")
        rating = st.feedback("stars", key="review_stars")
        comment = st.text_area(
            "Your review (optional)",
            placeholder="What did you like? What should we improve?",
            key="review_comment",
        )
        if st.button("Submit Review"):
            if rating is None:
                st.warning("Please select a star rating first.")
            else:
                save_to_excel("Reviews", {
                    "Date & Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "GitHub Username": github_user,
                    "Rating (out of 5)": rating + 1,
                    "Review": comment.strip(),
                })
                st.success(
                    f"Thank you for your review! You rated us {rating + 1}/5 stars. 🙏"
                )
                if comment.strip():
                    st.write(f"Your review: {comment.strip()}")

        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "rb") as f:
                st.download_button(
                    "📥 Download all data (Excel)",
                    f.read(),
                    file_name="proofresume_data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )


st.markdown(
    """
    <div class="premium-footer">
      🩺 <b>ProofResume AI</b> — Premium Edition<br>
      Developed by <span class="gold">Giridhar</span> ❤️
    </div>
    """,
    unsafe_allow_html=True,
)
