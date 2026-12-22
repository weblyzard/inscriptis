"""Handle the <br> tag."""

from inscriptis.html_properties import Display
from inscriptis.model.html_document_state import HtmlDocumentState


def br_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Handle the <br> tag."""
    if state.tags[-1].display != Display.none:
        state.tags[-1].canvas.write_newline()
