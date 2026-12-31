"""Test that content which browsers never render is not part of the text."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
@pytest.mark.parametrize("tag", ["canvas", "iframe", "meter", "noembed", "progress"])
def test_fallback_content_is_hidden(tag, profile):
    config = ParserConfig(css=CSS_PROFILES[profile])

    assert get_text(f"<body>a<{tag}>Please update your <b>browser</b>.</{tag}>b</body>", config) == "ab"


@pytest.mark.parametrize("profile", ["strict", "relaxed"])
def test_math_annotation_is_hidden(profile):
    config = ParserConfig(css=CSS_PROFILES[profile])
    html = (
        "<body><math><semantics><msup><mi>x</mi><mn>2</mn></msup>"
        '<annotation encoding="application/x-tex">x^{2}</annotation>'
        '<annotation-xml encoding="MathML-Content"><ci>x</ci></annotation-xml>'
        "</semantics></math></body>"
    )

    assert get_text(html, config) == "x2"
