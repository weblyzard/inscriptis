#!/usr/bin/env python

"""
Test borderline cases for table rows
"""

from unittest.mock import patch

from inscriptis import get_text
from inscriptis.html_properties import HorizontalAlignment, VerticalAlignment
from inscriptis.model.config import ParserConfig
from inscriptis.model.table import Table, TableCell, TableRow


def test_empty_row():
    tr = TableRow(cell_separator="   ")

    assert tr.width == 0
    assert tr.get_text() == ""


def test_table_cell_separator():
    html = "<html><body><table><tr><td>Hallo<br>Eins</td><td>Echo<br>Zwei</td></tr></table></html>"

    config = ParserConfig()
    assert get_text(html, config) == "Hallo  Echo\nEins   Zwei\n"

    config = ParserConfig(table_cell_separator="\t")
    assert get_text(html, config) == "Hallo\tEcho\nEins \tZwei\n"


def test_unannotated_cells_keep_positions_without_annotation_conversion():
    table = Table(left_margin_len=0, cell_separator="  ")
    cells = [TableCell(HorizontalAlignment.left, VerticalAlignment.top) for _ in range(2)]
    for cell in cells:
        cell.blocks = ["x"]
        table.add_cell(cell)
    table.get_text()

    with patch.object(TableCell, "get_annotations", side_effect=AssertionError("unexpected annotation conversion")):
        assert table.get_annotations(idx=10, left_margin_len=2) == []

    assert [cell.current_block.idx for cell in cells] == [12, 15]


def test_cell_subclass_annotation_override_is_called():
    class CustomCell(TableCell):
        def get_annotations(self, idx, row_width):
            self.called_with = (idx, row_width)
            return super().get_annotations(idx, row_width)

    cell = CustomCell(HorizontalAlignment.left, VerticalAlignment.top)
    cell.blocks = ["x"]
    table = Table(left_margin_len=0, cell_separator="  ")
    table.add_cell(cell)
    table.get_text()

    assert table.get_annotations(idx=10, left_margin_len=2) == []
    assert cell.called_with == (12, 3)
