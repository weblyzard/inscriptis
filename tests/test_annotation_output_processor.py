#!/usr/bin/env python

"""
Test the annotation output formatter.
"""

import pytest

from inscriptis import get_annotated_text
from inscriptis.annotation.output import AnnotationProcessor
from inscriptis.annotation.output.html import HtmlExtractor
from inscriptis.annotation.output.surface import SurfaceExtractor
from inscriptis.annotation.output.xml import XmlExtractor
from inscriptis.model.config import ParserConfig

EXAMPLE_OUTPUT = {
    "text": "Chur\n\nChur is the capital and largest town of "
    "the Swiss canton of the Grisons and lies in the "
    "Grisonian Rhine Valley.",
    "label": [[0, 4, "h1"], [0, 4, "heading"], [6, 10, "emphasis"]],
}


def test_abstract_class():
    processor = AnnotationProcessor()

    with pytest.raises(NotImplementedError):
        _ = processor(EXAMPLE_OUTPUT)


def test_surface_annotator():
    processor = SurfaceExtractor()
    result = processor(EXAMPLE_OUTPUT)

    # the old keys haven't been changed
    assert "text" in result
    assert "label" in result

    # and we have additional information on surface forms :)
    assert result["surface"] == [
        ("h1", "Chur"),
        ("heading", "Chur"),
        ("emphasis", "Chur"),
    ]


def test_xml_annotator():
    processor = XmlExtractor()
    result = processor(EXAMPLE_OUTPUT)

    # and we have additional information on surface forms :)
    assert result == (
        '<?xml version="1.0" encoding="UTF-8" ?>\n<content>\n'
        "<heading><h1>Chur</h1></heading>\n\n<emphasis>"
        "Chur</emphasis> is the capital and largest town "
        "of the Swiss canton of the Grisons and lies in "
        "the Grisonian Rhine Valley.\n</content>"
    )


def test_html_annotator():
    processor = HtmlExtractor()
    result = processor(EXAMPLE_OUTPUT)

    assert result.startswith("<html><head><style>")
    assert result.split("</style>")[1] == (
        "</head>"
        '<body><pre><span class="heading-label">heading'
        '</span><span class="heading">'
        '<span class="h1-label">h1</span><span class="h1">'
        "Chur</span></span></pre>\n"
        "<pre></pre>\n"
        '<pre><span class="emphasis-label">emphasis</span>'
        '<span class="emphasis">Chur</span> is the capital '
        "and largest town of the Swiss canton of the "
        "Grisons and lies in the Grisonian Rhine Valley."
        "</pre></body></html>"
    )


def test_trailing_tag_annotation():
    processor = XmlExtractor()
    result = processor({"text": "Ehre sei Gott!", "label": [[9, 14, "emphasis"]]})

    assert result == (
        '<?xml version="1.0" encoding="UTF-8" ?>\n<content>\nEhre sei <emphasis>Gott!</emphasis>\n</content>'
    )


def test_html_annotator_trailing_newlines():
    """Trailing text after the last annotation must reopen <pre> per newline."""
    processor = HtmlExtractor()
    result = processor({"text": "Hi\nthere\nend", "label": [[0, 2, "greeting"]]})
    body = result.split("</style>")[1]
    assert "</pre>\n</pre>" not in body
    assert body == (
        "</head><body><pre>"
        '<span class="greeting-label">greeting</span><span class="greeting">Hi</span>'
        "</pre>\n"
        "<pre>there</pre>\n"
        "<pre>end</pre></body></html>"
    )


def test_nested_annotations_in_document_order():
    """The elements of a table are listed after the table, although they are nested within it."""
    config = ParserConfig(annotation_rules={"table": ["table"], "th": ["heading"], "td": ["cell"], "b": ["bold"]})
    html = "<table><tr><th>A</th><td><b>B</b></td></tr></table>"
    annotated_text = get_annotated_text(html, config)

    assert XmlExtractor()(annotated_text) == (
        '<?xml version="1.0" encoding="UTF-8" ?>\n<content>\n'
        "<table><heading>A</heading>  <cell><bold>B</bold></cell>\n</table>\n</content>"
    )
    assert HtmlExtractor()(annotated_text).split("</style>")[1] == (
        "</head><body><pre>"
        '<span class="table-label">table</span><span class="table">'
        '<span class="heading-label">heading</span><span class="heading">A</span>  '
        '<span class="cell-label">cell</span><span class="cell">'
        '<span class="bold-label">bold</span><span class="bold">B</span></span>'
        "</pre>\n<pre></span></pre></body></html>"
    )
