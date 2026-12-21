import json
import pytest
from studylens.glossary import parse_glossary, load_glossary
from studylens.core import report, GLOSSARY
from studylens.cli import main


def test_add_override_and_preserve():
    custom = parse_glossary('{" MicroGLIA ": "Custom", "apoptosis": "Cell death"}')
    result = report("Microglia, apoptosis and cytokine.", custom)
    assert result["glossary"] == {
        "microglia": "Custom", "apoptosis": "Cell death",
        "cytokine": GLOSSARY["cytokine"],
    }
    assert report("microglia")["glossary"]["microglia"] != "Custom"
    assert "not scientifically verified" in result["glossary_warning"]


@pytest.mark.parametrize("source", [
    '[]', 'null', '{"x": 1}', '{"x": null}', '{"x": []}',
    '{"x": {"y": "z"}}', '{" ": "value"}', '{"x": " "}',
    '{"x": "one", "x": "two"}', '{" X ": "one", "x": "two"}',
    '{"x":', '{"x": NaN}',
])
def test_invalid(source):
    with pytest.raises(ValueError, match="Invalid glossary"):
        parse_glossary(source)


def test_empty():
    assert parse_glossary("{}") == {}
    assert report("microglia", {}) == report("microglia")


def test_missing_file(tmp_path):
    with pytest.raises(ValueError, match="Glossary"):
        load_glossary(tmp_path / "missing.json")


def test_cli(tmp_path, capsys):
    paper = tmp_path / "paper.txt"
    paper.write_text("Apoptosis and cytokine.", encoding="utf-8")
    glossary = tmp_path / "glossary.json"
    glossary.write_text('{"apoptosis": "Cell death"}', encoding="utf-8")
    assert main([str(paper), "--glossary", str(glossary)]) == 0
    assert json.loads(capsys.readouterr().out)["glossary"]["apoptosis"] == "Cell death"
    glossary.write_text("broken", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        main([str(paper), "--glossary", str(glossary)])
    assert exc.value.code == 2
    assert "Invalid glossary" in capsys.readouterr().err
