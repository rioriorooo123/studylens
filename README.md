# StudyLens 🔬

**Understand the paper. Keep the evidence.**

StudyLens is an early-stage, free, open-source, local-first research-reading companion. It helps students navigate dense scientific writing with exact source passages, a terminology glossary, and recall questions—without pretending a keyword detector can validate research.

[![Tests](https://github.com/rioriorooo123/studylens/actions/workflows/tests.yml/badge.svg)](https://github.com/rioriorooo123/studylens/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Local-first](https://img.shields.io/badge/Processing-local--first-purple)

> **Status: v0.1 prototype.** The current release uses transparent keyword rules, **not** a language model. It does **not** write intelligent paper summaries, evaluate study quality, validate citations, or check scientific claims. Our [roadmap](#roadmap) describes future directions, not shipped features.

## Why StudyLens?

Scientific articles often bury the meaning under unfamiliar terminology and dense methods sections. StudyLens aims to make the reading process manageable for students—including learners who benefit from chunked text, explicit terminology, and self-testing—while keeping original passages visible so the student can judge them for themselves.

## What it does today

- **Local text input:** TXT or Markdown, plus optional PDF extraction via PyMuPDF.
- **Passage finder:** groups verbatim excerpts under research question, methods, findings, and limitations using **simple keyword matching**.
- **Glossary lookup:** explains scientific terms from an extensible built-in glossary.
- **Recall prompts:** generates source-linked open-ended questions without inventing answers.
- **Transparent export:** outputs a JSON report with exact character offsets for text passages.
- **Optional web UI:** run an accessible starting-point interface with Streamlit.
- **No mandatory AI subscription or API key.**

## Quick demo

The sample is **fictional educational text, not a real study**.

**Source passage:**
> Methods: The classroom experiment used a mock cohort of 48 participants. No human participants were actually recruited.

StudyLens can flag that quote under **Methods**, explain **cohort** as “a group of participants followed or studied together,” and generate a question such as *“In your own words, what does this methods passage say?”* It does **not** infer that the example is scientifically valid.

[See the sample text](examples/sample-paper.txt) · [View the CLI](studylens/cli.py) · [Explore the current UI](studylens/app.py)

## Install and run

Requires **Python 3.10+**. Run these commands from the repository folder.

```bash
git clone https://github.com/rioriorooo123/studylens.git
cd studylens
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[pdf,ui,test]"
```

Analyze the example:

```bash
studylens examples/sample-paper.txt
studylens examples/sample-paper.txt --output report.json
```

Launch the optional local interface:

```bash
python -m streamlit run studylens/app.py
```

Run tests:

```bash
python -m pytest
```

If you only need TXT/Markdown command-line analysis, `pip install -e .` works without the optional packages.

## What the results mean

| Feature | How it works | Important caveat |
| --- | --- | --- |
| Passage finder | Matches keywords in extracted text | A match **is not** evidence of correct scientific interpretation |
| Glossary | Looks up a small built-in dictionary | Unknown terms won't be explained |
| Recall prompts | Quotes a matching passage and asks for a paraphrase | Does not grade or validate answers |
| PDF import | Extracts selectable text with PyMuPDF | Scanned PDFs need OCR, which isn't included |
| Character offsets | Locates quotes within extracted source text | These are **not** PDF page coordinates |

## PDF citations

PDF passages include `page` and recall prompts include `source_page`. Both count physical pages from 1, including blank pages. Printed labels can differ. Open that page in the original file to check the quote. StudyLens keeps each excerpt on one page and skips pages without selectable text.

Offsets still refer to the full extracted text, with one newline between pages and an exclusive end index. TXT, Markdown and pasted text keep their original JSON fields. Python callers of `read_document` receive a `PdfDocument` for PDFs. Pass it directly to `report` to retain citations. Its `.text` property gives the combined string without provenance.

Regenerate the fictional test PDF offline with `python tests/fixtures/generate.py` using the PDF extra.

## Accessibility

See the [offline keyboard and screen-reader checklist](docs/ACCESSIBILITY.md) for tested interactions, limitations and steps to repeat the audit.

## Privacy

The application is designed to process documents locally without sending them to a hosted AI model. The optional dependencies may still need to be installed from package indexes. Uploads in the Streamlit interface are temporarily written for extraction and then removed. Do **not** upload personal, confidential, or copyrighted full papers to public GitHub issues.

No private conversations, personal AI assistant configuration, medical records, or user-specific data are included in this repository.

## Roadmap

- [x] Page-level references for selectable PDF text.
- [ ] User-editable glossaries and adjustable reading difficulty.
- [ ] Optional **offline** explanations with explicit quotations and citation checks.
- [ ] Keyboard-first navigation, accessibility improvements and optional read-aloud.
- [ ] Flashcard export and local study progress.

Want to help? See the [contribution guide](CONTRIBUTING.md) and [proposed beginner-friendly tasks](https://github.com/rioriorooo123/studylens/issues).

## Contributing

Bug reports, accessible-design feedback, tests for messy scientific prose, and clearer documentation are welcome. Contributions should keep source claims distinct from generated or heuristic output. The example data must remain fictional or openly licensed.

## License

MIT — see [LICENSE](LICENSE).

## Custom scientific glossary

Supply an optional local JSON glossary with `--glossary examples/glossary.json`, or use the glossary uploader in the local UI. See [custom glossary instructions](docs/GLOSSARY.md). User definitions are not scientifically verified.
