"""The options of a select box are written on separate lines, as in browsers."""

import pytest

from inscriptis import get_text


@pytest.mark.parametrize(
    "html, expected",
    [
        ("<select><option>Red</option><option>Blue</option></select>", "Red\nBlue"),
        ("a<select><option>Red</option></select>b", "a\nRed\nb"),
        ('<select><optgroup label="x"><option>Red</option></optgroup><option>Blue</option></select>', "Red\nBlue"),
        ("<select>\n  <option>Red</option>\n  <option>Blue</option>\n</select>", "Red\nBlue"),
        ("<datalist><option>Red</option></datalist>a", "a"),
    ],
)
def test_select_options(html, expected):
    assert get_text(html) == expected
