"""
app.py
Streamlit Frontend Dashboard for the AI Course Advisor for Master Students at Constructor University
Module: Artificial Intelligence in Business and Society (MDSSB-DSAI-02), Fall 2026
"""

import sys
from pathlib import Path

import streamlit as st
import pandas as pd

from curriculum_data import (
    ELECTIVE_MODULES,
    FIXED_AND_CAREER_MODULES,
)
from planner_engine import (
    StudentProfile,
    recommend_electives,
    auto_assign_electives,
    build_and_validate_study_plan,
    plan_to_dataframe,
    generate_markdown_report,
)

sys.path.append(str(Path(__file__).resolve().parent.parent / "rag"))
from rag_tab import render_rag_tab
from scm_app import render_scm_app

# ==============================================================================
# PAGE CONFIGURATION & STYLING
# ==============================================================================
st.set_page_config(
    page_title="Constructor University | AI Course Advisor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(90deg, #002b5c 0%, #0054a6 100%);
        color: white;
        padding: 1.4rem 1.8rem;
        border-radius: 0.6rem;
        margin-bottom: 1.2rem;
    }
    .main-header h1 {
        color: white !important;
        margin: 0;
        font-size: 1.85rem;
    }
    .main-header p {
        color: #dce8f7;
        margin: 0.35rem 0 0 0;
        font-size: 0.98rem;
    }
    .rec-card {
        border: 1px solid #e0e6ed;
        border-left: 5px solid #0054a6;
        border-radius: 0.5rem;
        padding: 1rem 1.2rem;
        margin-bottom: 0.8rem;
        background-color: #fafbfc;
        color: #1a202c;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    programme = st.radio("Master programme", ["MSc DSSB", "MSc SCM"], horizontal=True)

if programme == "MSc SCM":
    render_scm_app(render_rag_tab)
    st.stop()

# Header Banner
st.markdown(
    """
    <div class="main-header">
        <h1>🎓 Constructor University | AI Course Advisor & Study Planner</h1>
        <p>MSc in Data Science for Society and Business (DSSB) • Fall 2026 Curriculum Regulations • Module: MDSSB-DSAI-02</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# SIDEBAR: STUDENT PROFILE INPUT FORM
# ==============================================================================
with st.sidebar:
    st.header("👤 Student Profile & Goals")
    st.caption("Configure your background and preferences to generate your 120 ECTS study plan.")

    background = st.selectbox(
        "Undergraduate Background",
        options=[
            "Social Sciences (Sociology, Politics, Media)",
            "Business & Economics",
            "Computer Science, Math & Engineering",
            "Natural, Environmental & Health Sciences",
            "Humanities (History, Linguistics, Philosophy)",
        ],
        index=0,
    )

    st.subheader("📊 Self-Assessment (1 = Novice, 5 = Advanced)")
    calc_linalg_rating = st.slider(
        "Calculus & Linear Algebra",
        min_value=1,
        max_value=5,
        value=3,
        help="If <= 2, MDE-MET-01 (Calculus & Linear Algebra Refresher) is strongly recommended in Semester 1.",
    )
    prob_stats_rating = st.slider(
        "Probability & Statistics",
        min_value=1,
        max_value=5,
        value=3,
        help="If <= 2, MDE-MET-02 (Probabilities for Graduate Students) is strongly recommended in Semester 1.",
    )
    prog_rating = st.slider(
        "Python & R Programming",
        min_value=1,
        max_value=5,
        value=3,
    )

    st.subheader("🧭 Specialization & Interests")
    preferred_track = st.selectbox(
        "Preferred Elective Track",
        options=[
            "Society and Business",
            "Advanced Data Science",
            "Environment and Health",
            "Custom / Interdisciplinary Mix",
        ],
        index=0,
    )

    interests_text = st.text_area(
        "Career Goals & Topic Interests",
        value="I want to work in FinTech or fight cybercrime using machine learning, data analytics, and network modeling.",
        height=95,
        help="Used by the TF-IDF Cosine Similarity recommender to match module descriptions and topics.",
    )

    assessment_pref = st.selectbox(
        "Assessment Format Preference",
        options=[
            "No Preference",
            "Prefer Project Reports & Term Papers",
            "Prefer Written Exams & Coding",
            "Prefer Presentations",
        ],
        index=1,
    )

    st.subheader("🏢 Internship Replacement Rule (*)")
    internship_choice = st.radio(
        "Select Discovery/Career Path:",
        options=[
            "No, I will do the Capstone Project (Path A)",
            "Yes, I plan to do the 10 ECTS Internship (Path B)",
        ],
        index=0,
        help="Path B replaces the 5 ECTS Capstone Project and TWO of the three 2.5 ECTS Career electives with the 10 ECTS Internship.",
    )
    do_internship = internship_choice.startswith("Yes")

    kept_career_module = "MDSSB-LAW-01"
    if do_internship:
        career_options = {
            "MDSSB-LAW-01": "MDSSB-LAW-01: IT Law (Sem 2, 2.5 ECTS) — Keeps 30/30 ECTS balance",
            "MDSSB-EIR-01": "MDSSB-EIR-01: Ethics & Info Revolution (Sem 3, 2.5 ECTS)",
            "CTLA-LANG-3": "CTLA-LANG-3: Language Skills III (Sem 3, 2.5 ECTS)",
        }
        kept_career_module = st.selectbox(
            "Which ONE 2.5 ECTS Career Elective do you want to keep?",
            options=list(career_options.keys()),
            format_func=lambda k: career_options[k],
            index=0,
        )

    reset_to_ai = st.button("🔄 Reset Electives to AI Top Picks", width="stretch", type="primary")


# ==============================================================================
# RUN RECOMMENDER ENGINE & AUTO-SOLVER
# ==============================================================================
profile = StudentProfile(
    background=background,
    calc_linalg_rating=calc_linalg_rating,
    prob_stats_rating=prob_stats_rating,
    prog_rating=prog_rating,
    preferred_track=preferred_track,
    interests_text=interests_text,
    assessment_pref=assessment_pref,
    do_internship=do_internship,
    kept_career_module=kept_career_module,
)

recommendations = recommend_electives(profile)
auto_electives, auto_notes = auto_assign_electives(recommendations)

# Manage manual overrides in session state while updating automatically when profile changes
profile_signature = (
    background,
    calc_linalg_rating,
    prob_stats_rating,
    prog_rating,
    preferred_track,
    interests_text,
    assessment_pref,
)

if (
    "last_profile_sig" not in st.session_state
    or st.session_state.last_profile_sig != profile_signature
    or reset_to_ai
):
    st.session_state.last_profile_sig = profile_signature
    st.session_state.sem1_elec = auto_electives[1]
    st.session_state.sem2_elec = auto_electives[2]
    st.session_state.sem3_elec = auto_electives[3]


# ==============================================================================
# MULTI-TAB INTERFACE (PART 1 + PART 2 EXTENSION HOOK)
# ==============================================================================
tab_planner, tab_recommender, tab_catalog, tab_part2 = st.tabs(
    [
        "🗓️ 1. Interactive 4-Semester Study Planner",
        "🎯 2. AI Elective Recommender & Scoring",
        "📚 3. Official Fall 2026 Module Catalog",
        "🤖 4. Handbook Assistant",
    ]
)

# ------------------------------------------------------------------------------
# TAB 1: INTERACTIVE 4-SEMESTER STUDY PLANNER
# ------------------------------------------------------------------------------
with tab_planner:
    st.subheader("🛠️ Customize or Override Your 3 Elective Modules (15 ECTS)")
    st.caption(
        "The planner has pre-selected the highest-scoring valid combination of 3 electives below. "
        "Swap any elective to test real-time prerequisite, co-requisite, and semester availability validation."
    )

    all_elective_codes = list(ELECTIVE_MODULES.keys())
    rec_score_lookup = {r.module.code: r.total_score for r in recommendations}

    def format_elective_option(code: str) -> str:
        m = ELECTIVE_MODULES[code]
        sem_str = ",".join(str(s) for s in m.semesters)
        return f"[{rec_score_lookup[code]:.0f} pts] {m.code}: {m.title} ({m.track} | Sem {sem_str})"

    col_e1, col_e2, col_e3 = st.columns(3)
    with col_e1:
        sem1_choice = st.selectbox(
            "Semester 1 Elective (5.0 ECTS)",
            options=all_elective_codes,
            index=all_elective_codes.index(st.session_state.sem1_elec),
            format_func=format_elective_option,
            key="sem1_elec",
        )
    with col_e2:
        sem2_choice = st.selectbox(
            "Semester 2 Elective (5.0 ECTS)",
            options=all_elective_codes,
            index=all_elective_codes.index(st.session_state.sem2_elec),
            format_func=format_elective_option,
            key="sem2_elec",
        )
    with col_e3:
        sem3_choice = st.selectbox(
            "Semester 3 Elective (5.0 ECTS)",
            options=all_elective_codes,
            index=all_elective_codes.index(st.session_state.sem3_elec),
            format_func=format_elective_option,
            key="sem3_elec",
        )

    user_electives = {1: sem1_choice, 2: sem2_choice, 3: sem3_choice}
    is_auto_schedule = user_electives == auto_electives
    plan_result = build_and_validate_study_plan(
        profile=profile,
        selected_electives=user_electives,
        auto_adjustments=auto_notes if is_auto_schedule else [],
    )

    # --- Real-Time Validation Banner ---
    if plan_result.is_valid:
        st.success(
            f"✅ **Valid Study Plan (Total: {plan_result.total_ects:.1f} / 120.0 ECTS)** — "
            "All semester availability, prerequisite, co-requisite, and Internship replacement rules are satisfied."
        )
    else:
        for err in plan_result.errors:
            st.error(f"❌ {err}")

    for adj in plan_result.auto_adjustments:
        st.info(f"⚙️ **{adj}**")

    for warn in plan_result.warnings:
        st.warning(f"⚠️ {warn}")

    st.divider()

    # --- ECTS Tracking Metrics & Progress Bars ---
    st.subheader("📈 ECTS Credit Tracking & Curriculum Compliance")
    m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
    m_col1.metric("Total ECTS (of 120)", f"{plan_result.total_ects:.1f}", delta="Valid" if plan_result.total_ects == 120.0 else "Invalid")
    m_col2.metric("Semester 1 Load", f"{plan_result.semester_ects[1]:.1f} ECTS", delta="Target: 30.0")
    m_col3.metric("Semester 2 Load", f"{plan_result.semester_ects[2]:.1f} ECTS", delta="Target: 30.0" if plan_result.semester_ects[2] == 30 else f"{plan_result.semester_ects[2] - 30:+.1f} (Internship shift)")
    m_col4.metric("Semester 3 Load", f"{plan_result.semester_ects[3]:.1f} ECTS", delta="Target: 30.0" if plan_result.semester_ects[3] == 30 else f"{plan_result.semester_ects[3] - 30:+.1f} (Internship shift)")
    m_col5.metric("Semester 4 (Thesis)", f"{plan_result.semester_ects[4]:.1f} ECTS", delta="Target: 30.0")

    # Area Progress Bars
    p_cols = st.columns(6)
    area_targets_display = [
        ("Core", 30.0),
        ("Methods", 15.0),
        ("Elective", 15.0),
        ("Discovery", 10.0 if do_internship else 15.0),
        ("Career", 20.0 if do_internship else 15.0),
        ("Master Thesis", 30.0),
    ]
    for idx, (area_name, target_val) in enumerate(area_targets_display):
        actual_val = plan_result.area_ects.get(area_name, 0.0)
        ratio = min(1.0, actual_val / target_val) if target_val > 0 else 1.0
        with p_cols[idx]:
            st.caption(f"**{area_name}**: {actual_val:.1f} / {target_val:.1f} CP")
            st.progress(ratio)

    st.divider()

    # --- Semester-by-Semester Study Plan Tables ---
    st.subheader("🗓️ 4-Semester Study & Examination Plan")
    full_df = plan_to_dataframe(plan_result)

    sem_col1, sem_col2 = st.columns(2)
    for sem_num, container in [(1, sem_col1), (2, sem_col2), (3, sem_col1), (4, sem_col2)]:
        with container:
            st.markdown(f"#### Semester {sem_num} ({plan_result.semester_ects[sem_num]:.1f} ECTS)")
            sem_df = full_df[full_df["Semester"] == f"Semester {sem_num}"][
                ["Code", "Module Title", "Area", "Status", "Assessment Type", "ECTS"]
            ]
            st.dataframe(sem_df, width="stretch", hide_index=True)

    st.divider()

    # --- Workload Distribution by Assessment Type & Export ---
    w_col1, w_col2 = st.columns([3, 2])
    with w_col1:
        st.subheader("⚖️ Workload Breakdown by Assessment Type (ECTS)")
        workload_df = (
            full_df.groupby("Category")["ECTS"]
            .sum()
            .reset_index()
            .sort_values(by="ECTS", ascending=False)
        )
        st.bar_chart(workload_df.set_index("Category")["ECTS"])
    with w_col2:
        st.subheader("📥 Export Personalized Study Plan")
        st.write(
            "Download your verified 4-semester MSc DSSB curriculum schedule as a CSV spreadsheet "
            "or formatted Markdown academic advising report."
        )
        csv_bytes = full_df.to_csv(index=False).encode("utf-8")
        md_report = generate_markdown_report(profile, plan_result)

        st.download_button(
            label="📊 Download Study Plan as CSV",
            data=csv_bytes,
            file_name="DSSB_Fall2026_Study_Plan.csv",
            mime="text/csv",
            width="stretch",
        )
        st.download_button(
            label="📝 Download Advising Report as Markdown (.md)",
            data=md_report.encode("utf-8"),
            file_name="DSSB_Fall2026_Advising_Report.md",
            mime="text/markdown",
            width="stretch",
        )

# ------------------------------------------------------------------------------
# TAB 2: AI ELECTIVE RECOMMENDER & EXPLAINABLE SCORING
# ------------------------------------------------------------------------------
with tab_recommender:
    st.subheader("🎯 Hybrid Elective Recommender Ranking (All 14 Modules)")
    st.write(
        "Each module is scored using **TF-IDF Cosine Similarity** against your free-text career goals, "
        "combined with rule-based boosts for **Track Alignment**, **Remedial Math/Stats Needs**, "
        "**Undergraduate Background Synergy**, and **Assessment Preferences**."
    )

    for rank, rec in enumerate(recommendations, start=1):
        mod = rec.module
        sem_badges = ", ".join(f"Sem {s}" for s in mod.semesters)
        prereq_badge = f" | 🔒 **Prereq:** `{', '.join(mod.prerequisites)}`" if mod.prerequisites else ""
        coreq_badge = f" | 🔗 **Co-req:** `{', '.join(mod.corequisites)}`" if mod.corequisites else ""
        in_plan_badge = " ✅ <em>(Scheduled in Plan)</em>" if mod.code in user_electives.values() else ""

        with st.container():
            card_html = f"""
                <div class="rec-card">
                    <strong>#{rank} • {mod.code}: {mod.title}</strong> {in_plan_badge}
                    <span style="float:right; background:#0054a6; color:white; padding:2px 10px; border-radius:12px; font-size:0.85rem;">
                        {rec.total_score:.1f} pts
                    </span><br/>
                    <small style="color:#4a5568;">
                        <strong>Track:</strong> {mod.track} | <strong>Available:</strong> {sem_badges} |
                        <strong>Assessment:</strong> {mod.assessment} | <strong>ECTS:</strong> {mod.ects:.1f}
                        {prereq_badge}{coreq_badge}
                    </small>
                    <p style="margin:0.45rem 0 0.35rem 0; font-size:0.92rem;">{mod.description}</p>
                </div>
                """
            st.markdown("\n".join(line.strip() for line in card_html.splitlines()), unsafe_allow_html=True)
            with st.expander(f"💡 Why {mod.code}? View Explainable Score Breakdown"):
                st.markdown("**Key Recommendation Reasons:**")
                for reason in rec.reasons:
                    st.markdown(f"- {reason}")
                st.caption(
                    f"**Score Components:** Semantic TF-IDF: `{rec.semantic_score} pts` | "
                    f"Track Bonus: `{rec.track_bonus} pts` | Remedial Bonus: `{rec.remedial_bonus} pts` | "
                    f"Background Bonus: `{rec.background_bonus} pts` | Assessment Fit: `{rec.assessment_bonus} pts`"
                )

# ------------------------------------------------------------------------------
# TAB 3: OFFICIAL FALL 2026 MODULE CATALOG
# ------------------------------------------------------------------------------
with tab_catalog:
    st.subheader("📚 Complete MSc DSSB Fall 2026 Module Catalog")
    catalog_rows = []
    for code, m in {**FIXED_AND_CAREER_MODULES, **ELECTIVE_MODULES}.items():
        catalog_rows.append(
            {
                "Code": m.code,
                "Title": m.title,
                "Area": m.area,
                "Track": m.track or "—",
                "Semesters": ", ".join(str(s) for s in m.semesters),
                "Status": m.status,
                "ECTS": m.ects,
                "Assessment": m.assessment,
                "Prerequisites": ", ".join(m.prerequisites) if m.prerequisites else "None",
                "Co-requisites": ", ".join(m.corequisites) if m.corequisites else "None",
                "Coordinator": m.coordinator,
            }
        )
    st.dataframe(pd.DataFrame(catalog_rows), width="stretch", hide_index=True)

# ------------------------------------------------------------------------------
# TAB 4: RAG HANDBOOK ASSISTANT
# ------------------------------------------------------------------------------
with tab_part2:
    plan_notes = "\n".join(f"- {note}" for note in plan_result.errors + plan_result.warnings) or "- None"
    plan_electives = [f"{ELECTIVE_MODULES[code].title} (Sem {sem})" for sem, code in plan_result.selected_electives.items() if code in ELECTIVE_MODULES]
    render_rag_tab(f"{generate_markdown_report(profile, plan_result)}\n\n## 4. Rule Notes\n{plan_notes}", plan_electives)
