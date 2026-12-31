#!/usr/bin/env python3
"""Standard CSS profiles shipped with inscriptis.

CSS profiles are used together with
:class:`inscriptis.model.config.ParserConfig` to customize
the HTML to text conversion.
"""

from inscriptis.html_properties import Display, WhiteSpace
from inscriptis.model.html_element import HtmlElement

#: A CSS profile that corresponds to the defaults used by the Firefox Browser
STRICT_CSS_PROFILE = {
    "body": HtmlElement(display=Display.inline, whitespace=WhiteSpace.normal),
    "head": HtmlElement(display=Display.none),
    "link": HtmlElement(display=Display.none),
    "meta": HtmlElement(display=Display.none),
    "script": HtmlElement(display=Display.none),
    "title": HtmlElement(display=Display.none),
    "style": HtmlElement(display=Display.none),
    "template": HtmlElement(display=Display.none),
    "datalist": HtmlElement(display=Display.none),
    "rp": HtmlElement(display=Display.none),
    "noframes": HtmlElement(display=Display.none),
    # browsers only show the content of these if they cannot play media
    "audio": HtmlElement(display=Display.none),
    "video": HtmlElement(display=Display.none),
    # fallback content for browsers that do not support the element
    "canvas": HtmlElement(display=Display.none),
    "iframe": HtmlElement(display=Display.none),
    "meter": HtmlElement(display=Display.none),
    "noembed": HtmlElement(display=Display.none),
    "progress": HtmlElement(display=Display.none),
    # the source of a MathML formula, e.g. in LaTeX
    "annotation": HtmlElement(display=Display.none),
    "annotation-xml": HtmlElement(display=Display.none),
    "p": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "figure": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "h1": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "h2": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "h3": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "h4": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "h5": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "h6": HtmlElement(display=Display.block, margin_before=1, margin_after=1),
    "ul": HtmlElement(display=Display.block, margin_before=0, margin_after=0, padding_inline=4),
    "ol": HtmlElement(display=Display.block, margin_before=0, margin_after=0, padding_inline=4),
    "li": HtmlElement(display=Display.block),
    "address": HtmlElement(display=Display.block),
    "article": HtmlElement(display=Display.block),
    "aside": HtmlElement(display=Display.block),
    "div": HtmlElement(display=Display.block),
    "footer": HtmlElement(display=Display.block),
    "header": HtmlElement(display=Display.block),
    "hgroup": HtmlElement(display=Display.block),
    "layer": HtmlElement(display=Display.block),
    "main": HtmlElement(display=Display.block),
    "nav": HtmlElement(display=Display.block),
    "figcaption": HtmlElement(display=Display.block),
    "blockquote": HtmlElement(display=Display.block),
    "section": HtmlElement(display=Display.block),
    "search": HtmlElement(display=Display.block),
    "form": HtmlElement(display=Display.block),
    "fieldset": HtmlElement(display=Display.block),
    "legend": HtmlElement(display=Display.block),
    "details": HtmlElement(display=Display.block),
    "dialog": HtmlElement(display=Display.block),
    "summary": HtmlElement(display=Display.block),
    "center": HtmlElement(display=Display.block),
    "dl": HtmlElement(display=Display.block),
    "dt": HtmlElement(display=Display.block),
    "dd": HtmlElement(display=Display.block),
    "menu": HtmlElement(display=Display.block),
    "dir": HtmlElement(display=Display.block),
    "hr": HtmlElement(display=Display.block),
    # browsers put every option of a select box on its own line
    "optgroup": HtmlElement(display=Display.block),
    "option": HtmlElement(display=Display.block),
    "q": HtmlElement(prefix='"', suffix='"'),
    # Handling of <pre>
    "pre": HtmlElement(display=Display.block, whitespace=WhiteSpace.pre),
    "xmp": HtmlElement(display=Display.block, whitespace=WhiteSpace.pre),
    "listing": HtmlElement(display=Display.block, whitespace=WhiteSpace.pre),
    "plaintext": HtmlElement(display=Display.block, whitespace=WhiteSpace.pre),
}

#: A relaxed CSS profile optimized for content extraction and text analytics.
RELAXED_CSS_PROFILE = STRICT_CSS_PROFILE.copy()
RELAXED_CSS_PROFILE["div"] = HtmlElement(display=Display.block, padding_inline=2)
RELAXED_CSS_PROFILE["span"] = HtmlElement(display=Display.inline, prefix=" ", suffix=" ", limit_whitespace_affixes=True)


CSS_PROFILES = {"strict": STRICT_CSS_PROFILE, "relaxed": RELAXED_CSS_PROFILE}
