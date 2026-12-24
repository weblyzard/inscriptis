"""Test `white-space: pre-line`, which keeps line breaks but collapses spaces."""

import pytest

from inscriptis import get_annotated_text, get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("a  b\n   c", "a b\nc"),
        ("a \n b", "a\nb"),
        ("a\n\nb", "a\n\nb"),
        ("a\t b", "a b"),
        ("a <b> b</b>\n<i>  c</i>", "a b\nc"),
        ('a\n<span style="white-space: pre">  b</span>', "a\n  b"),
        ('a\n<span style="white-space: normal">b\nc</span>', "a\nb c"),
    ],
)
def test_pre_line(content, expected):
    config = ParserConfig(css=CSS_PROFILES["strict"])

    assert get_text(f'<div style="white-space: pre-line">{content}</div>', config) == expected


def test_pre_line_in_list():
    html = '<ul><li style="white-space: pre-line">a\n    b</li><li>c</li></ul>'

    assert get_text(html, ParserConfig(css=CSS_PROFILES["strict"])) == "  * a\n    b\n  * c"


def test_pre_line_annotation():
    html = '<div style="white-space: pre-line">a  b\n   <b>c  d</b>\n e</div>'
    config = ParserConfig(css=CSS_PROFILES["strict"], annotation_rules={"b": ["bold"]})
    result = get_annotated_text(html, config)

    assert result["text"] == "a b\nc d\ne"
    assert [result["text"][start:end] for start, end, _ in result["label"]] == ["c d"]
