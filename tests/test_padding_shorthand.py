#!/usr/bin/env python

"""
Tests that the left padding of the CSS `padding` shorthand is applied.
"""

import pytest

from inscriptis import get_text


def _text(style):
    return get_text(f'<div>a</div><div style="{style}">b</div>')


@pytest.mark.parametrize(
    "shorthand, left",
    [
        ("padding: 4em", "4em"),
        ("padding: 0 4em", "4em"),
        ("padding: 1em 4em 2em", "4em"),
        ("padding: 0 0 0 4em", "4em"),
        ("padding: 0 4em 0 2em", "2em"),
        ("padding: 32px !important", "4em"),
        ("PADDING:4em", "4em"),
        ("padding: 4em; padding-left: 0", "0"),
        ("padding-left: 4em; padding: 0", "0"),
    ],
)
def test_padding_shorthand(shorthand, left):
    assert _text(shorthand) == _text(f"padding-left: {left}")


def test_padding_shorthand_indents_the_text():
    # the default profile indents a div by two characters
    assert _text("padding: 0 0 0 4em") == "  a\n    b"


def test_padding_shorthand_removes_the_default_padding():
    assert get_text('<ul style="padding: 0"><li>a</li></ul>') == "* a"


@pytest.mark.parametrize("value", ["", "1em 2em 3em 4em 5em", "calc(1em + 2em)"])
def test_padding_shorthand_ignores_values_it_cannot_apply(value):
    """Verify that invalid or unsupported CSS padding shorthand values are ignored."""
    assert _text(f"padding: {value}") == get_text("<div>a</div><div>b</div>")
