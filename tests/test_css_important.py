#!/usr/bin/env python

"""
Tests that the "!important" flag of a CSS declaration does not change its value.
"""

from inscriptis import get_text


def test_display_none_important():
    html = '<p>a</p><div style="display: none !important">hidden</div><p>b</p>'
    assert "hidden" not in get_text(html)


def test_display_block_important():
    assert get_text('<span style="display:block !important">a</span>b') == "a\nb"


def test_white_space_pre_important():
    assert get_text('<div style="white-space: pre !important">a   b</div>') == get_text(
        '<div style="white-space: pre">a   b</div>'
    )


def test_margin_important():
    assert get_text('<div style="margin-top: 2em ! important">a</div>b') == get_text(
        '<div style="margin-top: 2em">a</div>b'
    )
