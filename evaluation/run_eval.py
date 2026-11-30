import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(ROOT / "rag"))
sys.path.append(str(ROOT / "recommender"))

from answer import answer, FALLBACK, PLAN_WORDS
from search import search
from curriculum_data import ELECTIVE_MODULES
from planner_engine import (
    StudentProfile,
    recommend_electives,
    auto_assign_electives,
    build_and_validate_study_plan,
    generate_markdown_report,
)

QUESTIONS = Path(__file__).parent / "test_questions.csv"
RESULTS = Path(__file__).parent / "results.csv"

profile = StudentProfile(
    background="Social Sciences (Sociology, Politics, Media)",
    calc_linalg_rating=3,
    prob_stats_rating=3,
    prog_rating=3,
    preferred_track="Society and Business",
    interests_text="I want to work in FinTech or fight cybercrime using machine learning, data analytics, and network modeling.",
    assessment_pref="Prefer Project Reports & Term Papers",
    do_internship=False,
)
electives, notes = auto_assign_electives(recommend_electives(profile))
plan = build_and_validate_study_plan(profile, electives, notes)
plan_notes = "\n".join(f"- {note}" for note in plan.errors + plan.warnings) or "- None"
plan_text = f"{generate_markdown_report(profile, plan)}\n\n## 4. Rule Notes\n{plan_notes}"
plan_terms = " ".join(f"{ELECTIVE_MODULES[code].title} (Sem {sem})" for sem, code in electives.items())

with QUESTIONS.open(encoding="utf-8") as f:
    questions = list(csv.DictReader(f))

rows = []
for q in questions:
    is_plan = q["type"] == "plan"
    text, _ = answer(q["question"], plan_text if is_plan else None, plan_terms if is_plan else "")
    query = f"{q['question']} {plan_terms}" if is_plan and PLAN_WORDS.search(q["question"]) else q["question"]
    found = [f"{chunk['source']}:{chunk['page']}" for chunk, _ in search(query)]
    expected = [p for p in q["expected_pages"].split(";") if p]
    if expected:
        page_found = "yes" if any(p in found for p in expected) else "no"
    else:
        page_found = "n/a"
    rows.append({
        "id": q["id"],
        "type": q["type"],
        "question": q["question"],
        "expected_answer": q["expected_answer"],
        "expected_source": q["expected_source"],
        "page_found": page_found,
        "said_not_found": "yes" if FALLBACK in text else "no",
        "answer": text,
        "sources": "; ".join(found),
        "judge_1": "",
        "judge_2": "",
    })
    print(f"{q['id']:>2} page_found={page_found:<4} said_not_found={rows[-1]['said_not_found']}")

with RESULTS.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {len(rows)} answers to {RESULTS.name}")
