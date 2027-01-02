"""Handle the <q> tag."""

from inscriptis.html_properties import Display
from inscriptis.model.html_document_state import HtmlDocumentState


def q_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Write the opening quotation mark."""
    tag = state.tags[-1]
    if tag.annotation:
        tag.canvas.open_annotation(tag)
    tag.canvas.write(tag, '"')


def q_end_handler(state: HtmlDocumentState) -> None:
    """Write the closing quotation mark."""
    tag = state.tags[-1]
    if tag.display != Display.none:
        tag.canvas.write(tag, '"')
