#!/usr/bin/env python

"""
Tests inscriptis' parsing of CSS style definitions.
"""

from inscriptis.html_properties import HorizontalAlignment, VerticalAlignment
import pytest

from inscriptis import get_text
from inscriptis.model.css import CssParse
from inscriptis.model.html_element import HtmlElement


def test_style_unit_parsing():
    html_element = HtmlElement()
    CssParse.attr_style("margin-top:2.666666667em;margin-bottom: 2.666666667em", html_element)
    assert html_element.margin_before == 3
    assert html_element.margin_after == 3


def test_alignment_in_any_case():
    html_element = HtmlElement()
    CssParse.attr_horizontal_align("RIGHT", html_element)
    CssParse.attr_vertical_align("Bottom", html_element)
    assert html_element.align == HorizontalAlignment.right
    assert html_element.valign == VerticalAlignment.bottom
@pytest.mark.parametrize("display", ["flex", "grid", "table", "list-item", "flow-root", "block flex"])
def test_block_level_display_values(display):
    """Elements whose outer display type is block start a new line."""
    html = '<span style="display: {0}">first</span><span style="display: {0}">second</span>'
    assert get_text(html.format(display)) == get_text(html.format("block"))


@pytest.mark.parametrize("display", ["inline", "inline-block", "inline-flex", "inline-grid", "inline flex"])
def test_inline_level_display_values(display):
    """Elements whose outer display type is inline stay on the same line."""
    html = f'<div style="display: {display}">first</div> <div style="display: {display}">second</div>'
    assert get_text(html) == "first second"
