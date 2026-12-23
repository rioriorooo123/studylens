"""Optional local Streamlit interface: python -m streamlit run studylens/app.py."""
from __future__ import annotations
import streamlit as st
from studylens.cli import read_document
from studylens.core import PdfDocument, report
from studylens.glossary import parse_glossary
from pathlib import Path
import tempfile

st.set_page_config(page_title="StudyLens", page_icon="🔬", layout="wide")
st.title("🔬 StudyLens")
st.caption("Read scientific text without losing the evidence trail. Runs locally; no API key required.")
st.warning("Beta: passage highlighting is keyword-based, not an AI literature review. Check every quoted passage in its original context.")
uploaded = st.file_uploader("Upload a paper", type=["txt", "md", "pdf"])
glossary_file = st.file_uploader("Optional local JSON glossary", type=["json"])
custom = None
if glossary_file is not None:
    try:
        custom = parse_glossary(glossary_file.getvalue().decode("utf-8"))
    except ValueError as exc:
        st.error(f"Glossary: {exc}")
        st.stop()
text = st.text_area("Or paste text", height=180)
if uploaded is not None:
    suffix = Path(uploaded.name).suffix.lower()
    with tempfile.TemporaryDirectory() as directory:
        file = Path(directory) / ("uploaded" + suffix)
        file.write_bytes(uploaded.getvalue())
        try:
            text = read_document(file)
        except (OSError, ValueError, RuntimeError) as exc:
            st.error(str(exc))
            st.stop()
if (text.text if isinstance(text, PdfDocument) else text).strip():
    output = report(text, custom)
    if "glossary_warning" in output:
        st.warning(output["glossary_warning"])
    st.subheader("Terms in this document")
    if output["glossary"]:
        for term, meaning in output["glossary"].items():
            with st.expander(term):
                st.text(meaning)
    else:
        st.write("No glossary matches in this sample.")
    st.subheader("Exact passages to examine")
    for p in output["passages"]:
        page = f"PDF page {p['page']} · " if "page" in p else ""
        st.markdown(f"**{p['category'].title()}** — {page}characters {p['start']}–{p['end']}")
        if page:
            st.text(p["quote"])
        else:
            st.info(p["quote"])
    st.subheader("Recall prompts")
    for item in output["questions"]:
        st.write(item["question"])
        if "source_page" in item:
            st.caption(f"Source — PDF page {item['source_page']}")
            st.text(item["source_quote"])
        else:
            st.caption("Source: " + item["source_quote"])
    st.download_button("Download analysis JSON", data=__import__("json").dumps(output, indent=2), file_name="studylens-report.json", mime="application/json")
else:
    st.info("Upload a file or paste sample text to begin.")
