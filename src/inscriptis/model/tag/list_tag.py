"""Handle the <li>, <ol>, <ul> tags."""

import re

from inscriptis.model.html_document_state import HtmlDocumentState

UL_COUNTER = ("* ", "+ ", "o ", "- ")
UL_COUNTER_LEN = len(UL_COUNTER)

# HTML "valid integer" for the <ol start> and <li value> attributes. ASCII only,
# since str.isdigit() also accepts characters such as "²" that int() rejects,
# and bounded, so untrusted input cannot produce huge bullets or exceed
# Python's integer string conversion limit.
_LIST_NUMBER = re.compile(r"\s*([+-]?[0-9]{1,9})\s*", re.ASCII)


def parse_list_number(value: str | None) -> int | None:
    """Return the integer in a list attribute, or None if it is not valid."""
    if value is None:
        return None
    match = _LIST_NUMBER.fullmatch(value)
    return int(match.group(1)) if match else None


def get_bullet(state: HtmlDocumentState) -> str:
    """Return the bullet that correspond to the given index."""
    return UL_COUNTER[len(state.li_counter) % UL_COUNTER_LEN]


def li_start_handler(state: HtmlDocumentState, tag: dict) -> None:
    """Handle the <li> tag."""
    bullet = state.li_counter[-1] if state.li_counter else "* "
    # Value can only used for numerical bullets.
    value = parse_list_number(tag.get("value"))
    if value is not None and isinstance(bullet, int):
        bullet = value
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
    start = parse_list_number(tag.get("start"))
    state.li_counter.append(1 if start is None else start)


def ol_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </ol> tag."""
    state.li_counter.pop()
