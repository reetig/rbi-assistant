import sys
import chromadb
import ollama

col = chromadb.PersistentClient(path="data/chroma").get_collection("rbi")

question = " ".join(sys.argv[1:]) or input("Question: ")
res = col.query(query_texts=[question], n_results=5)
docs, metas = res["documents"][0], res["metadatas"][0]

context = ""
for i, (d, m) in enumerate(zip(docs, metas), 1):
    flag = " [WITHDRAWN - no longer in force]" if m["status"] == "withdrawn" else ""
    context += f"[{i}] {m['title']} ({m['reference_no']}, {m['issue_date']}){flag}\n{d}\n\n"

system = (
    "You answer questions about RBI regulations using ONLY the numbered sources provided. "
    "Cite sources like [1] after each claim. If the sources do not contain the answer, "
    "say exactly: 'I could not find this in the documents I have.' "
    "If you rely on a source marked WITHDRAWN, say clearly that it is no longer in force."
)

resp = ollama.chat(
    model="llama3.2:3b",
    messages=[
        {"role": "system", "content": system},
        {"role": "user", "content": f"Sources:\n{context}\nQuestion: {question}"},
    ],
)

print(resp["message"]["content"])
print("\nSources:")
for i, m in enumerate(metas, 1):
    print(f"[{i}] {m['title']} - {m['reference_no']} ({m['status']})")