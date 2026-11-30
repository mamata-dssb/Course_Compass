Handbook assistant (Mamata).

- `make_chunks.py` reads the PDFs in `docs/`, cuts each page into pieces of 200 words that overlap by 40 words, and saves them to `rag/chunks.json`.
- `search.py` finds the 5 pieces that best match a question (BM25 keyword search).
- `answer.py` sends the question, those 5 pieces and, if given, the student's plan to Claude, and returns the answer with its sources.
- `rag_tab.py` is tab 4 of the app in `recommender/app.py`.

To try the assistant in the terminal, from the main folder:

```
pip install -r rag/requirements.txt
python rag/make_chunks.py
python rag/answer.py
```
