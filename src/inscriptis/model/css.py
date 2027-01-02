"""Implement basic CSS support for inscriptis.

- The :class:`~inscriptis.model.html_element.HtmlElement` class
  encapsulates all CSS properties of a single HTML element.
- :class:`CssParse` parses CSS specifications and translates them into the
  corresponding HtmlElements used by Inscriptis for rendering HTML pages.
"""

from contextlib import suppress
from re import compile as re_compile

from inscriptis.html_properties import (
    Display,
    HorizontalAlignment,
    VerticalAlignment,
    WhiteSpace,
)
from inscriptis.model.html_element import HtmlElement

# upper limit for length specifications to prevent
# unbound memory allocation by malformed HTML.
MAX_EM_LEN = 100000
MAX_CSS_LEN = 150

# The CSS length units that are supported by Inscriptis
# and their approximate conversion factors.
CSS_UNIT_TO_EM = {
    "px": 1 / 8,
    "pt": 96 / 72 / 8,
    "pc": 16 / 8,
    "in": 96 / 8,
    "cm": 96 / 2.54 / 8,
    "mm": 96 / 25.4 / 8,
    "q": 96 / 101.6 / 8,
    "em": 1,
    "rem": 1,
    "ex": 0.5,
}

# CSS display values that generate block-level boxes.
BLOCK_LEVEL_DISPLAY_VALUES = frozenset(("block", "flex", "grid", "table", "list-item", "flow-root"))


class CssParse:
    """Parse CSS specifications and applies them to HtmlElements.

    The attribute `display: none`, for instance, is translated to
    :attr:`HtmlElement.display=Display.none`.
    """

    # used to separate value and unit from each other
    RE_UNIT = re_compile(
        r"[ \t]*"
        r"(-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+))"
        r"(" + "|".join(CSS_UNIT_TO_EM.keys()) + r")"
        r"[ \t]*"
    )

    @staticmethod
    def attr_style(style_attribute: str, html_element: HtmlElement):
        """Apply the provided style attributes to the given HtmlElement.

        Args:
          style_attribute: The attribute value of the given style sheet.
                           Example: display: none
          html_element: The HtmlElement to which the given style is applied.

        """
        for style_directive in style_attribute.lower().split(";"):
            if ":" not in style_directive:
                continue
            key, value = (s.strip() for s in style_directive.split(":", 1))
            value = value.partition("!")[0].rstrip()

            try:
                apply_style = getattr(CssParse, "attr_" + key.replace("-webkit-", "").replace("-", "_"))
                apply_style(value, html_element)
            except AttributeError:
                pass

    @staticmethod
    def _get_em(length: str) -> int:
        """Convert length specifications into em.

        This function takes a length specification (e.g., 2em, 2px, etc.) and
        transforms it into em.

        Args:
          length: the length specification.

        Returns:
            the length in em.

        """
        if len(length) > MAX_CSS_LEN:
            return 0
        if _m := CssParse.RE_UNIT.fullmatch(length.lower()):
            value = float(_m.group(1))
            unit = _m.group(2)
            value *= CSS_UNIT_TO_EM[unit]
            return min(round(value), MAX_EM_LEN)
        return 0

    # ------------------------------------------------------------------------
    # css styles
    # ------------------------------------------------------------------------

    @staticmethod
    def attr_display(value: str, html_element: HtmlElement):
        """Apply the given display value."""
        if html_element.display == Display.none:
            return

        # the first keyword determines the outer display type (e.g., `flex` is
        # short for `block flex`, while `inline-flex` is `inline flex`).
        if value.split(" ", 1)[0] in BLOCK_LEVEL_DISPLAY_VALUES:
            html_element.display = Display.block
        elif value == "none":
            html_element.display = Display.none
        else:
            html_element.display = Display.inline

    @staticmethod
    def attr_white_space(value: str, html_element: HtmlElement):
        """Apply the given white-space value."""
        if value in ("normal", "nowrap"):
            html_element.whitespace = WhiteSpace.normal
        elif value in ("pre", "pre-wrap", "break-spaces"):
            html_element.whitespace = WhiteSpace.pre
        elif value == "pre-line":
            html_element.whitespace = WhiteSpace.pre_line

    @staticmethod
    def attr_margin(value: str, html_element: HtmlElement):
        """Apply the top and bottom margin of the `margin` shorthand.

        The shorthand lists one to four lengths. The first one is the top
        margin and, with up to two lengths, also the bottom margin. With three
        or four lengths the third one is the bottom margin.
        """
        lengths = value.split()
        if not lengths or len(lengths) > 4 or "(" in value:
            return
        html_element.margin_before = CssParse._get_em(lengths[0])
        html_element.margin_after = CssParse._get_em(lengths[2] if len(lengths) > 2 else lengths[0])

    @staticmethod
    def attr_margin_top(value: str, html_element: HtmlElement):
        """Apply the given top margin."""
        html_element.margin_before = CssParse._get_em(value)

    @staticmethod
    def attr_margin_bottom(value: str, html_element: HtmlElement):
        """Apply the provided bottom margin."""
        html_element.margin_after = CssParse._get_em(value)

    @staticmethod
    def attr_padding(value: str, html_element: HtmlElement):
        """Apply the left padding of the `padding` shorthand.

        The shorthand lists one to four lengths. A single one applies to all
        sides, with two or three of them the second one is the left padding,
        and with four it is the last one.
        """
        if "(" in value:
            return

        lengths = value.split(maxsplit=4)
        match len(lengths):
            case 1 | 4:
                left = lengths[-1]
            case 2 | 3:
                left = lengths[1]
            case _:
                return

        html_element.padding_inline = CssParse._get_em(left)

    @staticmethod
    def attr_padding_left(value: str, html_element: HtmlElement):
        """Apply the given left padding_inline."""
        html_element.padding_inline = CssParse._get_em(value)

    @staticmethod
    def attr_horizontal_align(value: str, html_element: HtmlElement):
        """Apply the provided horizontal alignment."""
        with suppress(KeyError):
            html_element.align = HorizontalAlignment[value.strip().lower()]

    @staticmethod
    def attr_vertical_align(value: str, html_element: HtmlElement):
        """Apply the given vertical alignment."""
        with suppress(KeyError):
            html_element.valign = VerticalAlignment[value.strip().lower()]

    @staticmethod
    def attr_hidden(value: str, html_element: HtmlElement):
        """Hide the element, as the HTML `hidden` attribute does."""
        html_element.display = Display.none

    # register aliases
    attr_margin_before = attr_margin_top
    attr_margin_after = attr_margin_bottom
    attr_padding_start = attr_padding_left
