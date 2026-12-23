"""Run with Python to recreate the fictional, selectable-text PDF offline."""
from pathlib import Path

import fitz


if __name__ == "__main__":
    with fitz.open() as doc:
        for text in (
            "A mock cohort sorted cards.\nWe observed two stars.",
            "",
            "We observed two stars.\nBias remains possible.",
        ):
            page = doc.new_page()
            if text:
                page.insert_text((72, 72), text)
        doc.save(Path(__file__).with_name("cards.pdf"), deflate=True, no_new_id=True)
