#!/usr/bin/env python

"""Test the start attribute of ordered lists."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


@pytest.mark.parametrize(
    ("start", "value", "expected"),
    [
        ("", "", " 1. first\n 2. second\n 3. third"),
        ("", ' value="99"', " 1. first\n99. second\n100. third"),
        ("", ' value="99999999999"', " 1. first\n 2. second\n 3. third"),  # ignore too long item values
        (' start="99999999999"', "", " 1. first\n 2. second\n 3. third"),  # ignore too long start values
    ],
)
def test_list_numbers_too_long(start, value, expected):
    html = f"""<html><body>
        <ol{start}>
            <li>first</li>
            <li{value}>second</li>
            <li>third</li>
        </ol></body></html>
    """

    print("***\n" + get_text(html, config=config) + "\n***")
    assert get_text(html, config=config) == expected
