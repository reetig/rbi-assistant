import pymupdf
from pathlib import Path

raw = Path("data/raw")
out = Path("data/text")
out.mkdir(parents=True, exist_ok=True)  # creates data/text if missing

for pdf in raw.glob("*.pdf"):
    doc = pymupdf.open(pdf)
    text = "\n".join(page.get_text() for page in doc)
    (out / f"{pdf.stem}.txt").write_text(text, encoding="utf-8")
    print(pdf.name, "->", len(doc), "pages,", len(text), "characters")