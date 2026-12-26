# RBI Rules Assistant

A retrieval-based question-answering prototype over five public RBI documents:
KYC Directions (commercial banks and NBFCs) and digital lending rules.
Answers cite the source passage and flag whether a document is still in force.

## Who it is for
Junior compliance and operations staff, and finance students, who need the exact
RBI rule quickly, with its source.

## How it works
1. PDFs are cleaned (watermarks and page numbers removed) and split into ~800-character chunks with overlap.
2. Chunks are embedded and stored in ChromaDB, with metadata (document, date, status).
3. For each question, the top 5 chunks from documents still in force are retrieved.
4. A local language model (Ollama, llama3.2:3b) answers using only those chunks and cites them.

## Evaluation
- 30 questions written and verified by me against the source text (some drafted with an AI tool, every answer and source passage checked by hand): 20 answerable, 5 on withdrawn-document versions, 5 that should be refused.
- Retrieval (hit@5, strict, on the 20 answerable questions): 15/20 at the baseline, 17/20 after tuning chunk size, overlap, title labels and an abbreviation glossary.
  This set was used for tuning, so treat the number as optimistic.
- Answer quality (hand-graded, 30 questions): 17 correct, 7 partial, 5 wrong.

## Known limitations
- Only five documents.
- Three questions still fail retrieval (the right passage ranks 9th to 55th).
- The small local model is weak at multi-part and yes/no questions.
- Document status was entered manually.
- No real-user evaluation yet.

## Run it
pip install -r requirements.txt
python clean_text.py
python build_db.py
python chunk_and_index.py 800
ollama pull llama3.2:3b
streamlit run app.py