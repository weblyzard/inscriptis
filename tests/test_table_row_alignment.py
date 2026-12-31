"""Cells take the alignment of their table row."""

import pytest

from inscriptis import get_annotated_text, get_text
from inscriptis.model.config import ParserConfig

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
