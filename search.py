import sys
import chromadb

col = chromadb.PersistentClient(path="data/chroma").get_collection("rbi")
q = " ".join(sys.argv[1:])
res = col.query(query_texts=[q], n_results=5)

for doc, meta in zip(res["documents"][0], res["metadatas"][0]):
    print("---", meta["title"], "|", meta["status"], "| chunk", meta["chunk"])
    print(doc[:400], "\n")