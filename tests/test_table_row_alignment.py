"""Cells take the alignment of their table row."""

import pytest

from inscriptis import get_annotated_text, get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.html_properties import HorizontalAlignment, VerticalAlignment
from inscriptis.model.config import ParserConfig
from inscriptis.model.html_element import HtmlElement

ROWS = "<table>{}<tr><td>bbbb</td><td>x</td></tr></table>"


@pytest.mark.parametrize(
    "row, expected",
    [
        ('<tr align="right"><td>a</td><th>c</th></tr>', "   a  c\nbbbb  x\n"),
        ('<tr align="center"><td>ab</td><td>c</td></tr>', " ab   c\nbbbb  x\n"),
        ('<tr align="right"><td align="left">a</td><td>c</td></tr>', "a     c\nbbbb  x\n"),
        ('<tr valign="bottom"><td>a</td><td>c<br>d</td></tr>', "      c\na     d\nbbbb  x\n"),
        ('<tr valign="bottom"><td valign="top">a</td><td>c<br>d</td></tr>', "a     c\n      d\nbbbb  x\n"),
    ],
)
def test_row_alignment(row, expected):
    assert get_text(ROWS.format(row)) == expected


def test_annotation_follows_row_alignment():
    html = ROWS.format('<tr align="right"><td><b>a</b></td><td>c</td></tr>')
    result = get_annotated_text(html, ParserConfig(annotation_rules={"b": ["bold"]}))

    assert [result["text"][start:end] for start, end, _ in result["label"]] == ["a"]


def test_cell_style_overrides_row_with_default_alignment():
    html = '<table><tr valign="bottom"><td style="vertical-align:middle">a</td><td>c<br>d<br>e</td></tr></table>'
    assert get_text(html) == "   c\na  d\n   e\n"


def test_invalid_cell_alignment_keeps_inherited_row_alignment():
    row = '<tr align="right"><td align="invalid">a</td><td>c</td></tr>'
    assert get_text(ROWS.format(row)) == "   a  c\nbbbb  x\n"


@pytest.mark.parametrize("tag", ["td", "th"])
@pytest.mark.parametrize(
    "attrs, expected",
    [
        ("", "a     c\n      d\n      e\nbbbb  x\n"),
        (' align="right" style="vertical-align:bottom"', "      c\n      d\n   a  e\nbbbb  x\n"),
    ],
)
def test_row_alignment_overrides_cell_profile(tag, attrs, expected):
    css = CSS_PROFILES["strict"].copy()
    css[tag] = HtmlElement(align=HorizontalAlignment.right, valign=VerticalAlignment.bottom)
    row = f'<tr align="left" valign="top"><{tag}{attrs}>a</{tag}><td>c<br>d<br>e</td></tr>'
    assert get_text(ROWS.format(row), ParserConfig(css=css)) == expected
