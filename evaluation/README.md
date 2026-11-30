Test set and results for the handbook assistant (Nondumiso and Mamata).

- `test_questions.csv`: 20 questions (12 on rules and admission, 3 about the student's own plan, 5 that are not in the documents), each with the expected answer and page, checked against the PDFs.
- `run_eval.py`: asks all 20 questions and saves `results.csv` with the pages search found, the answer, its sources and two empty columns for the judges. The plan questions use the default student profile of the app.
- Scoring: two people fill `judge_1` and `judge_2` on their own with correct, partly, wrong or unsupported, then compare.

Run from the main folder, after the setup in the main `README.md` (about 20 API calls):

```
python evaluation/run_eval.py
```
