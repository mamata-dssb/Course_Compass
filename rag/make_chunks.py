import json
import re
from pathlib import Path
from pypdf import PdfReader

DOCS = Path(__file__).parent.parent / "docs"
OUT = Path(__file__).parent / "chunks.json"

CHUNK_WORDS = 200
OVERLAP = 40

SPACED = re.compile(r"(?:(?<=  )|(?<=^)|(?<=\n))\S(?: \S)+(?=  | ?\n| ?$)", re.M)

chunks = []
for pdf in sorted(DOCS.glob("*.pdf")):
    for page_no, page in enumerate(PdfReader(pdf).pages, start=1):
        text = page.extract_text() or ""
        text = SPACED.sub(lambda match: match.group().replace(" ", ""), text)
        words = text.split()
        for start in range(0, len(words), CHUNK_WORDS - OVERLAP):
            piece = words[start:start + CHUNK_WORDS]
            if len(piece) < 20:
                continue
            chunks.append({"id": len(chunks), "source": pdf.name, "page": page_no, "text": " ".join(piece)})

OUT.write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"Saved {len(chunks)} chunks from {len(list(DOCS.glob('*.pdf')))} PDFs to {OUT.name}")
