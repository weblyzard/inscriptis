#!/usr/bin/env python

"""Test the handling of the HTML dialog element."""

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


def test_closed_dialog_is_hidden():
    html = "<body>a<dialog><p>Sign in</p></dialog>b</body>"
    assert get_text(html, config) == "ab"


def test_open_dialog_is_a_block():
    html = "<body>a<dialog open>Sign in</dialog>b</body>"
    assert get_text(html, config) == "a\nSign in\nb"
