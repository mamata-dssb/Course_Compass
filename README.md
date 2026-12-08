# Course Compass

Course planner and handbook assistant for master students at Constructor University, built for the module AI in Business and Society (MDSSB-DSAI-02), Fall 2026.

The app has four tabs:

1. **Study planner:** builds a 4 semester plan with 120 ECTS for the MSc DSSB or the MSc SCM from the student's background and interests, and checks semester availability, prerequisites and the 120 ECTS total.
2. **Elective recommender:** ranks the electives (14 in DSSB, 5 in SCM) for the student and shows how each score is made.
3. **Module catalog:** all modules of the chosen programme from its 2026 handbook.
4. **Handbook assistant:** answers questions about programme rules and admission from five official documents and shows the page each fact comes from. If the student allows it, it also uses their plan from tab 1. An applicant check compares an English test score with the minimum and lists the documents to submit.

The planner and the assistant cover both the MSc DSSB and the MSc SCM.

## Results

We tested the handbook assistant on 25 questions with known answers: 17 on rules and admission, 3 about the student's own plan, and 5 whose answers are not in the documents. Two people scored every answer (19 of 25 the same when scored independently, all 25 after discussion).

- 20 of 25 questions were handled correctly with question rewriting before the search, including a correct refusal for all 5 questions that are not in the documents.
- On the 20 answerable questions, the assistant answered 15 fully correctly. The same model without our documents answered 0 fully correctly.
- On the 15 answerable questions tested in both runs, the correct source page was found for 13 with question rewriting and 12 without it.
- One answer had a wrong detail: it misread the internship semester from a table.

## How the handbook assistant works

Claude rewrites the question into handbook wording, BM25 keyword search picks the best 5 of about 425 text pieces from 5 PDFs, and Claude answers only from those pieces with a page citation after each fact. If the student allows it, their study plan from tab 1 is added and cited as [Plan]. If the answer is not in the documents, it refuses instead of guessing.

Built with Python, Streamlit, pypdf, rank-bm25 and the Claude API.

## Limitations and next steps

- Keyword search still misses 4 of 20 answerable test questions.
- One answer misread a detail from a table.
- Course data was entered by hand from the 2026 handbooks.
- The recommender has not yet been tested with students.

Next: search by meaning rather than keywords only, a blind test of the recommendations against a simple popularity list, clarifying the open handbook points with the programme, and adding more programmes.

## Team

| Member | Role | Folder |
| --- | --- | --- |
| Daniel Karumanchi | Model lead (WP3): study planner and recommender | `recommender/` |
| Mamata Thapa | RAG assistant lead (WP4): handbook assistant and its link to the planner | `rag/` |
| Chaitanya Bawane | Data lead (WP2): course data checks against the handbooks | `recommender/curriculum_data.py` |
| Nondumiso Luthuli | Evaluation lead (WP5) | `evaluation/` |
| Atul Garg | Business, ethics and report lead (WP6, WP7) | `report/` |

## Folders

| Folder | Content |
| --- | --- |
| `docs/` | Download links for the source PDFs. The PDFs are not stored in the repo. |
| `recommender/` | The app (`app.py`), the planners and recommenders, and the course data for DSSB and SCM |
| `rag/` | Handbook assistant |
| `data/` | Note on where the course data is |
| `evaluation/` | Test questions, test scripts and results |
| `report/` | Report drafts (in progress) |

## Run the app

1. Download the PDFs listed in `docs/README.md` into `docs/`.
2. Create a file named `.env` in the main folder with this line, and paste your Claude API key directly after the `=`:

```
ANTHROPIC_API_KEY=
```

3. From the main folder:

```
pip install -r recommender/requirements.txt -r rag/requirements.txt
python rag/make_chunks.py
python -m streamlit run recommender/app.py
```

`.env` is listed in `.gitignore`, so it is never uploaded. Never paste the key into code or into this repo.

## Dates

| Date | Milestone |
| --- | --- |
| 11 Nov 2026 | Progress presentation |
| 2 Dec 2026 | Final presentation (15 min) |
| 31 Dec 2026 | Project report and individual reflections |
