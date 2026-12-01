import re
import streamlit as st
from answer import answer, FALLBACK
from search import chunks

DOC_NAMES = {
    "DSSB_MSc_HandBook_2026.pdf": "DSSB Handbook 2026",
    "SCM_MSc_Handbook_2026.pdf": "SCM Handbook 2026",
    "master_policies_v8.2_vf.pdf": "Master Policies v8.2",
    "Admission_Enrollment_Policy_v3.1.pdf": "Admission Policy v3.1",
    "entrance_policy_v1.3.pdf": "Entrance Policy v1.3",
}

ENGLISH_MINIMUM = {"TOEFL": (90.0, 120.0, 1.0), "IELTS": (6.5, 9.0, 0.5), "Duolingo": (110.0, 160.0, 5.0)}

DEGREE_RULES = {
    "MSc DSSB": (
        "For students with a strong background in the social sciences, such as anthropology, business, economics, "
        "demography, management science, media science, political science, psychology, social history, or sociology. "
        "Also open to learners from the humanities, natural sciences or other areas with a quantitative orientation.",
        "DSSB Handbook 2026, p.8",
        ("DSSB_MSc_HandBook_2026.pdf", 8),
    ),
    "MSc SCM": (
        "At least a good bachelor's degree in business administration, logistics, economics, industrial engineering "
        "and management, or information technology.",
        "SCM Handbook 2026, p.9",
        ("SCM_MSc_Handbook_2026.pdf", 9),
    ),
}

DOCUMENTS = [
    "Letter of motivation",
    "Curriculum vitae (CV)",
    "Official or certified copies of university transcripts",
    "Bachelor's degree certificate or equivalent",
    "Language proficiency test results",
    "Copy of passport",
    "Letter of recommendation (optional)",
]

EXAMPLES = [
    ("English test score", "What English test score do I need to apply?"),
    ("Internship instead of capstone", "Can I replace the capstone project with an internship?"),
    ("Grade to pass a module", "What grade do I need to pass a module?"),
    ("My electives and semesters", "Are the electives in my plan in the right semesters?"),
]


def render_applicant_check():
    with st.expander("🎓 Applicant check: do I meet the minimum requirements?"):
        programme = st.radio("Programme", list(DEGREE_RULES), horizontal=True, key="applicant_programme")
        left, right = st.columns(2)
        test = left.selectbox("English test", list(ENGLISH_MINIMUM), key="applicant_test")
        minimum, maximum, step = ENGLISH_MINIMUM[test]
        score = right.number_input(f"Your {test} score", min_value=0.0, max_value=maximum, value=minimum, step=step, format="%.1f" if test == "IELTS" else "%.0f", key=f"applicant_score_{test}")
        source = "DSSB Handbook 2026, p.10" if programme == "MSc DSSB" else "SCM Handbook 2026, p.9"
        if score >= minimum:
            st.success(f"Your {test} score of {score:g} meets the minimum of {minimum:g} ({source}).")
        else:
            st.error(f"Your {test} score of {score:g} is below the minimum of {minimum:g} ({source}).")
        rule, rule_source, _ = DEGREE_RULES[programme]
        st.markdown(f"**Degree background:** {rule} ({rule_source})")
        docs_source = "DSSB Handbook 2026, p.9-10" if programme == "MSc DSSB" else "SCM Handbook 2026, p.9"
        st.markdown(f"**Documents to submit** ({docs_source}):")
        st.markdown("\n".join(f"- {doc}" for doc in DOCUMENTS))
        subject = st.text_input("Your bachelor subject", placeholder="for example Business Administration", key="applicant_subject")
        st.caption("Admission is selective, so meeting these minimums is not an admission decision. Please confirm with the admissions office.")
        if subject.strip() and st.button("Ask the assistant about my degree", key="applicant_ask"):
            question = f"I have a bachelor's degree in {subject.strip()}. Does this background fit the {programme} programme?"
            source, page = DEGREE_RULES[programme][2]
            return question, [(c, 0) for c in chunks if c["source"] == source and c["page"] == page]
    return None, None


def render_rag_tab(plan_text=None, plan_electives=None):
    st.markdown(
        '<div style="background: linear-gradient(90deg, #002b5c 0%, #0054a6 100%); color: white; '
        'padding: 0.9rem 1.2rem; border-radius: 0.6rem; margin-bottom: 0.8rem;">'
        '<b style="font-size: 1.25rem;">📘 Handbook Assistant</b><br>'
        '<span style="color: #dce8f7;">Ask about programme rules, modules and admission. Every answer shows the page it comes from.</span>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.caption(
        "Answers come only from the official university documents and show their sources. "
        "Questions are sent to the Claude API to create the answer and are not stored by this app. "
        "Please do not enter personal data, and confirm important decisions with your academic advisor."
    )

    steps = st.columns(3)
    for column, (title, text) in zip(steps, [
        ("1. Search", "Finds the 5 best matching parts of 5 official documents"),
        ("2. Your plan", "Adds your study plan from tab 1, if you allow it"),
        ("3. Answer", "Answers only from those sources and shows the page"),
    ]):
        with column.container(border=True):
            st.markdown(f"**{title}**")
            st.caption(text)

    degree_question, degree_sources = render_applicant_check()

    use_plan = plan_text is not None and st.toggle(
        "Use my study plan from tab 1",
        value=True,
        help="Sends your background, skill ratings, choices and modules per semester with the question. Your free-text career goals are not sent.",
    )
    if use_plan and plan_electives:
        st.info("Using your plan. Electives: " + ", ".join(plan_electives))

    if "rag_chat" not in st.session_state:
        st.session_state.rag_chat = []

    clicked = None
    buttons = st.columns(len(EXAMPLES))
    for n, (column, (label, example)) in enumerate(zip(buttons, EXAMPLES)):
        if column.button(label, key=f"rag_example_{n}", help=example):
            clicked = example

    chat_box = st.container(height=480)
    for message in st.session_state.rag_chat:
        with chat_box.chat_message(message["role"], avatar="📘" if message["role"] == "assistant" else None):
            if message["content"].strip().strip('"') == FALLBACK:
                st.info(message["content"])
            else:
                st.markdown(message["content"])
            cited = {n.strip() for group in re.findall(r"\[([\d,\s]+)\]", message["content"]) for n in group.split(",")}
            for n, (chunk, _) in enumerate(message.get("sources", []), start=1):
                if str(n) in cited:
                    with st.expander(f"[{n}] {DOC_NAMES.get(chunk['source'], chunk['source'])}, page {chunk['page']}"):
                        st.write(chunk["text"])
            if message.get("plan") and "[Plan]" in message["content"]:
                with st.expander("[Plan] Your study plan from tab 1"):
                    st.markdown(message["plan"])

    question = st.chat_input("Ask about programme rules, modules or admission requirements") or clicked or degree_question
    if question:
        chat = st.session_state.rag_chat
        history = [(q["content"], a["content"]) for q, a in zip(chat[::2], chat[1::2]) if not a["content"].startswith("⚠️")][-2:]
        chat.append({"role": "user", "content": question})
        with st.spinner("Searching the official documents..."):
            try:
                plan = plan_text if use_plan else None
                terms = " ".join(plan_electives or []) if use_plan else ""
                if question == degree_question:
                    text, results = answer(question, history=history, results=degree_sources)
                else:
                    text, results = answer(question, plan, terms, history)
                st.session_state.rag_chat.append({"role": "assistant", "content": text, "sources": results, "plan": plan})
            except Exception as error:
                st.session_state.rag_chat.append({"role": "assistant", "content": f"⚠️ {error}"})
        st.rerun()

    if st.session_state.rag_chat and st.button("Clear chat", key="rag_clear"):
        st.session_state.rag_chat = []
        st.rerun()
