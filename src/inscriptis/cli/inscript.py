#!/usr/bin/env python3
"""Inscriptis command line client."""

import argparse
import codecs
import re
import sys
from email.message import Message
from json import dumps, load
from pathlib import Path

import requests

from inscriptis import get_annotated_text, get_text
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.metadata import __copyright__, __license__, __version__
from inscriptis.model.config import DEFAULT_MAX_TABLE_OUTPUT_SIZE, ParserConfig

DEFAULT_ENCODING = "utf8"
DEFAULT_TIMEOUT = 5  # default timeout in seconds
DEFAULT_USER_AGENT = f"Inscriptis/{__version__} (+https://inscriptis.readthedocs.io/)"


# Charset declared in the HTML meta tag.
META_SNIFF_BYTES = 8192

RE_META_CHARSET = re.compile(
    rb"<meta\b[^>]*?\bcharset\s*=\s*[\"']?\s*([a-z0-9._-]+)",
    re.IGNORECASE,
)


def _valid_encoding(label):
    if not isinstance(label, str):
        return None

    try:
        return codecs.lookup(label.strip()).name
    except (LookupError, TypeError):
        return None


def _header_encoding(response):
    value = response.headers.get("Content-Type", "")

    if not isinstance(value, str) or not value.strip():
        return None

    msg = Message()
    msg["Content-Type"] = value

    return _valid_encoding(msg.get_param("charset"))


def _bom_encoding(content):
    # UTF-32 must be checked before UTF-16.
    if content.startswith((codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)):
        return "utf-32"
    if content.startswith(codecs.BOM_UTF8):
        return "utf-8-sig"
    if content.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return "utf-16"

    return None


def _meta_encoding(content):
    match = RE_META_CHARSET.search(content[:META_SNIFF_BYTES])
    if not match:
        return None

    encoding = _valid_encoding(match.group(1).decode("ascii"))

    # HTML meta declarations of UTF-16 are treated as UTF-8.
    if encoding and encoding.startswith("utf-16"):
        return "utf-8"

    return encoding


def decode_response(response: requests.Response) -> str:
    """Decode an HTTP response using header, BOM, meta or fallback encoding.

    Precedence:
    1. Explicit, valid HTTP Content-Type charset.
    2. Byte Order Mark.
    3. HTML meta charset.
    4. UTF-8.
    5. Requests' fallback encoding (normally ISO-8859-1).
    """
    content = response.content
    if not content:
        return ""

    # 1. Explicit HTTP charset takes precedence.
    if encoding := _header_encoding(response):
        return content.decode(encoding, errors="replace")

    # 2. BOM.
    if encoding := _bom_encoding(content):
        return content.decode(encoding, errors="replace")

    # 3. HTML meta charset.
    if encoding := _meta_encoding(content):
        return content.decode(encoding, errors="replace")

    # 4. UTF-8.
    try:
        return content.decode(DEFAULT_ENCODING)
    except UnicodeDecodeError:
        pass

    # 5. Requests' fallback encoding.
    encoding = _valid_encoding(response.encoding) or DEFAULT_ENCODING
    return content.decode(encoding, errors="replace")


def get_postprocessor(name):
    """Return the postprocessor (if available) for the given name.

    Args:
        name: the name of the postprocessor

    Returns:
        The matching postprocessing function

    """
    pp_class = name.capitalize() + "Extractor"
    mod = __import__("inscriptis.annotation.output." + name, fromlist=[pp_class])
    return getattr(mod, pp_class)()


def parse_command_line() -> argparse.Namespace:
    """Parse the command line arguments.

    Returns:
        The parsed command line arguments.

    """
    parser = argparse.ArgumentParser(description="Convert the given HTML document to text.")
    parser.add_argument(
        "input",
        nargs="?",
        default=None,
        help="Html input either from a file or a URL (default:stdin).",
    )
    parser.add_argument("-o", "--output", type=str, help="Output file (default:stdout).")
    parser.add_argument(
        "-e",
        "--encoding",
        type=str,
        help="Input encoding to use (default:utf-8 for files; detected server encoding for Web URLs).",
    )
    parser.add_argument(
        "-i",
        "--display-image-captions",
        action="store_true",
        default=False,
        help="Display image captions (default:false).",
    )
    parser.add_argument(
        "-d",
        "--deduplicate-image-captions",
        action="store_true",
        default=False,
        help="Deduplicate image captions (default:false).",
    )
    parser.add_argument(
        "-l",
        "--display-link-targets",
        action="store_true",
        default=False,
        help="Display link targets (default:false).",
    )
    parser.add_argument(
        "-a",
        "--display-anchor-urls",
        action="store_true",
        default=False,
        help="Display anchor URLs (default:false).",
    )
    parser.add_argument(
        "-r",
        "--annotation-rules",
        default=None,
        help="Path to an optional JSON file containing rules for annotating the retrieved text.",
    )
    parser.add_argument(
        "-p",
        "--postprocessor",
        type=get_postprocessor,
        default=lambda x: x,
        help="Optional component for postprocessing the result (html, surface, xml). ",
    )
    parser.add_argument(
        "--indentation",
        default="extended",
        help="How to handle indentation (extended or strict; default: extended).",
    )
    parser.add_argument(
        "--table-cell-separator",
        default="  ",
        help="Separator to use between table cells (default: three spaces).",
    )
    parser.add_argument(
        "--max-table-output-size",
        type=int,
        default=DEFAULT_MAX_TABLE_OUTPUT_SIZE,
        help=f"Maximum characters rendered per table (positive integer; default: {DEFAULT_MAX_TABLE_OUTPUT_SIZE}).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help=f"Request timeout in seconds (default: {DEFAULT_TIMEOUT}).",
    )
    parser.add_argument(
        "--user-agent",
        default=DEFAULT_USER_AGENT,
        help=f"User agent string (default: {DEFAULT_USER_AGENT}).",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="store_true",
        default=False,
        help="display version information",
    )

    # parse command line arguments
    args = parser.parse_args()
    if args.max_table_output_size < 1:
        parser.error("--max-table-output-size must be a positive integer")
    if args.version:
        print(f"Inscript HTML to text conversion (based on the inscriptis library version {__version__})")
        print("Copyright (C)", __copyright__)
        print("\nInscript comes with ABSOLUTELY NO WARRANTY.")
        print(f"This is free software and you are welcome to redistribute it under the terms of the {__license__}.")
        sys.exit(0)
    return args


def get_html_content(url: str, timeout: int, encoding: str = "", user_agent: str = DEFAULT_USER_AGENT) -> str:
    """Return the HTML content to convert.

    Args:
        url: URL to the HTML content, or None if the content is obtained from stdin.
        encoding: used encoding.
        timeout: timeout in seconds for retrieving the URL.
        user_agent: user agent to report to the Web server.

    Returns:
        The html_content or None, if no content could be extracted.

    """
    if not url:
        return sys.stdin.read()
    if (p := Path(url)).is_file():
        with p.open(encoding=encoding or DEFAULT_ENCODING, errors="ignore") as f:
            return f.read()
    elif url.startswith(("http://", "https://")):
        headers = {
            "User-Agent": user_agent,
        }
        req = requests.get(url, timeout=timeout, headers=headers)
        return req.content.decode(encoding, errors="ignore") if encoding else decode_response(req)
    return ""


def cli() -> None:
    """Run the inscript command line client."""
    args = parse_command_line()
    if not (html_content := get_html_content(args.input, args.timeout, args.encoding, args.user_agent)):
        print(f"ERROR: Cannot open input file '{args.input}'.")
        sys.exit(-1)

    if args.annotation_rules:
        try:
            with Path(args.annotation_rules).open(encoding=DEFAULT_ENCODING) as f:
                annotation_rules = load(f)
        except OSError:
            print(f"ERROR: Cannot open annotation rule file '{args.annotation_rules}'.")
            sys.exit(-1)
    else:
        annotation_rules = None

    css_profile = CSS_PROFILES["relaxed"] if args.indentation == "extended" else CSS_PROFILES["strict"]
    config = ParserConfig(
        css=css_profile,
        display_images=args.display_image_captions,
        deduplicate_captions=args.deduplicate_image_captions,
        display_links=args.display_link_targets,
        display_anchors=args.display_anchor_urls,
        annotation_rules=annotation_rules,
        table_cell_separator=args.table_cell_separator,
        max_table_output_size=args.max_table_output_size,
    )
    if not annotation_rules:
        output = get_text(html_content, config)
    else:
        output = args.postprocessor(get_annotated_text(html_content, config))
        if not getattr(args.postprocessor, "verbatim", False):
            output = dumps(output)

    if args.output:
        with Path(args.output).open("w", encoding=DEFAULT_ENCODING) as f:
            f.write(output)
    else:
        print(output)
