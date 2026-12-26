import csv
import sys
from pathlib import Path
from rag import answer, log_score

label = sys.argv[1] if len(sys.argv) > 1 else "run"
fix = "--fix-versions" in sys.argv
model = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--model=")), "llama3.2:3b")
Path("eval/results").mkdir(parents=True, exist_ok=True)

rows = list(csv.DictReader(open("eval/questions.csv", encoding="utf-8")))
out, passed = [], 0
for r in rows:
    text, _, _ = answer(r["question"], fix_versions=fix, model=model)
    low = text.lower()
    if r["should_refuse"] == "yes":
        ok = "could not find" in low
    else:
        terms = [t.strip().lower() for t in r["must_include"].split(";") if t.strip()]
        ok =all(any(a.strip() in low for a in t.split("|")) for t in terms)
    passed += ok
    out.append({"id": r["id"], "type": r["type"], "question": r["question"],
                "answer": text, "auto_pass": ok})
    print(r["id"], "PASS" if ok else "FAIL")

with open(f"eval/results/answers_{label}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=out[0].keys())
    w.writeheader()
    w.writerows(out)

print(f"\n{label}: {passed}/{len(rows)} passed (keyword check)")
log_score(label, "answers", passed, len(rows))