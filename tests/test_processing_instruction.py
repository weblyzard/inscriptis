#!/usr/bin/env python

"""Test the handling of text that follows a processing instruction."""

import pytest

from inscriptis import get_annotated_text, get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


@pytest.mark.parametrize(
    "instruction",
    [
        '<?xml:namespace prefix = o ns = "urn:schemas-microsoft-com:office:office" />',
        "<?php echo 1; ?>",
    ],
)
@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ("<p>one {} two</p>", "one two\n"),
        ("<p>one{}<b> two</b> three</p>", "one two three\n"),
        ("<ul><li>{}one<li>two</ul>", "  * one\n  * two"),
        ("<table><tr><td>{}one<td>two</table>", "one  two\n"),
        ("<pre>one{}\n  two</pre>", "one\n  two"),
    ],
)
def test_text_after_processing_instruction(html, expected, instruction):
    assert get_text(html.format(instruction), config) == expected


def test_annotation_covers_text_after_processing_instruction():
    rules = ParserConfig(css=CSS_PROFILES["strict"], annotation_rules={"b": ["bold"]})
    result = get_annotated_text("<p>a <b>one<?php echo 1; ?> two</b></p>", rules)

    assert result["text"] == "a one two\n"
    assert result["label"] == [(2, 9, "bold")]
