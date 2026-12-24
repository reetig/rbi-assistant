import csv, sqlite3
from pathlib import Path

conn = sqlite3.connect("data/rbi.db")
conn.execute("""
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY,
    file TEXT, title TEXT, reference_no TEXT,
    issue_date TEXT, status TEXT, notes TEXT, full_text TEXT
)""")
conn.execute("DELETE FROM documents")  # lets you re-run safely

with open("data/metadata.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        text_file = Path("data/text") / (Path(row["file"]).stem + ".txt")
        text = text_file.read_text(encoding="utf-8")
        conn.execute(
            "INSERT INTO documents (file,title,reference_no,issue_date,status,notes,full_text) VALUES (?,?,?,?,?,?,?)",
            (row["file"], row["title"], row["reference_no"],
             row["issue_date"], row["status"], row["notes"], text),
        )
conn.commit()

for r in conn.execute("SELECT title, status, length(full_text) FROM documents"):
    print(r)
    