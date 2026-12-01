Test set and results for the handbook assistant (Nondumiso and Mamata).

- `test_questions.csv`: 25 questions (17 on rules and admission for DSSB and SCM, 3 about the student's own plan, 5 that are not in the documents), each with the expected answer and page, checked against the PDFs.
- `run_eval.py`: asks all questions and saves `results_v2.csv` with the pages search found, the answer, its sources and two empty columns for the judges. The plan questions use the default student profile of the app.
- `results.csv`: first run (questions 1 to 20) with keyword search only.
- `results_v2.csv`: second run (questions 1 to 25), where Claude first rewrites each question into handbook wording before the search.
- Scoring: two people fill `judge_1` and `judge_2` on their own with correct, partly, wrong or unsupported, then compare.

Run from the main folder, after the setup in the main `README.md` (about 50 API calls):

```
python evaluation/run_eval.py
```
