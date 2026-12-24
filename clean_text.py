import pymupdf
from pathlib import Path

raw = Path("data/raw")
out = Path("data/clean")
out.mkdir(parents=True, exist_ok=True)

def clean_page(page):
    h = page.rect.height
    kept = []
    for b in page.get_text("blocks", sort=True):
        x0, y0, x1, y1, txt, _, btype = b[:7]
        if btype != 0:          # skip images
            continue
        t = txt.strip()
        if not t:
            continue
        in_margin = y1 < h * 0.08 or y0 > h * 0.92
        if in_margin and t.isdigit():       # page number
            continue
        if t.lower() == "withdrawn":        # watermark
            continue
        kept.append(t)
    return "\n\n".join(kept)

for pdf in raw.glob("*.pdf"):
    doc = pymupdf.open(pdf)
    pages = [clean_page(p) for p in doc]
    (out / f"{pdf.stem}.txt").write_text("\n\n".join(pages), encoding="utf-8")
    print(pdf.name, "->", len(doc), "pages cleaned")