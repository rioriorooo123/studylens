from studylens.core import sentences, extract_passages, glossary_matches, make_quiz, keywords, report

SAMPLE = ("We investigated cytokine signaling in microglia. "
          "Methods included a randomized trial with 48 participants. "
          "We observed increased inflammatory markers. "
          "A small sample limits generalization. ")


def test_quotes_are_verbatim_and_have_real_offsets():
    for passage in extract_passages(SAMPLE):
        assert SAMPLE[passage.start:passage.end] == passage.quote


def test_categorizes_relevant_source_passages():
    categories = {p.category for p in extract_passages(SAMPLE)}
    assert {"methods", "findings", "limitations"}.issubset(categories)


def test_glossary_matches_terms():
    matched = glossary_matches(SAMPLE)
    assert "cytokine" in matched and "microglia" in matched
    assert "preprint" not in matched


def test_no_invented_answers():
    for question in make_quiz(SAMPLE):
        assert question["source_quote"] in SAMPLE
        assert "answer" not in question


def test_empty_input():
    assert sentences("") == []
    assert report("")["passages"] == []
    assert keywords("", count=0) == []


def test_limits_validation():
    import pytest
    with pytest.raises(ValueError):
        extract_passages("test", per_category=0)
    with pytest.raises(ValueError):
        make_quiz("test", count=-1)


def test_multiple_sentence_offsets():
    s = "Alpha test.\n  Beta result!\nGamma limits?"
    for text, start, end in sentences(s):
        assert s[start:end] == text
