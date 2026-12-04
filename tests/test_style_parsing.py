#!/usr/bin/env python

"""
Tests inscriptis' parsing of CSS style definitions.
"""

import pytest

from inscriptis import get_text
from inscriptis.model.css import CssParse
from inscriptis.model.html_element import HtmlElement


def test_style_unit_parsing():
    html_element = HtmlElement()
    CssParse.attr_style("margin-top:2.666666667em;margin-bottom: 2.666666667em", html_element)
    assert html_element.margin_before == 3
    assert html_element.margin_after == 3


@pytest.mark.parametrize("suffix", [" !important", "!important", " ! important", " !IMPORTANT"])
def test_style_important(suffix):
    """A trailing `!important` does not change the meaning of the value."""
    html = f'<p style="display: none{suffix}">hidden</p><p style="margin-top: 2em{suffix}">visible</p>'
    assert get_text(html) == get_text('<p style="display: none">hidden</p><p style="margin-top: 2em">visible</p>')
    assert "hidden" not in get_text(html)
