"""Regression tests for output amplification from untrusted HTML.
https://github.com/weblyzard/inscriptis/security/advisories/GHSA-m6p9-2jq4-55qw

Table output is bounded by the configured maximum; indentation is capped to
avoid repeated large prefixes on each rendered line, and cumulative block
margins are bounded.
"""

import pytest

from inscriptis import get_text
from inscriptis.model.canvas import MAX_RENDERED_MARGIN, MarginOutputLimitError
from inscriptis.model.canvas.prefix import MAX_RENDERED_PADDING
from inscriptis.model.config import ParserConfig
from inscriptis.model.table import TableOutputLimitError


def test_cumulative_block_margins_obey_output_limit():
    block = '<p style="margin-top:100000em;margin-bottom:100000em">x</p>'

    with pytest.raises(MarginOutputLimitError, match=str(MAX_RENDERED_MARGIN)):
        get_text("<html><body>" + block * 20 + "</body></html>")


@pytest.mark.parametrize("preformatted", [False, True], ids=["paragraphs", "pre"])
def test_nested_padding_output_is_bounded(preformatted):
    line_count = 8
    content = "<pre>" + "\n".join(["x"] * line_count) + "</pre>" if preformatted else "<p>x</p>" * line_count
    html = '<div style="padding-left:100000em">' * 8 + content + "</div>" * 8

    text = get_text(html)

    assert text.count("x") == line_count
    assert max(len(line) - len(line.lstrip()) for line in text.splitlines() if line.strip()) == MAX_RENDERED_PADDING
    assert len(text) <= 1_000_000


def test_table_output_within_limit_preserves_column_alignment():
    width = 1100
    html = "<table><tr><td>" + "a" * width + "</td><td>1</td></tr><tr><td>x</td><td>2</td></tr></table>"

    text = get_text(html)
    lines = text.splitlines()

    assert lines[0].index("1") == lines[1].index("2")


def test_table_column_padding_obeys_output_limit():
    width = 1000
    row_count = 1000
    html = "<table><tr><td>" + "a" * width + "</td></tr>" + "<tr><td>b</td></tr>" * row_count + "</table>"

    with pytest.raises(TableOutputLimitError, match="max_table_output_size"):
        get_text(html)


def test_table_vertical_padding_obeys_output_limit():
    width = 20_000
    height = 600
    tall_cell = "<br>".join(["x"] * height)
    html = f"<table><tr><td>{'a' * width}</td><td>{tall_cell}</td></tr></table>"

    with pytest.raises(TableOutputLimitError, match="max_table_output_size"):
        get_text(html)


def test_table_output_limit_is_configurable():
    html = "<table><tr><td>content</td></tr></table>"

    assert get_text(html, ParserConfig(max_table_output_size=8)) == "content\n"
    with pytest.raises(TableOutputLimitError):
        get_text(html, ParserConfig(max_table_output_size=7))


@pytest.mark.parametrize("limit", [0, -1])
def test_table_output_limit_must_be_positive_integer(limit):
    with pytest.raises(ValueError, match="positive integer"):
        ParserConfig(max_table_output_size=limit)
