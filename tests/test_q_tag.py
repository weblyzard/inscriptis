#!/usr/bin/env python

"""
Ensure that quotation marks surround the contents of q elements.
"""

import pytest

from inscriptis import get_annotated_text, get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig
from inscriptis.model.html_element import HtmlElement
from inscriptis.model.tag import CustomHtmlTagHandlerMapping


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ("<p>He wrote <q>this is <b>very</b> important</q>.</p>", 'He wrote "this is very important".'),
        ("<p><q><i>All of it</i></q></p>", '"All of it"'),
        ("<p><q>one <b>two</b> three <i>four</i></q></p>", '"one two three four"'),
        (
            'Then, after <q><a href="/wiki/World_War_I">World War I</a></q>, in which he fought',
            'Then, after "World War I", in which he fought',
        ),
        ("<p><q>one<br>two</q></p>", '"one\ntwo"'),
        ("<p><q>one<!-- comment --> two</q></p>", '"one two"'),
        ("<p><q>outer <q>inner</q> outer</q></p>", '"outer "inner" outer"'),
        ("<table><tr><td><q>a <b>b</b> c</q></td><td>d</td></tr></table>", '"a b c"  d'),
        ("<pre>x <q>a\n<b>b</b>  c</q></pre>", 'x "a\nb  c"'),
        # without other elements or text
        ("<p><q>plain</q></p>", '"plain"'),
        ("<p>a<q></q>b</p>", 'a""b'),
        ("<p>a<q><b></b></q>b</p>", 'a""b'),
        ('<p>a<q style="display: none">b <b>c</b> d</q></p>', "a"),
        ("Empty <q> Q :-)", 'Empty " Q :-)"'),  # Borderline case: no closing tag
    ],
)
def test_quotes(profile, html, expected):
    config = ParserConfig(css=CSS_PROFILES[profile])
    assert get_text(html, config).strip() == expected


def test_quote_annotation():
    config = ParserConfig(annotation_rules={"q": ["quote"]})
    result = get_annotated_text("<p>x <q>a <b>b</b> c</q> y</p>", config)
    assert result["text"] == 'x "a b c" y\n'
    assert [result["text"][start:end] for start, end, _ in result["label"]] == ['"a b c"']


def test_nested_quote_annotations():
    config = ParserConfig(annotation_rules={"q": ["quote"]})
    result = get_annotated_text("<p><q>outer <q>inner</q> outer</q><q></q></p>", config)
    assert result["text"] == '"outer "inner" outer"""\n'
    assert sorted(result["text"][start:end] for start, end, _ in result["label"]) == [
        '""',
        '"inner"',
        '"outer "inner" outer"',
    ]


def test_custom_affixes():
    css = CSS_PROFILES["strict"].copy()
    css["strong"] = HtmlElement(prefix="**", suffix="**")
    config = ParserConfig(css=css)
    assert get_text("<p><strong>a <i>b</i> c</strong></p>", config).strip() == "**a **b** c**"
    assert get_text("<p><strong>one<br>two</strong></p>", config).strip() == "**one**\n**two**"
    assert get_text("<p>a<strong><br></strong>b</p>", config).strip() == "a\nb"


def test_custom_quote_handlers():
    def start_quote(state, _):
        state.tags[-1].write("\u201e")

    def end_quote(state):
        state.tags[-1].write("\u201c")

    mapping = CustomHtmlTagHandlerMapping(start_tag_mapping={"q": start_quote}, end_tag_mapping={"q": end_quote})
    config = ParserConfig(custom_html_tag_handler_mapping=mapping)
    assert get_text("<p><q>a <b>b</b> c</q></p>", config).strip() == "\u201ea b c\u201c"


def test_custom_handler_affixes_remain_per_text():
    def set_affixes(state, _):
        state.tags[-1].prefix = state.tags[-1].suffix = "**"

    mapping = CustomHtmlTagHandlerMapping(start_tag_mapping={"strong": set_affixes}, end_tag_mapping={})
    config = ParserConfig(custom_html_tag_handler_mapping=mapping)
    assert get_text("<strong>one<br>two</strong>", config).strip() == "**one**\n**two**"


def test_quoted_link_with_target():
    config = ParserConfig(display_links=True)
    assert get_text('<q><a href="/target">link</a></q>', config).strip() == '"[link](/target)"'


def test_whitespace_affixes():
    """The relaxed profile still separates each text within a span."""
    config = ParserConfig(css=CSS_PROFILES["relaxed"])
    assert get_text("a<span>b<i>c</i>d</span>e", config).strip() == "a b c d e"
