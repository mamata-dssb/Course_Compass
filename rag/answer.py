import os
import anthropic
from dotenv import load_dotenv
from search import search

load_dotenv()

MODEL = "claude-haiku-5-5"

FALLBACK = "I could not find this in the official documents. Please check with your academic advisor."

STOP_WORDS = {"stop", "exit", "quit"}

SYSTEM = f"""You answer questions from students and applicants about master programmes at Constructor University.
Use only the numbered sources given with the question.
After each fact, add the source number in square brackets, for example [2].
If the sources do not contain the answer, reply exactly: "{FALLBACK}"
If the question is not about Constructor University programmes, rules or admission, reply with the same exact sentence.
Never guess rules, numbers or dates."""

client = anthropic.Anthropic()


def answer(question):
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY is missing. Add it to the .env file in the main Course_Compass folder.")
    results = search(question)
    sources = "\n\n".join(
        f"[{n}] {chunk['source']}, page {chunk['page']}:\n{chunk['text']}"
        for n, (chunk, _) in enumerate(results, start=1)
    )
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Sources:\n{sources}\n\nQuestion: {question}"}],
    )
    text = "".join(block.text for block in response.content if block.type == "text")
    if response.stop_reason == "max_tokens":
        text += "\n\n(Answer cut off. Please ask a shorter or more specific question.)"
    if text.strip().strip('"') == FALLBACK:
        return text, []
    return text, results


if __name__ == "__main__":
    while True:
        question = input("\nQuestion (press Enter or type stop to end): ").strip()
        if not question or question.lower() in STOP_WORDS:
            break
        text, results = answer(question)
        print("\n" + text)
        if results:
            print("\nSources:")
        for n, (chunk, _) in enumerate(results, start=1):
            print(f"[{n}] {chunk['source']}, page {chunk['page']}")
