import csv
import re
import sys
from pathlib import Path

def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()

path = sys.argv[1] if len(sys.argv) > 1 else "eval/questions.csv"
ok = bad = 0
for r in csv.DictReader(open(path, encoding="utf-8")):
    if not r["source_snippet"].strip():
        continue
    txt_file = Path("data/clean") / (Path(r["source_file"]).stem + ".txt")
    if not txt_file.exists():
        print(f"Q{r['id']}: file not found -> {txt_file}")
        bad += 1
        continue
    found = norm(r["source_snippet"]) in norm(txt_file.read_text(encoding="utf-8"))
    print(f"Q{r['id']}: {'OK' if found else 'SNIPPET NOT FOUND'}")
    ok += found
    bad += not found
print(f"\n{ok} ok, {bad} to fix")