"""Transparent, deterministic research-reading utilities.

This module intentionally does not claim to synthesize scientific evidence. It
extracts quoted sentences using simple keyword rules and returns their location.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import re
from collections import Counter

WORD_RE = re.compile(r"\b[a-zA-Z][a-zA-Z-]{2,}\b")
SENTENCE_RE = re.compile(r"[^.!?\n]+(?:[.!?]+|(?=\n|$))", re.MULTILINE)
STOPWORDS = frozenset("the and for with from this that were was are have has had into their they them than then over under these those our its can may not but also between using used which while such through about among because results study studies paper research analysis data model models methods method introduction conclusion discussion author authors we you your they here there".split())
SIGNAL_TERMS = {
    "research question": ("aim", "objective", "investigate", "hypothesis", "research question"),
    "methods": ("method", "randomized", "trial", "sample", "participants", "survey", "experiment", "cohort", "assay"),
    "findings": ("found", "observed", "result", "associated", "increased", "decreased", "significant", "suggest"),
    "limitations": ("limitation", "limited", "bias", "caution", "cannot", "uncertain", "small sample", "confounding"),
}
GLOSSARY = {
    "cytokine": "A signaling protein used by cells, including immune cells, to communicate.",
    "microglia": "Immune-related cells in the brain and spinal cord that respond to injury and help maintain tissue.",
    "neuroinflammation": "Inflammatory processes involving immune signaling in nervous system tissue.",
    "cohort": "A group of participants followed or studied together.",
    "randomized": "Assigned to groups by chance to reduce systematic differences between groups.",
    "placebo": "An inactive or comparison intervention used in some studies.",
    "confidence interval": "A range estimated from data using a specified statistical procedure; it reflects uncertainty under that procedure's assumptions.",
    "correlation": "A statistical relationship between variables; it does not by itself prove causation.",
    "preprint": "A research manuscript shared before formal peer review; its findings may change.",
    "p value": "A probability, under a specified statistical null model, of results at least as extreme as those observed.",
}


@dataclass(frozen=True)
class PdfDocument:
    """One extracted string per physical page, including blank pages."""
    pages: tuple[str, ...]

    @property
    def text(self) -> str:
        return "\n".join(self.pages)


@dataclass(frozen=True)
class Passage:
    category: str
    quote: str
    start: int
    end: int
    page: int | None = None

    def as_dict(self) -> dict:
        data = asdict(self)
        if self.page is None:
            del data["page"]
        return data


def sentences(text: str) -> list[tuple[str, int, int]]:
    if not text or not text.strip():
        return []
    extracted = []
    for match in SENTENCE_RE.finditer(text):
        raw = match.group()
        trimmed = raw.strip()
        if trimmed:
            offset = raw.find(trimmed)
            start = match.start() + offset
            extracted.append((trimmed, start, start + len(trimmed)))
    return extracted


def _located_sentences(source: str | PdfDocument):
    if isinstance(source, str):
        for quote, start, end in sentences(source):
            yield quote, start, end, None
        return

    offset = 0
    for number, page_text in enumerate(source.pages, start=1):
        for quote, start, end in sentences(page_text):
            yield quote, offset + start, offset + end, number
        offset += len(page_text) + 1  # newline between pages in PdfDocument.text


def extract_passages(text: str | PdfDocument, per_category: int = 3) -> list[Passage]:
    if per_category < 1:
        raise ValueError("per_category must be positive")
    candidates = list(_located_sentences(text))
    found = []
    for category, cues in SIGNAL_TERMS.items():
        count = 0
        for sentence, start, end, page in candidates:
            lower = sentence.casefold()
            if any(re.search(r"\b" + re.escape(cue) + r"\b", lower) for cue in cues):
                found.append(Passage(category, sentence, start, end, page))
                count += 1
                if count >= per_category:
                    break
    return found


def glossary_matches(text: str, custom_glossary: dict[str, str] | None = None) -> dict[str, str]:
    lower = text.casefold()
    return {term: meaning for term, meaning in {**GLOSSARY, **(custom_glossary or {})}.items()
            if re.search(r"\b" + re.escape(term) + r"s?\b", lower)}


def keywords(text: str, count: int = 10) -> list[tuple[str, int]]:
    if count < 0:
        raise ValueError("count cannot be negative")
    tokens = (word.lower() for word in WORD_RE.findall(text))
    return Counter(word for word in tokens if word not in STOPWORDS).most_common(count)


def make_quiz(text: str | PdfDocument, count: int = 3) -> list[dict[str, str | int]]:
    """Create open-ended recall prompts, never invent an answer key."""
    if count < 0:
        raise ValueError("count cannot be negative")
    return _quiz_from_passages(extract_passages(text), count)


def _quiz_from_passages(passages: list[Passage], count: int = 3) -> list[dict[str, str | int]]:
    prompts = []
    for passage in passages:
        if passage.category in ("methods", "findings", "limitations"):
            prompt: dict[str, str | int] = {
                "question": f"In your own words, what does this {passage.category} passage say?",
                "source_quote": passage.quote,
            }
            if passage.page is not None:
                prompt["source_page"] = passage.page
            prompts.append(prompt)
        if len(prompts) >= count:
            break
    return prompts


def report(text: str | PdfDocument, custom_glossary: dict[str, str] | None = None) -> dict:
    passages = extract_passages(text)
    if isinstance(text, PdfDocument):
        text = text.text
    return {
        "warning": "StudyLens selects exact source passages with keyword rules. It does not verify claims, infer causality, or produce AI-generated summaries.",
        "characters": len(text),
        "keywords": [{"term": term, "count": n} for term, n in keywords(text)],
        "glossary": glossary_matches(text, custom_glossary),
        **({"glossary_warning": "Custom definitions are user-generated and not scientifically verified."} if custom_glossary else {}),
        "passages": [p.as_dict() for p in passages],
        "questions": _quiz_from_passages(passages),
    }
