import csv
import re
import sys
from rag import retrieve, log_score

def norm(s):
    return re.sub(r"\s+", " ", s).lower()

label = sys.argv[1] if len(sys.argv) > 1 else "run"
active_only = "--active-only" in sys.argv

rows = [
    r for r in csv.DictReader(open("eval/questions.csv", encoding="utf-8"))
    if r["should_refuse"] != "yes" and r["source_snippet"].strip()
]

stats, misses = {}, []
for r in rows:
    docs, metas = retrieve(r["question"], 5, active_only)
    hit = any(
        norm(r["source_snippet"]) in norm(d) and m["file"] == r["source_file"]
        for d, m in zip(docs, metas)
    )
    s = stats.setdefault(r["type"], [0, 0])
    s[0] += hit
    s[1] += 1
    if not hit:
        misses.append(f"{r['id']}: {r['question']}")

total_hit = sum(v[0] for v in stats.values())
total = sum(v[1] for v in stats.values())
for t, (h, n) in stats.items():
    print(f"{t:8} {h}/{n}")
print(f"\n{label}: retrieval hit@5 = {total_hit}/{total}")
print("\nMisses:")
print("\n".join(misses))
log_score(label, "retrieval", total_hit, total)