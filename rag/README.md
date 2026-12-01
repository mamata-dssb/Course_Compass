Handbook assistant (Mamata).

- `make_chunks.py` reads the PDFs in `docs/`, cuts each page into pieces of 200 words that overlap by 40 words, and saves them to `rag/chunks.json`.
- `search.py` finds the 5 pieces that best match a question (BM25 keyword search).
- `answer.py` first asks Claude to rewrite the question into handbook wording for the search, then sends the question, the 5 pieces found and, if given, the student's plan to Claude, and returns the answer with its sources. The last two questions and answers are sent along, so follow-up questions work.
- `rag_tab.py` is tab 4 of the app in `recommender/app.py`: the chat with the handbook and the applicant check (English score, degree background and documents). A degree question from the applicant check is answered from the handbook page on degree requirements (DSSB p.8, SCM p.9), because keyword search does not find that page reliably.

To try the assistant in the terminal, from the main folder:

```
pip install -r rag/requirements.txt
python rag/make_chunks.py
python rag/answer.py
```
