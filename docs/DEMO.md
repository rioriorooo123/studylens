# StudyLens walkthrough (v0.1)

This demonstration is built from a **fictional educational passage**, not published research. It shows what the current rule-based prototype does rather than advertising features that do not exist.

## 1. Run it locally

Install with `python -m pip install -e .`, then from the repository root:

```bash
studylens examples/sample-paper.txt
```

The command prints a JSON object with a disclaimer, character count, frequent terms, glossary entries, highlighted source passages, and recall prompts. Add `--output report.json` to write the report.

## 2. What comes out

**Input sentence** (from `examples/sample-paper.txt`):

> Results: In the simulated data, we observed increased cytokine expression in the example condition.

A sample result contains a finding entry with the **exact original sentence**, plus character offsets that map back to the extracted text:

```json
{
  "category": "findings",
  "quote": "Results: In the simulated data, we observed increased cytokine expression in the example condition.",
  "start": 252,
  "end": 356
}
```

The offsets above are **illustrative**; use the command output for actual offsets, which depend on the exact input bytes and extraction.

Terms present in the source can also trigger short glossary definitions; for example:

- `cytokine`: A signaling protein used by cells, including immune cells, to communicate.
- `cohort`: A group of participants followed or studied together.

Source-grounded recall question example:

> In your own words, what does this findings passage say?

The prototype never invents an answer key.

## 3. Optional local interface

With `pip install -e ".[pdf,ui]"`:

```bash
python -m streamlit run studylens/app.py
```

Choose a TXT, Markdown or text-based PDF file, or paste a paragraph, then inspect the glossary, quoted excerpts, and recall prompts. The interface can download a JSON analysis.

## What this demo does **not** prove

Keyword labels may be wrong. The program cannot assess study design, verify scientific claims, distinguish an observational result from causation, or synthesize papers. PDF references count physical pages from 1 and may differ from printed labels. The prototype does not yet generate new explanations or audio. Those belong on the roadmap.

If you want to help improve it, see [Contributing](../CONTRIBUTING.md) and the [open issues](https://github.com/rioriorooo123/studylens/issues).
