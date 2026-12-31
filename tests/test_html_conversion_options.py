#!/usr/bin/env python

"""
Tests different HTML to text conversion options.
"""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


def test_display_links():
    html = """<html>
                 <body>
                   <a href="first">first</a>
                   <a href="second">second</a>
                   <a name="third">third</a>
                 </body>
                </html>
            """
    config = ParserConfig(display_links=True)
    assert get_text(html, config).strip() == "[first](first) [second](second) third"


def test_display_anchors():
    html = """<html>
                 <body>
                   <a name="first">first</a>
                   <a href="second">second</a>
                 </body>
                </html>
            """
    config = ParserConfig(display_anchors=True)
    assert get_text(html, config).strip() == "[first](first) second"


def test_display_links_and_anchors():
    html = """<html>
                 <body>
                   <a href="first">first</a>
                   <a href="second">second</a>
                   <a name="third">third</a>
                 </body>
                </html>
            """
    config = ParserConfig(display_links=True, display_anchors=True)
    assert get_text(html, config).strip() == "[first](first) [second](second) [third](third)"


@pytest.mark.parametrize(
    ("config_options", "outer", "inner", "expected"),
    [
        ({"display_links": True}, 'href="outer"', 'href="inner"', "[\n[x](inner)\n](outer)"),
        ({"display_links": True}, 'href="outer"', "", "[\nx\n](outer)"),
        ({"display_links": True}, "", 'href="inner"', "[x](inner)"),
        ({"display_anchors": True}, 'name="outer"', 'name="inner"', "[\n[x](inner)\n](outer)"),
        (
            {"display_links": True, "display_anchors": True},
            'href="outer" name="unused"',
            'name="inner"',
            "[\n[x](inner)\n](outer)",
        ),
    ],
)
def test_nested_link_targets(config_options, outer, inner, expected):
    html = f"<a {outer}><div><a {inner}>x</a></div></a>"
    config = ParserConfig(css=CSS_PROFILES["strict"], **config_options)
    assert get_text(html, config) == expected


def test_nested_link_target_is_not_amplified():
    target = "x" * 10_000
    html = '<a href="outer"><div>' * 39 + f'<a href="{target}">text</a>' + "</div></a>" * 39
    config = ParserConfig(css=CSS_PROFILES["strict"], display_links=True)

    text = get_text(html, config)
    assert text.count(target) == 1
    assert len(text) < len(html) * 2


def test_display_images():
    html = """<html>
                 <body>
                   <img src="test1" alt="Ein Test Bild" title="Hallo" />
                   <img src="test2" alt="Ein Test Bild" title="Juhu" />
                   <img src="test3" alt="Ein zweites Bild" title="Echo" />
                 </body>
                </html>
            """
    config = ParserConfig(display_images=True)
    assert get_text(html, config).strip() == "[Ein Test Bild] [Ein Test Bild] [Ein zweites Bild]"


def test_display_images_deduplicated():
    html = """<html>
                 <body>
                   <img src="test1" alt="Ein Test Bild" title="Hallo" />
                   <img src="test2" alt="Ein Test Bild" title="Juhu" />
                   <img src="test3" alt="Ein zweites Bild" title="Echo" />
                 </body>
                </html>
            """
    config = ParserConfig(display_images=True, deduplicate_captions=True)
    assert get_text(html, config).strip() == "[Ein Test Bild] [Ein zweites Bild]"
