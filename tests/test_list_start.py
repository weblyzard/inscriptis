#!/usr/bin/env python

"""Test the start attribute of ordered lists."""

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


def test_start():
    html = """<body><ol start="5"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 5. a\n 6. b"

    html = """<body><ol start="0"><li>a</li></ol></body>"""
    assert get_text(html, config) == " 0. a"

    html = """<body><ol start="3"><li>a</li><li value="10">b</li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 3. a\n10. b\n11. c"


def test_start_of_nested_list():
    html = """<body><ol start="4"><li>a<ol start="7"><li>b</li></ol></li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 4. a\n     7. b\n 5. c"

    html = """<body><ol start="4"><li>a<ol><li>b</li></ol></li></ol></body>"""
    assert get_text(html, config) == " 4. a\n     1. b"


def test_invalid_start():
    html = """<body><ol start="x"><li>a</li></ol></body>"""
    assert get_text(html, config) == " 1. a"

    html = """<body><ol start=""><li>a</li></ol></body>"""
    assert get_text(html, config) == " 1. a"
