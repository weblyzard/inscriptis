"""Annotations must not cover trailing whitespace that is removed from a line."""

from inscriptis import get_annotated_text
from inscriptis.model.config import ParserConfig

RULES = {"b": ["bold"], "i": ["italic"]}


def get_labels(html: str) -> tuple[str, list[tuple[str, str]]]:
    result = get_annotated_text(html, ParserConfig(annotation_rules=RULES))
    text = result["text"]
    for start, end, _ in result["label"]:
        assert 0 <= start <= end <= len(text)
    return text, [(label, text[start:end]) for start, end, label in result["label"]]


def test_annotation_ending_with_whitespace_at_end_of_text():
    text, labels = get_labels("<b>Chur </b>")
    assert text == "Chur"
    assert labels == [("bold", "Chur")]


def test_annotation_ending_with_whitespace_at_end_of_block():
    text, labels = get_labels("<p>Chur is a <b>City </b></p><p>in Switzerland</p>")
    assert text == "Chur is a City\n\nin Switzerland\n"
    assert labels == [("bold", "City")]


def test_nested_annotations_ending_with_whitespace():
    text, labels = get_labels("<p><i>Chur is a <b>City\n</b> </i></p><p>in Switzerland</p>")
    assert text == "Chur is a City\n\nin Switzerland\n"
    assert labels == [("bold", "City"), ("italic", "Chur is a City")]


def test_whitespace_only_annotation_at_end_of_block():
    text, labels = get_labels("<p>Chur<b> </b></p>")
    assert text == "Chur\n"
    assert labels == []


def test_annotation_followed_by_text_is_unchanged():
    text, labels = get_labels("<b>Chur </b>is a City")
    assert text == "Chur is a City"
    assert labels == [("bold", "Chur ")]


def test_table_cell_annotation_ending_with_whitespace():
    text, labels = get_labels("<table><tr><td><b>Chur </b></td><td>City</td></tr></table>")
    assert text == "Chur  City\n"
    assert labels == [("bold", "Chur")]
