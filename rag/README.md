Handbook assistant (RAG) code (Mamata).

Run from the main folder:

```
pip install -r rag/requirements.txt
python rag/make_chunks.py
python rag/answer.py
```

`make_chunks.py` reads the PDFs in `docs/` and builds `rag/chunks.json`. `answer.py` asks questions in the terminal. `rag_tab.py` is the Streamlit tab used by `recommender/app.py`.
