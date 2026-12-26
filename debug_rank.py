import csv
import re
import sys
from rag import col, expand, build_where, guess_entity

def norm(s):
    return re.sub(r"\s+", " ", s).lower()

qid = sys.argv[1]
r = next(r for r in csv.DictReader(open("eval/questions.csv", encoding="utf-8")) if r["id"] == qid)

kwargs = {"query_texts": [expand(r["question"])], "n_results": 100}
where = build_where(r["question"], True)
if where:
    kwargs["where"] = where
res = col.query(**kwargs)

print("Q:", r["question"])
print("entity guess:", guess_entity(r["question"]))
for rank, (d, m) in enumerate(zip(res["documents"][0], res["metadatas"][0]), 1):
    if norm(r["source_snippet"]) in norm(d) and m["file"] == r["source_file"]:
        print(f"\nCorrect chunk found at rank {rank} ({m['file']}, chunk {m['chunk']})\n")
        print(d)
        break
else:
    print("\nCorrect chunk NOT in the top 100")