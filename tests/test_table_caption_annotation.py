"""Annotations of table content outside of table cells (e.g., captions) must be kept."""

from unittest.mock import patch

from inscriptis import get_annotated_text, get_text
from inscriptis.model.config import ParserConfig

RULES = {"b": ["bold"], "i": ["italic"], "caption": ["caption"], "table": ["table"]}


def get_labels(html: str) -> tuple[str, list[tuple[str, str]]]:
    result = get_annotated_text(html, ParserConfig(annotation_rules=RULES))
    text = result["text"]
    return text, [(label, text[start:end]) for start, end, label in result["label"]]


def test_caption_annotations():
    text, labels = get_labels(
        "<p>Report</p><table><caption><b>Sales</b> 2026</caption><tr><td><i>Chur</i></td><td>12</td></tr></table>"
    )
    assert text == "Report\n\nSales 2026\nChur  12\n"
    assert labels == [
        ("bold", "Sales"),
        ("caption", "Sales 2026"),
        ("table", "Chur  12\n"),
        ("italic", "Chur"),
    ]


def test_annotations_in_multiline_caption():
    text, labels = get_labels(
        "<div><table><caption><div>First <b>bold</b></div>\n"
        "<div><i>italic</i> text</div></caption><tr><td>x</td></tr></table></div>"
    )
    assert text.startswith("  First bold italic text\n")
    assert labels[:3] == [("bold", "bold"), ("italic", "italic"), ("caption", "First bold italic text")]


def test_annotations_of_misplaced_table_content():
    text, labels = get_labels("<table><b>Chur</b><tr><td>x</td></tr></table>")
    assert text == "Chur\nx\n"
    assert labels == [("bold", "Chur"), ("table", "x\n")]


def test_caption_annotation_in_pre():
    _, labels = get_labels("<pre>Code <table><caption><b>Chur</b></caption><tr><td>x</td></tr></table></pre>")
    assert labels[0] == ("bold", "Chur")


def test_caption_without_annotations_uses_normal_write():
    html = "<table><caption>Sales</caption><tr><td>x</td></tr></table>"
    with patch("inscriptis.model.tag.table_tag._write_out_of_table_text", side_effect=AssertionError):
        assert get_text(html) == "Sales\nx\n"
        result = get_annotated_text(html, ParserConfig(annotation_rules={"table": ["table"]}))
    assert result == {"text": "Sales\nx\n", "label": [(6, 8, "table")]}
