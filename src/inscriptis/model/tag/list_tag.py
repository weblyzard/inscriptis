"""Handle the <li>, <ol>, <ul> tags."""

from contextlib import suppress

from inscriptis.model.html_document_state import HtmlDocumentState

UL_COUNTER = ("* ", "+ ", "o ", "- ")
UL_COUNTER_LEN = len(UL_COUNTER)


def get_bullet(state: HtmlDocumentState) -> str:
    """Return the bullet that correspond to the given index."""
    return UL_COUNTER[len(state.li_counter) % UL_COUNTER_LEN]


def _starting_value(state: HtmlDocumentState, tag: dict) -> int:
    """Return the starting value of an ordered list.

    The starting value is the value of the list's first item. Per the HTML
    specification it is the value of the `start` attribute if that attribute is
    present and valid, the number of list items if the list is reversed, and 1
    otherwise.

    Args:
        state: the current document state.
        tag: the attributes of the `ol` tag.

    Returns:
        The starting value of the list.

    """
    try:
        return int(tag["start"])
    except (KeyError, ValueError):
        if "reversed" in tag and state.current_element is not None:
            return sum(1 for child in state.current_element if child.tag == "li")
        return 1


def li_start_handler(state: HtmlDocumentState, tag: dict) -> None:
    """Handle the <li> tag."""
    bullet = state.li_counter[-1] if state.li_counter else "* "
    # Value can only used for numerical bullets.
    if "value" in tag and isinstance(bullet, int):
        with suppress(ValueError):
            bullet = int(tag["value"].strip())
            state.li_counter[-1] = bullet

    if isinstance(bullet, int):
        # a reversed list numbers its items in descending order
        if state.li_reversed[-1]:
            state.li_counter[-1] -= 1
        else:
            state.li_counter[-1] += 1
        state.tags[-1].list_bullet = f"{bullet}. "
    else:
        state.tags[-1].list_bullet = bullet

    state.tags[-1].write("")


def ul_start_handler(state: HtmlDocumentState, _: dict) -> None:
    """Handle the <ul> tag."""
    state.li_counter.append(get_bullet(state))
    state.li_reversed.append(False)


def ul_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </ul> tag."""
    state.li_counter.pop()
    state.li_reversed.pop()


def ol_start_handler(state: HtmlDocumentState, tag: dict) -> None:
    """Handle the <ol> tag."""
    state.li_counter.append(_starting_value(state, tag))
    state.li_reversed.append("reversed" in tag)


def ol_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </ol> tag."""
    state.li_counter.pop()
    state.li_reversed.pop()
