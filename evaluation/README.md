Test set and results for the handbook assistant (Nondumiso and Mamata).

- `test_questions.csv`: 25 questions (17 on rules and admission for DSSB and SCM, 3 about the student's own plan, 5 that are not in the documents), each with the expected answer and page, checked against the PDFs.
- `run_eval.py`: asks all questions and saves `results_v2.csv` with the pages search found, the answer, its sources and two empty columns for the judges. The plan questions use the default student profile of the app.
- `results.csv`: first run (questions 1 to 20) with keyword search only.
- `results_v2.csv`: second run (questions 1 to 25), where Claude first rewrites each question into handbook wording before the search.
- `run_plain.py` and `results_plain.csv`: the same 25 questions to the same Claude model without our documents, only told that the student asks about Constructor University in Bremen. This shows what the assistant adds.
- Scoring: two people fill `judge_1` and `judge_2` on their own with correct, partly, wrong, unsupported or missed (says it could not find the answer although it is in the documents), then compare.

Run from the main folder, after the setup in the main `README.md` (about 50 API calls for `run_eval.py`, 25 for `run_plain.py`):

```
python evaluation/run_eval.py
python evaluation/run_plain.py
```
