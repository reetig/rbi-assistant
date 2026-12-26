import csv
import sqlite3
from datetime import date
from pathlib import Path

import chromadb
import ollama

col = chromadb.PersistentClient(path="data/chroma").get_collection("rbi")

SYSTEM = (
    "You answer questions about RBI regulations using ONLY the numbered sources provided. "
    "Cite sources like [1] after each claim. If the sources do not contain the answer, "
    "say exactly: 'I could not find this in the documents I have.' "
    "If you rely on a source marked WITHDRAWN, say clearly that it is no longer in force. "
    "If asked whether a document is in force, use the document status register if one is given."
)
GLOSSARY = {
    "default loss guarantee": "DLG",
    "suspicious transaction report": "STR",
    "lending service provider": "LSP",
    "digital lending app": "DLA",
    "key fact statement": "KFS",
}

def expand(q):
    ql = q.lower()
    extra = [abbr for full, abbr in GLOSSARY.items() if full in ql]
    return q + (" " + " ".join(extra) if extra else "")
def guess_entity(q):
    ql = q.lower()
    if "nbfc" in ql:
        return "nbfc"
    if "bank" in ql:
        return "bank"
    return None

def build_where(question, active_only=False, entity=None):
    entity = entity or guess_entity(question)
    conds = []
    if active_only:
        conds.append({"status": "active"})
    if entity == "bank":
        conds.append({"file": {"$ne": "nbfc_kyc_2025.pdf"}})
    elif entity == "nbfc":
        conds.append({"file": "nbfc_kyc_2025.pdf"})
    if not conds:
        return None
    return conds[0] if len(conds) == 1 else {"$and": conds}

def retrieve(question, n=5, active_only=False, entity=None):
    kwargs = {"query_texts": [expand(question)], "n_results": n}
    where = build_where(question, active_only, entity)
    if where:
        kwargs["where"] = where
    res = col.query(**kwargs)
    return res["documents"][0], res["metadatas"][0]

def status_registry():
    conn = sqlite3.connect("data/rbi.db")
    lines = []
    for title, ref, d, status, notes in conn.execute(
        "SELECT title, reference_no, issue_date, status, notes FROM documents"
    ):
        lines.append(f"- {title} ({ref}, {d}): {status}. {notes}")
    return "\n".join(lines)

def answer(question, n=5, fix_versions=False, model="llama3.2:3b"):
    docs, metas = retrieve(question, n, active_only=fix_versions)
    context = ""
    for i, (d, m) in enumerate(zip(docs, metas), 1):
        flag = " [WITHDRAWN - no longer in force]" if m["status"] == "withdrawn" else ""
        context += f"[{i}] {m['title']} ({m['reference_no']}, {m['issue_date']}){flag}\n{d}\n\n"
    system = SYSTEM
    if fix_versions:
        system += "\n\nDocument status register (authoritative):\n" + status_registry()
    resp = ollama.chat(
        model=model,
        options={"temperature": 0},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": f"Sources:\n{context}\nQuestion: {question}"},
        ],
    )
    return resp["message"]["content"], metas, docs

def log_score(label, kind, passed, total):
    path = Path("eval/scores.csv")
    path.parent.mkdir(exist_ok=True)
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["date", "label", "kind", "passed", "total"])
        w.writerow([date.today().isoformat(), label, kind, passed, total])