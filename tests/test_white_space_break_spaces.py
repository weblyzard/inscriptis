"""Test `white-space: break-spaces`, which keeps spaces and line breaks."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


@pytest.mark.parametrize(
    ("content", "expected"),
    [
        ("a   b\n  c", "a   b\n  c"),
        ("  a   b  \n\n  c  ", "  a   b  \n\n  c  "),
        ("a  <b>  b</b>\n  c", "a    b\n  c"),
    ],
)
def test_break_spaces(content, expected):
    config = ParserConfig(css=CSS_PROFILES["strict"])

    result = get_text(f'<div style="white-space: break-spaces">{content}</div>', config)
    assert result == expected
    assert result == get_text(f'<div style="white-space: pre-wrap">{content}</div>', config)


def test_break_spaces_span_in_normal_text():
    config = ParserConfig(css=CSS_PROFILES["strict"])
    content = "a   b\n  c"

    result = get_text(f'<div>x   <span style="white-space: break-spaces">{content}</span>   y</div>', config)
    assert result == "x a   b\n  c y"
    assert result == get_text(f'<div>x   <span style="white-space: pre-wrap">{content}</span>   y</div>', config)
