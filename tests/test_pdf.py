import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from studylens.cli import main, read_document
from studylens.core import PdfDocument, extract_passages, make_quiz, report

try:
    import fitz
except ImportError:
    fitz = None

PDF = Path(__file__).parent / "fixtures" / "cards.pdf"


class CitationTests(unittest.TestCase):
    @unittest.skipUnless(fitz, "requires the PDF extra")
    def test_physical_pages_and_export(self):
        source = read_document(PDF)
        with fitz.open(PDF) as doc:
            pages = [p.get_text(sort=True) for p in doc]
        self.assertEqual(source.pages, tuple(pages))
        self.assertEqual(pages[1].strip(), "")
        with TemporaryDirectory() as folder:
            output = Path(folder) / "report.json"
            self.assertEqual(main([str(PDF), "--output", str(output)]), 0)
            result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result, report(source))
        passages = result["passages"]
        self.assertEqual([(p["quote"], p["page"]) for p in passages], [
            ("A mock cohort sorted cards.", 1),
            ("We observed two stars.", 1),
            ("We observed two stars.", 3),
            ("Bias remains possible.", 3),
        ])
        for p in passages:
            base = sum(len(t) + 1 for t in pages[:p["page"] - 1])
            start, end = p["start"], p["end"]
            self.assertGreaterEqual(start, base)
            self.assertLessEqual(end, base + len(pages[p["page"] - 1]))
            self.assertEqual("\n".join(pages)[start:end], p["quote"])
        self.assertEqual(result["questions"], make_quiz(source))
        self.assertEqual([(q["source_quote"], q["source_page"]) for q in result["questions"]],
                         [(p["quote"], p["page"]) for p in passages[:3]])

    def test_boundaries_and_document_limit(self):
        source = PdfDocument(("We found", "two cards. We observed three.", "We found four."))
        self.assertEqual([(p.quote, p.page) for p in extract_passages(source, 2)],
                         [("We found", 1), ("We observed three.", 2)])
        self.assertEqual(report(PdfDocument(("", "")))["passages"], [])

    def test_plain_inputs_never_infer_pages(self):
        text = "Page 42\nWe observed stars."
        with TemporaryDirectory() as folder:
            for suffix in (".txt", ".md"):
                path = Path(folder) / ("cards" + suffix)
                path.write_text(text, encoding="utf-8")
                result = report(read_document(path))
                self.assertEqual(result, report(text))
                self.assertEqual(result["passages"], [
                    {"category": "findings", "quote": "We observed stars.", "start": 8, "end": 26}
                ])
                self.assertEqual(set(result["questions"][0]), {"question", "source_quote"})
