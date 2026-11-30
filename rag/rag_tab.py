import re
import streamlit as st
from answer import answer, FALLBACK

DOC_NAMES = {
    "DSSB_MSc_HandBook_2026.pdf": "DSSB Handbook 2026",
    "SCM_MSc_Handbook_2026.pdf": "SCM Handbook 2026",
    "master_policies_v8.2_vf.pdf": "Master Policies v8.2",
    "Admission_Enrollment_Policy_v3.1.pdf": "Admission Policy v3.1",
    "entrance_policy_v1.3.pdf": "Entrance Policy v1.3",
}

EXAMPLES = [
    ("English test score", "What English test score do I need to apply?"),
    ("Internship instead of capstone", "Can I replace the capstone project with an internship?"),
    ("Grade to pass a module", "What grade do I need to pass a module?"),
    ("My electives and semesters", "Are the electives in my plan in the right semesters?"),
]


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

    question = st.chat_input("Ask about programme rules, modules or admission requirements") or clicked
    if question:
        st.session_state.rag_chat.append({"role": "user", "content": question})
        with st.spinner("Searching the official documents..."):
            try:
                plan = plan_text if use_plan else None
                terms = " ".join(plan_electives or []) if use_plan else ""
                text, results = answer(question, plan, terms)
                st.session_state.rag_chat.append({"role": "assistant", "content": text, "sources": results, "plan": plan})
            except Exception as error:
                st.session_state.rag_chat.append({"role": "assistant", "content": f"⚠️ {error}"})
        st.rerun()

    if st.session_state.rag_chat and st.button("Clear chat", key="rag_clear"):
        st.session_state.rag_chat = []
        st.rerun()
