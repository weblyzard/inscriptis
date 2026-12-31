#!/usr/bin/env python

"""Test the handling of the HTML audio and video elements."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
@pytest.mark.parametrize("tag", ["audio", "video"])
def test_media_fallback_is_hidden(tag, profile):
    html = f'<body>a<{tag} controls><source src="a.ogg"><p>Your browser cannot play this.</p></{tag}>b</body>'
    config = ParserConfig(css=CSS_PROFILES[profile])

    assert get_text(html, config) == "ab"
