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
