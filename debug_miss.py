import csv
import re
import sys
from rag import retrieve, col

def norm(s):
    return re.sub(r"\s+", " ", s).lower()

qid = sys.argv[1]
r = next(r for r in csv.DictReader(open("eval/questions.csv", encoding="utf-8")) if r["id"] == qid)
docs, metas = retrieve(r["question"], 5, True)

print("Q:", r["question"])
print("expected file:", r["source_file"])
got = col.get(where={"file": r["source_file"]})
print("snippet exists in a chunk of the expected file:",
      any(norm(r["source_snippet"]) in norm(d) for d in got["documents"]))
print()
for i, (d, m) in enumerate(zip(docs, metas), 1):
    print(f"[{i}] {m['file']} | {m['status']} | chunk {m['chunk']} | has snippet: {norm(r['source_snippet']) in norm(d)}")