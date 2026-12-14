#!/usr/bin/env python

"""Browsers render a horizontal rule on its own line and do not render templates, data lists, ruby fallbacks
and noframes content as text."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
def test_hr_is_a_block(profile):
    config = ParserConfig(css=CSS_PROFILES[profile])
    assert get_text("<body>a<hr>b</body>", config).strip() == "a\nb"
    assert get_text("<body><p>a</p><hr><p>b</p></body>", config).strip() == "a\n\nb"


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
@pytest.mark.parametrize("tag", ["template", "datalist", "rp", "noframes"])
def test_not_rendered(tag, profile):
    config = ParserConfig(css=CSS_PROFILES[profile])
    assert get_text(f"<body>a<{tag}>X<p>Y</p></{tag}>b</body>", config).strip() == "ab"


def test_ruby_without_its_fallback_parentheses():
    html = "<body><ruby>漢<rp>(</rp><rt>kan</rt><rp>)</rp></ruby></body>"
    assert get_text(html).strip() == "漢kan"
