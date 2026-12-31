"""Handle the <table>, <tr> and <td> tags."""

from bisect import bisect_left

from inscriptis.annotation import Annotation
from inscriptis.html_properties import Display, HorizontalAlignment, VerticalAlignment
from inscriptis.model.canvas import Canvas
from inscriptis.model.html_document_state import HtmlDocumentState
from inscriptis.model.html_element import HtmlElement
from inscriptis.model.table import Table, TableCell


def td_start_handler(state: HtmlDocumentState, attrs: dict) -> None:
    """Handle the <td> tag."""
    if state.current_table:
        # open td tag
        cell, row = state.tags[-1], state.tags[-2]
        align, valign = cell.align, cell.valign
        # a cell without its own alignment takes the one of its row
        if row.tag == "tr":
            if "align" not in attrs and align == HorizontalAlignment.left:
                align = row.align
            if "valign" not in attrs and valign == VerticalAlignment.middle:
                valign = row.valign
        table_cell = TableCell(align=align, valign=valign)
        state.tags[-1].canvas = table_cell
        state.current_table[-1].add_cell(table_cell)


def tr_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Handle the <tr> tag."""
    if state.current_table:
        state.current_table[-1].add_row()


def table_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Handle the <table> tag."""
    state.tags[-1].set_canvas(Canvas())
    state.current_table.append(
        Table(
            left_margin_len=state.tags[-1].canvas.left_margin,
            cell_separator=state.config.table_cell_separator,
            max_output_size=state.config.max_table_output_size,
        ),
    )


def td_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </td> tag."""
    if state.current_table:
        state.tags[-1].canvas.close_tag(state.tags[-1])


def _write_out_of_table_text(tag: HtmlElement, raw_text: str, text: str, annotations: list[Annotation] | None) -> None:
    """Write text that is not part of any table cell (e.g., captions) to the given tag.

    The text is written with the tag's whitespace handling, which may collapse
    or extend whitespace. Annotations recorded for the text are therefore
    mapped to the new positions based on the text's non-whitespace characters,
    which are written unchanged.

    Args:
        tag: the tag to which the text is written.
        raw_text: the text as rendered on the table's canvas.
        text: the text to write (i.e., the stripped raw_text).
        annotations: the annotations with indices relative to raw_text.

    """
    if not text or tag.display == Display.none:
        return

    canvas = tag.canvas
    if not annotations:
        tag.write(text)
        canvas.write_newline()
        return

    canvas.write(tag, tag.prefix + text)
    raw_positions = [idx for idx, ch in enumerate(raw_text) if not ch.isspace()]
    content = canvas.current_block.content
    content_start = canvas.current_block.idx - len(content)
    out_positions = [idx for idx, ch in enumerate(content) if not ch.isspace()][-len(raw_positions) :]
    if [raw_text[i] for i in raw_positions] == [content[i] for i in out_positions]:
        for annotation in annotations:
            first = bisect_left(raw_positions, annotation.start)
            last = bisect_left(raw_positions, annotation.end) - 1
            if first <= last:
                canvas.annotations.append(
                    Annotation(
                        content_start + out_positions[first],
                        content_start + out_positions[last] + 1,
                        annotation.metadata,
                    )
                )

    if tag.suffix:
        canvas.write(tag, tag.suffix)
    canvas.write_newline()


def table_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </table> tag."""
    parent_tag = state.tags[-2]  # last tag before the table
    table_tag = state.tags[-1]  # table tag
    parent_canvas = parent_tag.canvas
    out_of_table_canvas = table_tag.canvas
    out_of_table_annotation_count = len(out_of_table_canvas.annotations)

    # Exclude the table's own annotations, which are added when it is closed.
    if state.current_table:
        td_end_handler(state)
    table = state.current_table.pop()

    if out_of_table_canvas.current_block.idx > 0:
        out_of_table_raw_text = out_of_table_canvas.get_text()
        if out_of_table_text := out_of_table_raw_text.strip():
            _write_out_of_table_text(
                parent_tag,
                out_of_table_raw_text,
                out_of_table_text,
                out_of_table_canvas.annotations[:out_of_table_annotation_count]
                if out_of_table_annotation_count
                else None,
            )

    parent_canvas.flush_inline()
    start_idx = parent_canvas.current_block.idx
    parent_tag.write_verbatim_text(table.get_text())

    # transfer annotations from the current tag
    if table_tag.annotation:
        end_idx = parent_canvas.current_block.idx
        parent_canvas.annotations.extend(Annotation(start_idx, end_idx, a) for a in table_tag.annotation)

    # transfer in-table annotations
    parent_canvas.annotations.extend(table.get_annotations(start_idx, parent_canvas.left_margin))
