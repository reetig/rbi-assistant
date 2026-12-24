import sqlite3
import chromadb

conn = sqlite3.connect("data/rbi.db")
rows = conn.execute(
    "SELECT file, title, reference_no, issue_date, status, full_text FROM documents"
).fetchall()

def make_chunks(text, max_chars=1200):
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current = [], ""
    for p in paras:
        if current and len(current) + len(p) > max_chars:
            chunks.append(current)
            current = p
        else:
            current = (current + "\n\n" + p).strip()
    if current:
        chunks.append(current)
    return chunks

client = chromadb.PersistentClient(path="data/chroma")
try:
    client.delete_collection("rbi")      # lets you re-run safely
except Exception:
    pass
col = client.create_collection("rbi")

for file, title, ref, date, status, text in rows:
    chunks = make_chunks(text)
    col.add(
        ids=[f"{file}-{i}" for i in range(len(chunks))],
        documents=chunks,
        metadatas=[{"file": file, "title": title, "reference_no": ref,
                    "issue_date": date, "status": status, "chunk": i}
                   for i in range(len(chunks))],
    )
    print(title, "->", len(chunks), "chunks")