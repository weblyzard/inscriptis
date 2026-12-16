#!/usr/bin/env python

"""Annotations of multi-line table cells must start and end on their own line.

An enclosing element's annotation is recorded after the annotations of the
elements it contains, so a cell's annotations are not ordered by their start
position. Annotations that start on the first line of a cell must not be moved
to a later line just because a nested annotation on that later line came
first, and annotations spanning several lines must end on their last line.
"""

from inscriptis import get_annotated_text
from inscriptis.model.config import ParserConfig

RULES = {"td": ["cell"], "b": ["bold"], "a": ["link"]}


def get_labels(html: str) -> tuple[str, list[tuple[str, str]]]:
    result = get_annotated_text(html, ParserConfig(annotation_rules=RULES))
    text = result["text"]
    return text, [(label, text[start:end]) for start, end, label in result["label"]]


def test_cell_annotation_starts_on_first_line():
    text, labels = get_labels("<table><tr><td>Ali<br><b>Najaf</b></td><td>x</td></tr></table>")
    assert text == "Ali    x\nNajaf   \n"
    assert labels == [
        ("bold", "Najaf"),
        ("cell", "Ali    x\nNajaf"),
        ("cell", "x"),
    ]


def test_nested_annotations_spanning_cell_lines():
    text, labels = get_labels('<table><tr><td><a href="#">Name<br><b>Role</b></a></td><td>qq</td></tr></table>')
    assert text == "Name  qq\nRole    \n"
    assert labels == [
        ("bold", "Role"),
        ("link", "Name  qq\nRole"),
        ("cell", "Name  qq\nRole"),
        ("cell", "qq"),
    ]


def test_multiline_annotation_in_second_column():
    text, labels = get_labels("<table><tr><td>a</td><td>first<br><b>2nd</b></td></tr></table>")
    assert text == "a  first\n   2nd  \n"
    assert labels == [("cell", "a"), ("bold", "2nd"), ("cell", "first\n   2nd")]


def test_right_aligned_multiline_cell():
    text, labels = get_labels('<table><tr><td align="right">Ali<br><b>Najaf</b></td><td>x</td></tr></table>')
    assert text == "  Ali  x\nNajaf   \n"
    assert labels == [("bold", "Najaf"), ("cell", "Ali  x\nNajaf"), ("cell", "x")]


def test_lists_in_neighbouring_cells():
    """Each list's annotation must start at its first and end at its last item (see #92)."""
    html = (
        "<table><tr><td><ul><li>item1</li><li>item2</li></ul></td>"
        "<td><ul><li>item3</li><li>item4</li></ul></td></tr></table>"
    )
    result = get_annotated_text(html, ParserConfig(annotation_rules={"ul": ["ul"]}))
    text = result["text"]
    assert text == "  * item1    * item3\n  * item2    * item4\n"
    assert [text[start:end] for start, end, _ in result["label"]] == [
        "  * item1    * item3\n  * item2 ",
        "  * item3\n  * item2    * item4\n",
    ]
