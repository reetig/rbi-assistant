import csv
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="RBI Rules Assistant", page_icon="📘")


@st.cache_resource(show_spinner="First start: building the search index (1-2 minutes)...")
def ensure_index():
    marker = Path("data/chroma/.built")
    if marker.exists():
        return True
    subprocess.run([sys.executable, "build_db.py"], check=True)
    subprocess.run([sys.executable, "chunk_and_index.py", "800"], check=True)
    marker.write_text("ok")
    return True


ensure_index()

from rag import answer  # must come after the index exists

FEEDBACK_FILE = Path("feedback/feedback.csv")


def save_feedback(question, answer_text, rating):
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    new = not FEEDBACK_FILE.exists()
    with open(FEEDBACK_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "question", "answer", "rating"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), question, answer_text, rating])

st.title("RBI Rules Assistant")
st.info(
    "Ask about RBI rules on **KYC** (commercial banks and NBFCs) and **digital lending** "
    "(commercial banks). Answers come only from these documents. "
    "This is not legal advice, so always check the latest version on rbi.org.in."
)

EXAMPLES = [
    "How often must KYC be updated for a high risk customer at a bank?",
    "For how long must a bank keep transaction records?",
    "Within how many days must an NBFC upload KYC records to CKYCR?",
    "Which documents must an NBFC obtain to open an account for a partnership firm?",
    "How should a bank treat customers onboarded through non-face-to-face channels?",
    "What ownership percentage makes someone a beneficial owner of a company at an NBFC?",
]

st.write("Try an example:")
cols = st.columns(2)
for i, ex in enumerate(EXAMPLES):
    if cols[i % 2].button(ex, key=f"ex{i}"):
        st.session_state["q"] = ex

question = st.text_input("Or type your own question", key="q")

if question:
    # only run the search and model when the question changes
    if st.session_state.get("last_q") != question:
        with st.spinner("Searching the documents..."):
            st.session_state["result"] = answer(question, fix_versions=True)
        st.session_state["last_q"] = question
        st.session_state["rated"] = False

    text, metas, docs = st.session_state["result"]

    if "could not find" in text.lower():
        st.warning("I couldn't find this in the documents I cover.")
        st.write(
            "I can help with RBI rules on KYC (customer identification, "
            "periodic updates, record keeping, beneficial owners, account opening) "
            "and digital lending (lending apps, lending service providers, "
            "disbursement, disclosures, grievance handling). "
            "Try rephrasing, or pick one of the examples above."
        )
    else:
        st.subheader("Answer")
        st.write(text)
        st.subheader("Sources")
        for i, (m, d) in enumerate(zip(metas, docs), 1):
            with st.expander(f"[{i}] {m['title']} ({m['status']})"):
                st.caption(f"{m['reference_no']} | issued {m['issue_date']} | chunk {m['chunk']}")
                st.write(d)

    st.divider()
    if st.session_state.get("rated"):
        st.success("Thanks for the feedback!")
    else:
        st.write("Was this helpful?")
        c1, c2, _ = st.columns([1, 1, 6])
        if c1.button("👍", key="up"):
            save_feedback(question, text, "up")
            st.session_state["rated"] = True
            st.rerun()
        if c2.button("👎", key="down"):
            save_feedback(question, text, "down")
            st.session_state["rated"] = True
            st.rerun()
    st.divider()

with st.expander("About and limits"):
    st.markdown(
        """
**What this is:** a prototype that answers questions about RBI's KYC Directions
(commercial banks and NBFCs) and digital lending rules (commercial banks),
using retrieval over five public RBI documents.

**Limits:**
- It covers only those documents. Many RBI rules are not included.
- It runs a small AI model, so answers can be incomplete or wrong. Check the sources shown.
- Document status (in force or withdrawn) was recorded by hand and may be out of date.
- It is not legal or compliance advice. Always confirm on rbi.org.in.
        """
    )