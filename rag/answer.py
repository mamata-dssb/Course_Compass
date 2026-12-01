import os
import re
import anthropic
from dotenv import load_dotenv
from search import search

load_dotenv()

MODEL = "claude-haiku-5-5"

FALLBACK = "I could not find this in the official documents. Please check with your academic advisor."

STOP_WORDS = {"stop", "exit", "quit"}

PLAN_WORDS = re.compile(r"\b(my|plan|electives?)\b", re.IGNORECASE)

SYSTEM = f"""You answer questions from students and applicants about master programmes at Constructor University.
Use only the numbered sources given with the question.
After each fact, add the source number in square brackets, for example [2].
If the sources do not contain the answer, reply exactly: "{FALLBACK}"
If the question is not about Constructor University programmes, rules or admission, reply with the same exact sentence.
Some questions come with the student's own study plan, marked [Plan]. Use it only for facts about this student's plan and cite those facts as [Plan].
Rules, numbers and dates must still come from the numbered sources.
Earlier messages are only context for follow-up questions. Cite only the sources given with the current question.
Never guess rules, numbers or dates."""

REWRITE = """Rewrite the student's question as 5 to 10 search keywords in the formal wording used in university study regulations and programme handbooks.
If the question is a follow-up, use the earlier question to make it complete.
Reply with the keywords only, on one line."""

client = anthropic.Anthropic()


def text_of(response):
    return "".join(block.text for block in response.content if block.type == "text").strip()


def find_sources(question, plan_terms="", history=None):
    earlier = f"Earlier question: {history[-1][0]}\n" if history else ""
    keywords = text_of(client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=REWRITE,
        messages=[{"role": "user", "content": f"{earlier}Question: {question}"}],
    ))
    query = f"{question} {keywords}"
    if plan_terms and PLAN_WORDS.search(question):
        query = f"{query} {plan_terms}"
    return search(query)


def generate(question, results, plan_text=None, history=None):
    sources = "\n\n".join(
        f"[{n}] {chunk['source']}, page {chunk['page']}:\n{chunk['text']}"
        for n, (chunk, _) in enumerate(results, start=1)
    )
    plan_block = f"Student study plan [Plan]:\n{plan_text}\n\n" if plan_text else ""
    messages = []
    for earlier_question, earlier_answer in history or []:
        messages += [{"role": "user", "content": earlier_question}, {"role": "assistant", "content": earlier_answer}]
    messages.append({"role": "user", "content": f"{plan_block}Sources:\n{sources}\n\nQuestion: {question}"})
    response = client.messages.create(model=MODEL, max_tokens=2000, system=SYSTEM, messages=messages)
    text = text_of(response)
    if response.stop_reason == "max_tokens":
        text += "\n\n(Answer cut off. Please ask a shorter or more specific question.)"
    return text


def answer(question, plan_text=None, plan_terms="", history=None, results=None):
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it to the .env file in the main Course_Compass folder.")
    if results is None:
        results = find_sources(question, plan_terms, history)
    text = generate(question, results, plan_text, history)
    if text.strip('"') == FALLBACK:
        return text, []
    return text, results


if __name__ == "__main__":
    history = []
    while True:
        question = input("\nQuestion (press Enter or type stop to end): ").strip()
        if not question or question.lower() in STOP_WORDS:
            break
        text, results = answer(question, history=history[-2:])
        history.append((question, text))
        print("\n" + text)
        if results:
            print("\nSources:")
        for n, (chunk, _) in enumerate(results, start=1):
            print(f"[{n}] {chunk['source']}, page {chunk['page']}")
