"""Handle the <li>, <ol>, <ul> tags."""

from contextlib import suppress

from inscriptis.html_properties import Display
from inscriptis.model.html_document_state import HtmlDocumentState

UL_COUNTER = ("* ", "+ ", "o ", "- ")
UL_COUNTER_LEN = len(UL_COUNTER)


def get_bullet(state: HtmlDocumentState) -> str:
    """Return the bullet that correspond to the given index."""
    return UL_COUNTER[len(state.li_counter) % UL_COUNTER_LEN]


def li_start_handler(state: HtmlDocumentState, tag: dict) -> None:
    """Handle the <li> tag."""
    # Browsers do not count list items that are not displayed.
    if state.tags[-1].display == Display.none:
        return

    bullet = state.li_counter[-1] if state.li_counter else "* "
    # Value can only used for numerical bullets.
    if "value" in tag and isinstance(bullet, int):
        with suppress(ValueError):
            bullet = int(tag["value"].strip())
            state.li_counter[-1] = bullet

    if isinstance(bullet, int):
        state.li_counter[-1] += 1
        state.tags[-1].list_bullet = f"{bullet}. "
    else:
        state.tags[-1].list_bullet = bullet

    state.tags[-1].write("")


def ul_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Handle the <ul> tag."""
    state.li_counter.append(get_bullet(state))


def ul_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </ul> tag."""
    state.li_counter.pop()


def ol_start_handler(state: HtmlDocumentState, tag: dict) -> None:
    """Handle the <ol> tag."""
    try:
        start = int(tag["start"])
    except (KeyError, ValueError):
        start = 1
    state.li_counter.append(start)


def ol_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </ol> tag."""
    state.li_counter.pop()
