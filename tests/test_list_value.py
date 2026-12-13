#!/usr/bin/env python

"""Test list value in ordered and unordered lists."""

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


def test_value():
    html = "<body>Thomas <ol><li> a  <div>Anton</div>Maria</ol></body>"
    assert get_text(html, config) == "Thomas\n 1. a\n    Anton\n    Maria"

    html = """<body>Thomas <ol><li value="2"> a  <div>Anton</div>Maria</ol></body>"""
    assert get_text(html, config) == "Thomas\n 2. a\n    Anton\n    Maria"

    html = """<body>Thomas <ol><li value="2"> a  <ol><li><div>Anton</div></li></ol>Maria</ol></body>"""
    assert get_text(html, config) == "Thomas\n 2. a\n     1. Anton\n    Maria"

    html = """<body>Thomas <ol><li value="2"> a  <ol><li value="10"><div>Anton</div></li></ol>Maria</ol></body>"""
    assert get_text(html, config) == "Thomas\n 2. a\n    10. Anton\n    Maria"


def test_value_without_ol():
    """Behavior if the <ol> tag is missing."""
    html = """<body>Thomas <li value="2">Maria</li><li>Ana</li></body>"""
    assert get_text(html, config) == "Thomas\n* Maria\n* Ana"

    html = """<body>Thomas <li value="2">Maria</li><li>Ana</li></ul></body>"""
    assert get_text(html, config) == "Thomas\n* Maria\n* Ana"


def test_ol_start():
    html = """<body><ol start="5"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 5. a\n 6. b"

    # value on an item overrides the start of the list
    html = """<body><ol start="5"><li>a</li><li value="9">b</li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 5. a\n 9. b\n10. c"

    # nested lists keep their own start
    html = """<body><ol start="3"><li>a<ol start="7"><li>b</li></ol></li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 3. a\n     7. b\n 4. c"


def test_ol_start_zero_and_negative():
    html = """<body><ol start="0"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 0. a\n 1. b"

    html = """<body><ol start="-1"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == "-1. a\n 0. b"


def test_invalid_list_numbers_are_ignored():
    for attr in ("x", "", "1.5", "\u00b2", "\u0661", "9" * 5000):
        html = f"""<body><ol start="{attr}"><li value="{attr}">a</li><li>b</li></ol></body>"""
        assert get_text(html, config) == " 1. a\n 2. b", attr
