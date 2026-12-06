#!/usr/bin/env python

"""
Tests inscriptis' parsing of CSS style definitions.
"""

from inscriptis.html_properties import HorizontalAlignment, VerticalAlignment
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
