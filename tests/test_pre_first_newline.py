"""Test that the line break right after an opening <pre> tag is not rendered."""

import pytest

from inscriptis import get_text


@pytest.mark.parametrize(
    ("html", "expected"),
    [
        ("<pre>\ndef f():\n    pass</pre>", "def f():\n    pass"),
        ("<pre>\r\na</pre>", "a"),
        ("<listing>\na</listing>", "a"),
        ("<p>x</p><pre>\na</pre>", "x\n\na"),
        # only the first line break is dropped, and only right after the tag
        ("<pre>\n\na</pre>", "\na"),
        ("<pre> \na</pre>", " \na"),
        ("<pre><b>\na</b></pre>", "\na"),
        ("<xmp>\na</xmp>", "\na"),
    ],
)
def test_pre_first_newline(html, expected):
    assert get_text(html) == expected
