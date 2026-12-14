#!/usr/bin/env python

"""Test the handling of the HTML hidden attribute."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


@pytest.mark.parametrize("hidden", ["hidden", 'hidden=""', 'hidden="hidden"', 'hidden="until-found"', "HIDDEN"])
def test_hidden(hidden):
    assert get_text(f"<body>a<span {hidden}>X</span>b</body>", config) == "ab"
    assert get_text(f"<body>a<div {hidden}>X</div>b</body>", config) == "ab"


def test_hidden_children():
    html = "<body><div hidden>X<p>Y</p><ul><li>Z</ul></div>b</body>"
    assert get_text(html, config) == "b"


def test_hidden_list_item():
    html = "<body><ul><li>a<li hidden>b<li>c</ul></body>"
    assert get_text(html, config) == "  * a\n  * c"


def test_not_hidden():
    html = "<body>a<span>X</span>b</body>"
    assert get_text(html, config) == "aXb"
