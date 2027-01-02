"""Test the MarkdownExtractor annotation postprocessor."""

import pytest

from inscriptis import get_annotated_text
from inscriptis.annotation.output.markdown import MarkdownExtractor
from inscriptis.cli.inscript import get_postprocessor
from inscriptis.model.config import ParserConfig

STRONG_RULES = {"strong": ["strong"]}


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ("<strong>bold</strong>", "*bold*"),
        ("<p>This is <strong>bold</strong> text.</p>", "This is *bold* text.\n"),
        ("<p><strong>First</strong> and <strong>second</strong>.</p>", "*First* and *second*.\n"),
        ("<p><strong></strong>text</p>", "text\n"),
        ("<p><strong>   </strong>text</p>", "text\n"),
        ("<strong>Chur </strong>is a City", "*Chur* is a City"),
        ("City <strong> Chur</strong>", "City *Chur*\n"),
        ("<strong>outer <strong>inner</strong> end</strong>", "*outer inner end*"),
        ("<strong>line1<br>line2</strong>", "*line1\nline2*"),
        ("<em>italic</em> and <span>plain</span>", "italic and plain"),
    ],
)
def test_markdown_extractor_strong(html: str, expected: str):
    assert MarkdownExtractor()(get_annotated_text(html, ParserConfig(annotation_rules=STRONG_RULES))) == expected


def test_markdown_extractor_whitespace_and_nested_spans():
    assert MarkdownExtractor()({"text": "a  b  c", "label": [(2, 5, "strong")]}) == "a  *b*  c"
    assert MarkdownExtractor()({"text": "   ", "label": [(0, 3, "strong")]}) == "   "
    assert MarkdownExtractor()({"text": "outer inner", "label": [(0, 11, "strong"), (6, 11, "strong")]}) == (
        "*outer inner*"
    )
    cfg = ParserConfig(annotation_rules={"strong": ["strong"], "b": ["b"]})
    assert MarkdownExtractor()(get_annotated_text("<b><strong>both</strong></b>", cfg)) == "*both*"


def test_markdown_extractor_aliases_and_custom_mapping():
    cfg = ParserConfig(annotation_rules={"strong": ["bold"], "b": ["b"]})
    assert (
        MarkdownExtractor()(get_annotated_text("<p><strong>one</strong> and <b>two</b></p>", cfg))
        == "*one* and *two*\n"
    )
    cfg_em = ParserConfig(annotation_rules={"strong": ["strong"], "em": ["em"], "i": ["italic"]})
    extractor = MarkdownExtractor(mapping={"strong": ("*", "*"), "em": ("_", "_")})
    assert extractor(get_annotated_text("<strong><em>bold italic</em></strong> and <i>plain</i>", cfg_em)) == (
        "*_bold italic_* and plain"
    )


def test_markdown_extractor_empty_immutability_and_cli_discovery():
    extractor = get_postprocessor("markdown")
    assert isinstance(extractor, MarkdownExtractor)
    assert extractor.verbatim is True
    assert extractor(get_annotated_text("", ParserConfig(annotation_rules=STRONG_RULES))) == ""
    annotated = {"text": "bold", "label": [(0, 4, "strong")]}
    assert extractor(annotated) == "*bold*"
    assert annotated == {"text": "bold", "label": [(0, 4, "strong")]}
