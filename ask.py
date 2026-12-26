import sys
from rag import answer

question = " ".join(sys.argv[1:]) or input("Question: ")
text, metas, docs = answer(question, fix_versions="--fix-versions" in sys.argv)

print(text)
print("\nSources:")
for i, (m, d) in enumerate(zip(metas, docs), 1):
    print(f"[{i}] {m['title']} - {m['reference_no']} ({m['status']}), chunk {m['chunk']}")
    print("    " + d[:300].replace("\n", " ") + "...\n")