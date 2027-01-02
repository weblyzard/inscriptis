#!/usr/bin/env python

"""Test the handling of the HTML hidden attribute."""

import pytest

from inscriptis import get_annotated_text, get_text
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


def test_hidden_ordered_list_item():
    html = '<body><ol><li hidden>hidden</li><li style="display: none">also hidden</li><li>visible</li></ol></body>'
    assert get_text(html, config) == " 1. visible"


def test_hidden_br():
    assert get_text("<body>a<br hidden>b</body>", config) == "ab"
    assert get_text('<body>a<br style="display: none">b</body>', config) == "ab"
    assert get_text("<body>a<div hidden>hello<br>world</div>b</body>", config) == "ab"


def test_hidden_table():
    assert get_text("<body>a<table hidden><tr><td>secret</td></tr></table>b</body>", config) == "ab"
    assert get_text('<body>a<table style="display: none"><tr><td>secret</td></tr></table>b</body>', config) == "ab"
    assert get_text("<body>a<div hidden><table><tr><td>secret</td></tr></table></div>b</body>", config) == "ab"


def test_hidden_table_rows_and_cells():
    assert (
        get_text("<body><table><tr><td>a</td><td hidden>secret</td><td>c</td></tr></table></body>", config) == "a  c\n"
    )
    assert (
        get_text("<body><table><tr hidden><td>secret</td></tr><tr><td>visible</td></tr></table></body>", config)
        == "visible\n"
    )


def test_hidden_image_does_not_affect_caption_deduplication():
    cfg = ParserConfig(css=CSS_PROFILES["strict"], display_images=True, deduplicate_captions=True)
    html = '<body><div hidden><img alt="Logo"></div><img alt="Logo"></body>'
    assert get_text(html, cfg) == "[Logo]"


def test_hidden_table_produces_no_annotation():
    cfg = ParserConfig(css=CSS_PROFILES["strict"], annotation_rules={"table": ["table"]})
    assert get_annotated_text("<body>a<table hidden><tr><td>secret</td></tr></table>b</body>", cfg) == {
        "text": "ab",
        "label": [],
    }


def test_not_hidden():
    html = "<body>a<span>X</span>b</body>"
    assert get_text(html, config) == "aXb"
