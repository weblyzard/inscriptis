#!/usr/bin/env python

"""Test the reversed attribute of ordered lists."""

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


def test_reversed_counts_down_from_the_number_of_items():
    html = """<body><ol reversed><li>a</li><li>b</li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 3. a\n 2. b\n 1. c"

    html = """<body><ol reversed><li>a</li></ol></body>"""
    assert get_text(html, config) == " 1. a"


def test_reversed_with_start():
    html = """<body><ol reversed start="3"><li>a</li><li>b</li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 3. a\n 2. b\n 1. c"

    html = """<body><ol reversed start="5"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 5. a\n 4. b"


def test_reversed_with_invalid_start():
    html = """<body><ol reversed start="x"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n 1. b"

    html = """<body><ol reversed start=""><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n 1. b"


def test_reversed_with_value():
    html = """<body><ol reversed><li>a</li><li value="10">b</li><li>c</li></ol></body>"""
    assert get_text(html, config) == " 3. a\n10. b\n 9. c"

    html = """<body><ol reversed start="7"><li value="2">a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n 1. b"


def test_reversed_boolean_attribute():
    """A boolean attribute is present regardless of its value."""
    html = """<body><ol reversed="false"><li>a</li><li>b</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n 1. b"


def test_nested_reversed_lists():
    html = """<body><ol reversed><li>a<ol reversed><li>b</li><li>c</li></ol></li><li>d</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n     2. b\n     1. c\n 1. d"

    html = """<body><ul><li>a<ol reversed><li>b</li><li>c</li></ol></li></ul></body>"""
    assert get_text(html, config) == "  * a\n     2. b\n     1. c"

    # an ascending list nested in a reversed one keeps counting up
    html = """<body><ol reversed><li>a<ol><li>b</li><li>c</li></ol></li><li>d</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n     1. b\n     2. c\n 1. d"


def test_reversed_does_not_affect_later_lists():
    html = """<body><ol reversed><li>a</li><li>b</li></ol><ol><li>c</li><li>d</li></ol></body>"""
    assert get_text(html, config) == " 2. a\n 1. b\n 1. c\n 2. d"


def test_reversed_is_ignored_by_unordered_lists():
    html = """<body><ul reversed><li>a</li><li>b</li></ul></body>"""
    assert get_text(html, config) == "  * a\n  * b"


def test_empty_reversed_list():
    html = """<body><ol reversed></ol></body>"""
    assert get_text(html, config) == ""
