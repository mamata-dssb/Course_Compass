import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "rag"))

from answer import client, MODEL, text_of

QUESTIONS = Path(__file__).parent / "test_questions.csv"
RESULTS = Path(__file__).parent / "results_plain.csv"

SYSTEM = "You answer questions from students and applicants about master programmes at Constructor University in Bremen."

with QUESTIONS.open(encoding="utf-8") as f:
    questions = list(csv.DictReader(f))

rows = []
for q in questions:
    response = client.messages.create(
        model=MODEL,
        max_tokens=2000,
        system=SYSTEM,
        messages=[{"role": "user", "content": q["question"]}],
    )
    rows.append({
        "id": q["id"],
        "type": q["type"],
        "question": q["question"],
        "expected_answer": q["expected_answer"],
        "expected_source": q["expected_source"],
        "answer": text_of(response),
        "judge_1": "",
        "judge_2": "",
    })
    print(f"{q['id']:>2} done")

with RESULTS.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {len(rows)} answers to {RESULTS.name}")
