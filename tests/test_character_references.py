#!/usr/bin/env python

"""
Tests that HTML character references are decoded exactly once.

lxml already decodes character references while parsing the HTML, so the
resulting text must not be unescaped a second time.
"""

from inscriptis import get_annotated_text, get_text
from inscriptis.model.config import ParserConfig


def test_escaped_character_references_are_kept():
    # ``&amp;lt;`` is the markup for the literal text ``&lt;``
    html = "<p>Write &amp;lt; to obtain &lt; and &amp;amp; to obtain &amp;.</p>"
    assert get_text(html) == "Write &lt; to obtain < and &amp; to obtain &.\n"


def test_ampersands_in_urls():
    # ``&reg``, ``&sect`` and ``&not`` are legacy references that a second
    # decoding pass applies even without a trailing semicolon
    html = "<p>https://example.com/?q=1&amp;region=eu&amp;section=2&amp;notify=1</p>"
    assert get_text(html) == "https://example.com/?q=1&region=eu&section=2&notify=1\n"

    html = '<a href="/w/index.php?title=Chur&amp;action=edit&amp;section=13">edit</a>'
    config = ParserConfig(display_links=True)
    assert get_text(html, config) == "[edit](/w/index.php?title=Chur&action=edit&section=13)"


def test_preformatted_text_and_tables():
    assert get_text("<pre>&amp;copy; 2024</pre>") == "&copy; 2024"
    assert get_text("<table><tr><td>&amp;nbsp;</td></tr></table>") == "&nbsp;\n"


def test_annotation_offsets():
    config = ParserConfig(annotation_rules={"b": ["bold"]})

    result = get_annotated_text("<p>&amp;amp; <b>bold</b></p>", config)
    assert result["text"] == "&amp; bold\n"
    assert result["label"] == [(6, 10, "bold")]

    # table cells used to be unescaped twice, which shifted the offsets
    html = "<table><tr><td>&amp;amp;lt; <b>x</b></td><td>y</td></tr></table>"
    result = get_annotated_text(html, config)
    assert result["text"] == "&amp;lt; x  y\n"
    assert result["label"] == [(9, 10, "bold")]
    assert result["text"][9:10] == "x"
