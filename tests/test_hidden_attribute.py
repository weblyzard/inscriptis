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


@pytest.mark.parametrize("hidden", ["hidden", 'style="display: none"'])
def test_hidden_text_after_comment(hidden):
    assert get_text(f"<body>a<span {hidden}>X<!-- -->Y</span>b</body>", config) == "ab"
    assert get_text(f"<body>a<div {hidden}><p>X<!-- -->Y</p></div>b</body>", config) == "ab"


@pytest.mark.parametrize("hidden", ["hidden", 'style="display: none"'])
def test_hidden_line_break(hidden):
    assert get_text(f"<body>a<br {hidden}>b</body>", config) == "ab"
    assert get_text(f"<body>a<span {hidden}>X<br>Y</span>b</body>", config) == "ab"


def test_hidden_list_item_is_not_counted():
    html = '<body><ol><li>a<li hidden>b<li hidden value="7">c<li>d</ol></body>'
    assert get_text(html, config) == " 1. a\n 2. d"


def test_hidden_image_is_not_a_duplicate():
    html = '<body><img alt="a" hidden><img alt="a"><img alt="a"></body>'
    image_config = ParserConfig(css=CSS_PROFILES["strict"], display_images=True, deduplicate_captions=True)
    assert get_text(html, image_config) == "[a]"


def test_hidden_table_does_not_affect_layout():
    html = "<body>a<table hidden><tr><td>X</td></tr></table>b</body>"
    assert get_text(html, config) == "ab"


def test_visible_comment_tail_preserves_relaxed_spacing():
    relaxed_config = ParserConfig(css=CSS_PROFILES["relaxed"])
    assert get_text("<body>a<span>x<!-- -->y</span>b</body>", relaxed_config) == "a x yb"


def test_not_hidden():
    html = "<body>a<span>X</span>b</body>"
    assert get_text(html, config) == "aXb"
