import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

CHUNKS = Path(__file__).parent / "chunks.json"
TOP_K = 5


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


chunks = json.loads(CHUNKS.read_text(encoding="utf-8")) if CHUNKS.exists() else []
bm25 = BM25Okapi([tokenize(c["text"]) for c in chunks]) if chunks else None


def search(question, k=TOP_K):
    if bm25 is None:
        raise RuntimeError("rag/chunks.json is missing. Download the PDFs into docs/ and run python rag/make_chunks.py.")
    scores = bm25.get_scores(tokenize(question))
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k]
    return [(chunks[i], scores[i]) for i in best]


if __name__ == "__main__":
    while True:
        question = input("\nQuestion (press Enter to stop): ").strip()
        if not question:
            break
        for chunk, score in search(question):
            print(f"\n[score {score:.2f}] {chunk['source']}, page {chunk['page']}")
            print(chunk["text"][:300], "...")
