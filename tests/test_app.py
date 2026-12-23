"""Exercise the local Streamlit app without a browser or external services."""
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "studylens" / "app.py"


def test_empty_app():
    app = AppTest.from_file(str(APP)).run()
    assert not app.exception
    assert "StudyLens" in app.title[0].value
    assert any("paste sample text" in item.value for item in app.info)


def test_pasted_scientific_text():
    app = AppTest.from_file(str(APP)).run()
    app.text_area[0].set_value("Microglia and cytokine are involved in inflammation.").run()
    assert not app.exception
    assert not app.error
    assert any(item.label == "microglia" for item in app.expander)
    assert any(item.value == "Recall prompts" for item in app.subheader)
    assert app.get("download_button")


def test_no_glossary_matches():
    app = AppTest.from_file(str(APP)).run()
    app.text_area[0].set_value("A plain sentence.").run()
    assert not app.exception
    assert any("No glossary matches" in item.value for item in app.markdown)


def test_pdf_citations(monkeypatch):
    from io import BytesIO
    import streamlit as st

    pdf = BytesIO((APP.parents[1] / "tests" / "fixtures" / "cards.pdf").read_bytes())
    pdf.name = "cards.pdf"
    monkeypatch.setattr(st, "file_uploader", lambda label, **kw: pdf if label == "Upload a paper" else None)
    app = AppTest.from_file(str(APP)).run()
    assert not app.exception
    assert any("PDF page 3" in item.value for item in app.markdown)
    assert any("Source — PDF page 3" in item.value for item in app.caption)
    assert sum(item.value == "We observed two stars." for item in app.text) == 4
