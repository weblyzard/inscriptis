#!/usr/bin/env python

"""Test the handling of the HTML dialog element."""

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


def test_closed_dialog_is_hidden():
    html = "<body>a<dialog><p>Sign in</p></dialog>b</body>"
    assert get_text(html, config) == "ab"


def test_open_dialog_is_a_block():
    html = "<body>a<dialog open>Sign in</dialog>b</body>"
    assert get_text(html, config) == "a\nSign in\nb"


def test_closed_dialog_hides_styled_children():
    html = '<body>a<dialog style="display:block"><div>Hidden</div><dialog open>Hidden</dialog></dialog>b</body>'
    assert get_text(html, config) == "ab"


def test_open_attribute_is_boolean():
    html = '<body>a<dialog open="false">Sign in</dialog>b</body>'
    assert get_text(html, config) == "a\nSign in\nb"


def test_open_dialog_respects_hidden_style():
    html = '<body>a<dialog open style="display:none">Hidden</dialog>b</body>'
    assert get_text(html, config) == "ab"


def test_closed_dialog_hides_table_and_br():
    assert get_text("<body>a<dialog><table><tr><td>secret</td></tr></table></dialog>b</body>", config) == "ab"
    assert get_text("<body>a<dialog>hello<br>world</dialog>b</body>", config) == "ab"
