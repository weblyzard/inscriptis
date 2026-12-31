#!/usr/bin/env python

"""
Tests that the top and bottom margin of the CSS `margin` shorthand is applied.
"""

import pytest

from inscriptis import get_text


def _text(margin):
    return get_text(f'a<p style="{margin}">b</p>c')


@pytest.mark.parametrize(
    "shorthand, longhand",
    [
        ("margin: 0", "margin-top: 0; margin-bottom: 0"),
        ("margin: 0 auto", "margin-top: 0; margin-bottom: 0"),
        ("margin: 2em 0", "margin-top: 2em; margin-bottom: 2em"),
        ("margin: 2em 0 0", "margin-top: 2em; margin-bottom: 0"),
        ("margin: 0 0 3em 1em", "margin-top: 0; margin-bottom: 3em"),
        ("margin: 3em !important", "margin-top: 3em; margin-bottom: 3em"),
        ("MARGIN:0", "margin-top: 0; margin-bottom: 0"),
        ("margin: 4em; margin-top: 0", "margin-top: 0; margin-bottom: 4em"),
        ("margin-top: 4em; margin: 0", "margin-top: 0; margin-bottom: 0"),
    ],
)
def test_margin_shorthand(shorthand, longhand):
    assert _text(shorthand) == _text(longhand)


def test_margin_shorthand_removes_the_default_margin():
    assert get_text('a<p style="margin: 0">b</p>c') == "a\nb\nc"


@pytest.mark.parametrize("value", ["", "1em 2em 3em 4em 5em", "calc(1em + 2em)"])
def test_margin_shorthand_ignores_values_it_cannot_apply(value):
    """Verify that invalid or unsupported CSS margin shorthand values are ignored."""
    assert _text(f"margin: {value}") == get_text("a<p>b</p>c")
