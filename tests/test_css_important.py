#!/usr/bin/env python

"""
Tests that the "!important" flag of a CSS declaration does not change its value.
"""

import pytest

from inscriptis import get_text


@pytest.mark.parametrize("suffix", [" !important", "!important", " ! important", " !IMPORTANT"])
def test_style_important(suffix):
    """A trailing `!important` does not change the meaning of the value."""
    html = f'<p style="display: none{suffix}">hidden</p><p style="margin-top: 2em{suffix}">visible</p>'
    assert get_text(html) == get_text('<p style="display: none">hidden</p><p style="margin-top: 2em">visible</p>')
    assert "hidden" not in get_text(html)


def test_display_block_important():
    assert get_text('<span style="display:block !important">a</span>b') == "a\nb"


def test_white_space_pre_important():
    assert get_text('<div style="white-space: pre !important">a   b</div>') == get_text(
        '<div style="white-space: pre">a   b</div>'
    )
