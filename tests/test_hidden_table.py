#!/usr/bin/env python

"""Test the handling of tables, rows and cells that are not displayed."""

import pytest

from inscriptis import get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.model.config import ParserConfig

config = ParserConfig(css=CSS_PROFILES["strict"])


@pytest.mark.parametrize("hidden", ["hidden", 'style="display: none"'])
def test_hidden_table(hidden):
    table = "<tr><td>X</td><td>Y</td></tr><tr><td>Z</td></tr></table>"
    assert get_text(f"<body><p>a</p><table {hidden}>{table}<p>b</p></body>", config) == "a\n\nb\n"
    assert get_text(f"<body><p>a</p><div {hidden}><table>{table}</div><p>b</p></body>", config) == "a\n\nb\n"


@pytest.mark.parametrize("hidden", ["hidden", 'style="display: none"'])
def test_hidden_table_row(hidden):
    html = f"<body><table><tr><td>a</td></tr><tr {hidden}><td>XYZ</td><td>X</td></tr><tr><td>b</td></tr></table></body>"
    assert get_text(html, config) == "a\nb\n"


@pytest.mark.parametrize("hidden", ["hidden", 'style="display: none"'])
def test_hidden_table_cell(hidden):
    nested = "<table><tr><td>Y</td></tr></table>"
    html = f"<body><table><tr><td>a</td><td {hidden}>X{nested}</td><td>b</td></tr></table></body>"
    assert get_text(html, config) == "a  b\n"
