"""Command-line interface for StudyLens."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from .core import PdfDocument, report
from .glossary import load_glossary


def read_document(path: Path) -> str | PdfDocument:
    if path.suffix.lower() in {".txt", ".md"}:
        return path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".pdf":
        try:
            import fitz
        except ImportError as exc:
            raise RuntimeError('PDF support is optional: install with pip install "studylens-reader[pdf]"') from exc
        with fitz.open(path) as doc:
            if not doc.is_pdf:
                raise ValueError("Expected a PDF document")
            return PdfDocument(tuple(page.get_text(sort=True) for page in doc))
    raise ValueError("Supported file types: .txt, .md, .pdf")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline, source-grounded reading assistant")
    parser.add_argument("file", type=Path, help="A local TXT, Markdown or PDF document")
    parser.add_argument("--output", type=Path, help="Optional JSON output path")
    parser.add_argument("--glossary", type=Path, help="Optional local JSON glossary")
    args = parser.parse_args(argv)
    try:
        custom = load_glossary(args.glossary) if args.glossary is not None else None
        result = report(read_document(args.file), custom)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(2, f"studylens: {exc}\n")
    output = json.dumps(result, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
