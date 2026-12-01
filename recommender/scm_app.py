import numpy as np
import pandas as pd
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from curriculum_data import ALL_MODULES
from scm_data import SCM_FIXED_MODULES, SCM_ELECTIVE_MODULES

ASSESSMENT_PREFERENCES = {
    "Prefer Project Reports & Term Papers": ["Project Report", "Term Paper"],
    "Prefer Written Exams & Coding": ["Written Exam", "Mixed (Exam + Code/Report)"],
    "Prefer Presentations": ["Presentation/Poster"],
}
SCM_PLAN_CODES = set(SCM_FIXED_MODULES) | set(SCM_ELECTIVE_MODULES)
AREA_ORDER = ["Core", "Math & Methods", "Research & Discovery", "Career", "Elective", "Internship", "Master Thesis"]


def module_title(code):
    module = SCM_FIXED_MODULES.get(code) or SCM_ELECTIVE_MODULES.get(code) or ALL_MODULES.get(code)
    return module.title if module else code


def score_electives(interests, assessment_pref):
    electives = list(SCM_ELECTIVE_MODULES.values())
    if interests.strip():
        corpus = [f"{m.title} {m.description}" for m in electives]
        matrix = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform(corpus + [interests])
        sims = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
        top = float(np.max(sims)) if np.max(sims) > 0 else 1.0
        semantic = (sims / top) * 35.0 + sims * 10.0
    else:
        semantic = np.full(len(electives), 15.0)
    ranked = []
    for module, sem_score in zip(electives, semantic):
        reasons = []
        if interests.strip() and sem_score >= 18.0:
            reasons.append(f"Matches your career and topic interests ({sem_score:.0f} pts)")
        bonus = 12.0 if module.assessment_category in ASSESSMENT_PREFERENCES.get(assessment_pref, []) else 0.0
        if bonus:
            reasons.append(f"Matches your preference for {module.assessment_category}s (+12 pts)")
        if not reasons:
            reasons.append("Adds breadth to your third semester")
        ranked.append({"module": module, "score": float(sem_score) + bonus, "semantic": float(sem_score), "bonus": bonus, "reasons": reasons})
    return sorted(ranked, key=lambda r: r["score"], reverse=True)


def build_plan(elective_codes, do_internship):
    semesters = {s: [m for m in SCM_FIXED_MODULES.values() if m.semesters == [s] and m.code != "MSCM-INT-01"] for s in (1, 2, 3, 4)}
    semesters[3] += [SCM_ELECTIVE_MODULES[c] for c in elective_codes]
    if do_internship:
        semesters[3].append(SCM_FIXED_MODULES["MSCM-INT-01"])
    errors, warnings = [], []
    needed = 1 if do_internship else 3
    if len(elective_codes) != needed:
        errors.append(
            f"Choose exactly {needed} elective{'s' if needed > 1 else ''} for semester 3"
            + (" (the internship replaces two of the three electives)." if do_internship else ".")
        )
    for sem, modules in semesters.items():
        earlier = {m.code for s in range(1, sem) for m in semesters[s]}
        same_or_earlier = earlier | {m.code for m in modules}
        for m in modules:
            for pre in m.prerequisites:
                if pre not in SCM_PLAN_CODES:
                    warnings.append(
                        f"{m.code} ({m.title}) lists {pre} ({module_title(pre)}) as a prerequisite, which is not part of the SCM plan. "
                        "Please check with your academic advisor."
                    )
                elif pre not in earlier:
                    errors.append(f"{m.code} ({m.title}) needs {pre} ({module_title(pre)}) in an earlier semester.")
            for co in m.corequisites:
                if co not in same_or_earlier:
                    errors.append(f"{m.code} ({m.title}) needs {co} ({module_title(co)}) in the same or an earlier semester.")
    semester_ects = {s: sum(m.ects for m in modules) for s, modules in semesters.items()}
    area_ects = {a: sum(m.ects for ms in semesters.values() for m in ms if m.area == a) for a in AREA_ORDER}
    total = sum(semester_ects.values())
    if abs(total - 120.0) > 1e-5:
        errors.append(f"The plan has {total:.1f} ECTS instead of 120.0 ECTS.")
    return {"semesters": semesters, "semester_ects": semester_ects, "area_ects": area_ects, "total": total, "errors": errors, "warnings": warnings}


def plan_markdown(plan, assessment_pref, do_internship):
    lines = [
        "# MSc SCM Study Plan (Fall 2026)",
        "",
        f"- **Assessment Preference:** {assessment_pref}",
        f"- **Semester 3 Path:** {'Internship (10 ECTS) plus 1 elective' if do_internship else '3 electives'}",
        f"- **Validation Status:** {'VALID (passes all rule checks in this app)' if not plan['errors'] else 'INVALID (contains rule violations)'}",
    ]
    for sem, modules in plan["semesters"].items():
        lines += [f"\n### Semester {sem} ({plan['semester_ects'][sem]:.1f} ECTS)", "| Code | Module Title | Area | Assessment | ECTS |", "| --- | --- | --- | --- | --- |"]
        lines += [f"| {m.code} | {m.title} | {m.area} | {m.assessment} | {m.ects:.1f} |" for m in modules]
    notes = "\n".join(f"- {n}" for n in plan["errors"] + plan["warnings"]) or "- None"
    return "\n".join(lines) + f"\n\n## Rule Notes\n{notes}"


def render_scm_app(render_rag_tab):
    st.markdown(
        '<div class="main-header"><h1>🎓 Constructor University | AI Course Advisor & Study Planner</h1>'
        "<p>MSc in Supply Chain Management (SCM) • Fall 2026 Curriculum Regulations • Module: MDSSB-DSAI-02</p></div>",
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("👤 Student Profile & Goals")
        st.caption("Semesters 1, 2 and 4 are fixed in the SCM programme. In semester 3 you choose your electives.")
        interests = st.text_area(
            "Career Goals & Topic Interests",
            value="I want to work in logistics and use data analytics to improve supply chains.",
            height=110,
        )
        assessment_pref = st.selectbox("Assessment Format Preference", ["No Preference", *ASSESSMENT_PREFERENCES], index=1)
        do_internship = st.radio(
            "Semester 3 path",
            ["3 electives", "Internship (10 ECTS) plus 1 elective"],
            help="SCM Handbook 2026, p.12: students can replace two modules from the Elective Area with an internship.",
        ).startswith("Internship")

    ranked = score_electives(interests, assessment_pref)
    score_of = {r["module"].code: r["score"] for r in ranked}
    needed = 1 if do_internship else 3

    tab_plan, tab_rec, tab_cat, tab_rag = st.tabs(
        ["🗓️ 1. Study Planner", "🎯 2. Elective Recommender & Scoring", "📚 3. Official Fall 2026 Module Catalog", "🤖 4. Handbook Assistant"]
    )

    with tab_plan:
        st.subheader("🛠️ Choose Your Semester 3 Electives")
        st.caption(f"Pre-selected: the {needed} highest-scoring elective{'s' if needed > 1 else ''}. Change the choice to test the rules.")
        chosen = st.multiselect(
            "Semester 3 electives (5.0 ECTS each)",
            options=[r["module"].code for r in ranked],
            default=[r["module"].code for r in ranked[:needed]],
            max_selections=needed,
            format_func=lambda c: f"[{score_of[c]:.0f} pts] {c}: {SCM_ELECTIVE_MODULES[c].title}",
            key=f"scm_electives_{needed}",
        )
        plan = build_plan(chosen, do_internship)
        if plan["errors"]:
            for error in plan["errors"]:
                st.error(f"❌ {error}")
        else:
            st.success(f"✅ **Valid Study Plan (Total: {plan['total']:.1f} / 120.0 ECTS)**: all semester, prerequisite and elective rules in this app are satisfied.")
        for warning in plan["warnings"]:
            st.warning(f"⚠️ {warning}")

        cols = st.columns(5)
        cols[0].metric("Total ECTS (of 120)", f"{plan['total']:.1f}")
        for sem in (1, 2, 3, 4):
            cols[sem].metric(f"Semester {sem}", f"{plan['semester_ects'][sem]:.1f} ECTS")
        st.caption(" | ".join(f"**{a}:** {e:.1f} ECTS" for a, e in plan["area_ects"].items() if e))

        left, right = st.columns(2)
        for sem in (1, 2, 3, 4):
            with (left if sem in (1, 3) else right):
                st.markdown(f"#### Semester {sem} ({plan['semester_ects'][sem]:.1f} ECTS)")
                st.dataframe(
                    pd.DataFrame([{"Code": m.code, "Module Title": m.title, "Area": m.area, "Assessment": m.assessment, "ECTS": m.ects} for m in plan["semesters"][sem]]),
                    width="stretch",
                    hide_index=True,
                )

    with tab_rec:
        st.subheader("🎯 Elective Ranking (5 Semester 3 Electives)")
        st.write("Each elective is scored with **TF-IDF Cosine Similarity** against your career goals, plus a bonus when it matches your **assessment preference**.")
        for rank, r in enumerate(ranked, start=1):
            m = r["module"]
            badge = " ✅ <em>(In your plan)</em>" if m.code in chosen else ""
            prereq = f" | 🔒 <strong>Prereq:</strong> {', '.join(m.prerequisites)}" if m.prerequisites else ""
            card = f"""
                <div class="rec-card">
                <strong>#{rank} • {m.code}: {m.title}</strong>{badge}
                <span style="float:right; background:#0054a6; color:white; padding:2px 10px; border-radius:12px; font-size:0.85rem;">{r['score']:.1f} pts</span><br/>
                <small style="color:#4a5568;"><strong>Available:</strong> Sem 3 | <strong>Assessment:</strong> {m.assessment} | <strong>ECTS:</strong> {m.ects:.1f}{prereq}</small>
                <p style="margin:0.45rem 0 0.35rem 0; font-size:0.92rem;">{m.description}</p>
                </div>
            """
            st.markdown("\n".join(line.strip() for line in card.splitlines()), unsafe_allow_html=True)
            with st.expander(f"💡 Why {m.code}? View score breakdown"):
                for reason in r["reasons"]:
                    st.markdown(f"- {reason}")
                st.caption(f"Semantic TF-IDF: {r['semantic']:.1f} pts | Assessment fit: {r['bonus']:.1f} pts")

    with tab_cat:
        st.subheader("📚 Complete MSc SCM Fall 2026 Module Catalog")
        st.dataframe(
            pd.DataFrame([
                {
                    "Code": m.code, "Title": m.title, "Area": m.area, "Semesters": ", ".join(map(str, m.semesters)),
                    "Status": m.status, "ECTS": m.ects, "Assessment": m.assessment,
                    "Prerequisites": ", ".join(m.prerequisites) or "None", "Co-requisites": ", ".join(m.corequisites) or "None",
                    "Coordinator": m.coordinator,
                }
                for m in {**SCM_FIXED_MODULES, **SCM_ELECTIVE_MODULES}.values()
            ]),
            width="stretch",
            hide_index=True,
        )

    with tab_rag:
        electives = [f"{SCM_ELECTIVE_MODULES[c].title} (Sem 3)" for c in chosen]
        render_rag_tab(plan_markdown(plan, assessment_pref, do_internship), electives)
