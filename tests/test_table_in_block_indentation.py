"""Tables in padded block elements and list items must not duplicate the padding or bullets."""

from inscriptis import get_annotated_text, get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


def test_table_in_padded_div_keeps_padding():
    html = "<div><table><tr><td>a</td><td>b</td></tr><tr><td>c</td></tr></table>after</div>"
    lines = get_text(html).split("\n")
    assert lines[:3] == ["  a  b", "  c", "  after"]


def test_table_in_list_item_uses_a_single_bullet():
    html = "<ul><li><table><tr><td>a</td></tr><tr><td>b</td></tr></table></li><li>c</li></ul>"
    lines = [line for line in get_text(html).split("\n") if line.strip()]
    assert lines == ["  * a", "    b", "  * c"]


def test_table_after_list_item_text():
    html = "<ol><li>first<table><tr><td>a</td></tr></table></li><li>second</li></ol>"
    lines = [line for line in get_text(html).split("\n") if line.strip()]
    assert lines == [" 1. first", "    a", " 2. second"]


def test_table_in_list_item_strict_profile():
    html = "<ul><li><table><tr><td>a</td></tr></table></li></ul>"
    config = ParserConfig(css=CSS_PROFILES["strict"])
    lines = [line for line in get_text(html, config).split("\n") if line.strip()]
    assert lines == ["  * a"]


def test_table_annotation_in_list_item():
    html = "<ul><li><table><tr><td><b>a</b></td><td>b</td></tr></table></li></ul>"
    result = get_annotated_text(html, ParserConfig(annotation_rules={"b": ["bold"]}))
    assert [result["text"][start:end] for start, end, _ in result["label"]] == ["a"]
