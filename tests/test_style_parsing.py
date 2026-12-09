#!/usr/bin/env python

"""
Tests inscriptis' parsing of CSS style definitions.
"""

import pytest

from inscriptis import get_text
from inscriptis.html_properties import HorizontalAlignment, VerticalAlignment
from inscriptis.model.css import CssParse
from inscriptis.model.html_element import HtmlElement


def test_style_unit_parsing():
    html_element = HtmlElement()
    CssParse.attr_style("margin-top:2.666666667em;margin-bottom: 2.666666667em", html_element)
    assert html_element.margin_before == 3
    assert html_element.margin_after == 3


@pytest.mark.parametrize("align", ["RIGHT", "Right", " Right", "Right  ", "right"])
def test_horizontal_alignment(align):
    html_element = HtmlElement()
    CssParse.attr_horizontal_align(align, html_element)
    assert html_element.align == HorizontalAlignment.right


@pytest.mark.parametrize("valign", ["BOTTOm", "Bottom", " Bottom", "BOTTOM  ", "bottom"])
def test_vertical_alignment(valign):
    html_element = HtmlElement()
    CssParse.attr_vertical_align(valign, html_element)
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
