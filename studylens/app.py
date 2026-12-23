"""Optional local Streamlit interface: python -m streamlit run studylens/app.py."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile

import streamlit as st

from studylens.cli import read_document
from studylens.core import PdfDocument, report
from studylens.glossary import parse_glossary


def announce(message: str) -> None:
    # Only fixed messages and numeric counts belong in this live region.
    st.html(f'<p role="status" aria-live="polite" aria-atomic="true">{message}</p>')


st.set_page_config(page_title="StudyLens", page_icon="🔬", layout="wide")
st.title("StudyLens")
st.caption("Read scientific text locally. No API key required.")
st.warning("Beta warning — Keyword matches can be wrong. Check each quote in its original context.")
st.header("Choose a document")
st.write("Upload a paper or paste text. Remove the uploaded paper to use pasted text.")
uploaded = st.file_uploader("Upload a paper", type=["txt", "md", "pdf"])
glossary_file = st.file_uploader("Optional local JSON glossary", type=["json"])
pasted = st.text_area("Or paste text", height=180)
st.caption("Move out of the text box to apply changes. Results follow under Analysis.")

# Keep every input mounted on errors so readers can correct an upload in place.
st.header("Analysis")
custom = None
if glossary_file is not None:
    try:
        custom = parse_glossary(glossary_file.getvalue().decode("utf-8"))
    except ValueError as exc:
        announce("Glossary error. Remove or replace the JSON glossary to continue.")
        st.error("Invalid glossary file.")
        st.text(str(exc))
        st.stop()

source = pasted
if uploaded is not None:
    suffix = Path(uploaded.name).suffix.lower()
    try:
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / ("uploaded" + suffix)
            file.write_bytes(uploaded.getvalue())
            source = read_document(file)
    except (OSError, ValueError, RuntimeError) as exc:
        announce("Paper error. Remove or replace the uploaded paper to continue.")
        st.error("Could not read the paper.")
        st.text(str(exc))
        st.stop()

if not (source.text if isinstance(source, PdfDocument) else source).strip():
    if uploaded is not None:
        announce("No readable text. Try a file with selectable text or remove it and paste text.")
    else:
        announce("Waiting for input.")
        st.info("Upload a file or paste sample text to begin.")
    st.stop()

output = report(source, custom)
origin = "uploaded paper" if uploaded is not None else "pasted text"
announce(f"Analysis ready for {origin}. Glossary terms: {len(output['glossary'])}. "
         f"Passages: {len(output['passages'])}. Recall prompts: {len(output['questions'])}.")
if "glossary_warning" in output:
    st.warning("Glossary warning — " + output["glossary_warning"])

st.subheader("Terms in this document")
if output["glossary"]:
    for term, meaning in output["glossary"].items():
        with st.expander(term):
            st.text(meaning)
else:
    st.write("No glossary matches in this sample.")

st.subheader("Exact passages to examine")
if not output["passages"]:
    st.write("No passages matched the keyword rules.")
for p in output["passages"]:
    page = f"PDF page {p['page']} · " if "page" in p else ""
    st.markdown(f"**{p['category'].title()}** — {page}characters {p['start']}–{p['end']}")
    st.text(p["quote"])

st.subheader("Recall prompts")
if not output["questions"]:
    st.write("No recall prompts for this text.")
for item in output["questions"]:
    st.write(item["question"])
    st.caption(f"Source — PDF page {item['source_page']}" if "source_page" in item else "Source")
    st.text(item["source_quote"])

st.download_button("Download analysis JSON", data=json.dumps(output, indent=2),
                   file_name="studylens-report.json", mime="application/json")
