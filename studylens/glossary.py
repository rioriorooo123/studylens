"""Load user-defined glossary entries without network access."""
import json
from pathlib import Path


def _validate_pairs(pairs):
    entries = {}
    for term, definition in pairs:
        key = term.strip().casefold()
        if not key:
            raise ValueError("Glossary terms must not be blank")
        if key in entries:
            raise ValueError(f"Duplicate glossary term: {term!r}")
        if not isinstance(definition, str) or not definition.strip():
            raise ValueError(f"Definition for {term!r} must be a non-empty string")
        entries[key] = definition.strip()
    return entries


def parse_glossary(source: str) -> dict[str, str]:
    """Parse a JSON object, rejecting duplicate normalized keys."""
    try:
        entries = json.loads(source, object_pairs_hook=_validate_pairs)
    except ValueError as exc:
        raise ValueError(f"Invalid glossary: {exc}") from exc
    if not isinstance(entries, dict):
        raise ValueError("Invalid glossary: expected a JSON object of term-definition pairs")
    return entries


def load_glossary(path: Path) -> dict[str, str]:
    """Read a UTF-8 local file; never fetch URLs."""
    try:
        return parse_glossary(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"Glossary {path}: {exc}") from exc
