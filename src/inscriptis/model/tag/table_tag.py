"""Handle the <table>, <tr> and <td> tags."""

from bisect import bisect_left

from inscriptis.annotation import Annotation
from inscriptis.html_properties import Display
from inscriptis.model.canvas import Canvas
from inscriptis.model.html_document_state import HtmlDocumentState
from inscriptis.model.html_element import HtmlElement
from inscriptis.model.table import Table, TableCell


def td_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Handle the <td> tag."""
    if state.current_table:
        # open td tag
        table_cell = TableCell(align=state.tags[-1].align, valign=state.tags[-1].valign)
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


def _write_out_of_table_text(tag: HtmlElement, raw_text: str, text: str, annotations: list[Annotation]) -> None:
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
    if tag.display == Display.none:
        return

    canvas = tag.canvas
    canvas.write(tag, tag.prefix + text)

    if annotations:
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


def table_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </table> tag."""
    parent_tag = state.tags[-2]  # last tag before the table
    table_tag = state.tags[-1]  # table tag
    out_of_table_canvas = table_tag.canvas
    # Exclude the table's own annotations, which are added when it is closed.
    out_of_table_annotation_count = len(out_of_table_canvas.annotations)
    if state.current_table:
        td_end_handler(state)
    table = state.current_table.pop()

    out_of_table_raw_text = out_of_table_canvas.get_text()
    out_of_table_text = out_of_table_raw_text.strip()
    if out_of_table_text:
        if out_of_table_annotation_count:
            _write_out_of_table_text(
                parent_tag,
                out_of_table_raw_text,
                out_of_table_text,
                out_of_table_canvas.annotations[:out_of_table_annotation_count],
            )
        else:
            parent_tag.write(out_of_table_text)
        parent_tag.canvas.write_newline()

    parent_tag.canvas.flush_inline()
    start_idx = parent_tag.canvas.current_block.idx
    parent_tag.write_verbatim_text(table.get_text())

    # transfer annotations from the current tag
    if table_tag.annotation:
        end_idx = parent_tag.canvas.current_block.idx
        for a in table_tag.annotation:
            parent_tag.canvas.annotations.append(Annotation(start_idx, end_idx, a))

    # transfer in-table annotations
    parent_tag.canvas.annotations.extend(table.get_annotations(start_idx, parent_tag.canvas.left_margin))

    # write_verbatim_text() opened a block whose prefix is read above for the
    # annotation offsets; drop it now so sibling tables do not accumulate padding
    if parent_tag.display == Display.block:
        parent_tag.canvas.current_block.prefix.remove_last_prefix()
