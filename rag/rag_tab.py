import streamlit as st
from answer import answer


def render_rag_tab():
    st.subheader("🤖 Handbook Assistant")
    st.caption(
        "Answers come only from the official university documents and show their sources. "
        "Questions are sent to the Claude API to create the answer and are not stored by this app. "
        "Please do not enter personal data, and confirm important decisions with your academic advisor."
    )

    if "rag_chat" not in st.session_state:
        st.session_state.rag_chat = []

    chat_box = st.container(height=480)
    for message in st.session_state.rag_chat:
        with chat_box.chat_message(message["role"]):
            st.markdown(message["content"])
            for n, (chunk, _) in enumerate(message.get("sources", []), start=1):
                with st.expander(f"[{n}] {chunk['source']}, page {chunk['page']}"):
                    st.write(chunk["text"])

    question = st.chat_input("Ask about programme rules, modules or admission requirements")
    if question:
        st.session_state.rag_chat.append({"role": "user", "content": question})
        with st.spinner("Searching the official documents..."):
            try:
                text, results = answer(question)
                st.session_state.rag_chat.append({"role": "assistant", "content": text, "sources": results})
            except Exception as error:
                st.session_state.rag_chat.append({"role": "assistant", "content": f"⚠️ {error}"})
        st.rerun()
