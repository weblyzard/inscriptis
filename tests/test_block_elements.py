#!/usr/bin/env python

"""Block-level HTML elements must not run their text together."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

BLOCK_TAGS = [
    "section",
    "search",
    "form",
    "fieldset",
    "legend",
    "details",
    "summary",
    "center",
    "dl",
    "dt",
    "dd",
    "menu",
    "dir",
]


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
@pytest.mark.parametrize("tag", BLOCK_TAGS)
def test_adjacent_block_elements_are_on_separate_lines(tag, profile):
    """Two sibling block elements are rendered on separate lines."""
    html = f"<{tag}>one</{tag}><{tag}>two</{tag}>"
    config = ParserConfig(css=CSS_PROFILES[profile])
    assert get_text(html, config).strip() == "one\ntwo"


def test_definition_list():
    """Terms and their definitions are not merged into one word."""
    html = "<dl><dt>Term<dd>Definition<dt>Other<dd>Text</dl>"
    assert get_text(html) == "Term\nDefinition\nOther\nText"


def test_sections_around_text():
    """Text before and after a section stays separate from the section."""
    html = "before<section>inside</section>after"
    assert get_text(html) == "before\ninside\nafter"
