"""Handle the <dialog> tag."""

from inscriptis.html_properties import Display
from inscriptis.model.html_document_state import HtmlDocumentState


def dialog_start_handler(state: HtmlDocumentState, attrs: dict) -> None:
    """Hide dialogs without an open attribute."""
    if "open" not in attrs:
        state.tags[-1].display = Display.none
