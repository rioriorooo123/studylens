# StudyLens 🔬

**A free, local-first, source-grounded reading companion for scientific papers.**

StudyLens is an early-stage open-source project that helps students find terminology, identify passages worth reading closely, and generate recall prompts without pretending that an algorithm has verified a scientific claim.

## What works in v0.1

- Local TXT and Markdown reading (Python standard library)
- Optional local PDF extraction with PyMuPDF
- Optional Streamlit web interface
- Verbatim quotes with source-character offsets for auditability
- Keyword-based highlighting of research questions, methods, findings and limitations
- An editable built-in scientific glossary and source-grounded recall questions
- JSON output, no network requests, no account, no API keys
- Automated tests

**What this version does NOT do:** It does not generate paraphrased explanations, evaluate scientific validity, retrieve citations, synthesize research or provide reliable automated evidence grading. Section labels are best-effort keyword matches and may be wrong. PDF character offsets refer to the extracted text, not PDF coordinates. Scanned/image-only PDFs require OCR, which is not bundled. Check the paper itself before relying on a claim.

## Install

Use Python 3.10+ in a virtual environment:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -e '.[pdf,ui,test]'
```

For text-only CLI usage with no optional dependencies:

```bash
python -m pip install -e .
studylens examples/sample-paper.txt
```

To save JSON:

```bash
studylens examples/sample-paper.txt --output report.json
```

Launch the local interface:

```bash
python -m streamlit run studylens/app.py
```

Run tests:

```bash
python -m pytest
```

## Privacy and limitations

StudyLens processes local files; no upload or outbound API is required by the application. Install dependencies from trusted package sources. Uploaded files in the Streamlit UI are written to a temporary directory for processing and removed after extraction. Avoid putting confidential papers or personal records in public GitHub issues or commits. No real user data, private conversations, personal avatars, or private AI companion configuration is included.

## Roadmap

1. Better PDF text segmentation and page-level citations.
2. User-editable glossary, learning level and accessibility controls.
3. Optional offline LLM explanations with strict citation checks, clearly separated from source quotes.
4. Accessible read-aloud and keyboard-first UI.
5. Import/export of flashcards and local progress.

Contributions focused on accessibility, test cases, scientific precision, and documentation are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
