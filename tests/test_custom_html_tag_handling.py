"""Test the custom HTML tag handling."""

from lxml.html import fromstring

from inscriptis import Inscriptis
from inscriptis.css_profiles import CSS_PROFILES
from inscriptis.html_properties import Display
from inscriptis.model.config import ParserConfig
from inscriptis.model.html_document_state import HtmlDocumentState
from inscriptis.model.tag import CustomHtmlTagHandlerMapping


def test_custom_html_handler():
    def my_handle_start_b(state: HtmlDocumentState, _):
        """Handle the opening <b> tag."""
        state.tags[-1].write("**")

    def my_handle_end_b(state: HtmlDocumentState):
        """Handle the closing </b> tag."""
        state.tags[-1].write("**")

    custom_mapping = CustomHtmlTagHandlerMapping(
        start_tag_mapping={"b": my_handle_start_b},
        end_tag_mapping={"b": my_handle_end_b},
    )

    html_tree = fromstring("Welcome to <b>Chur</b>")
    inscriptis = Inscriptis(html_tree, ParserConfig(custom_html_tag_handler_mapping=custom_mapping))

    # custom HTML Handler
    assert inscriptis.get_text().strip() == "Welcome to **Chur**"
    # standard HTML handler
    assert Inscriptis(html_tree).get_text().strip() == "Welcome to Chur"


def test_hidden_elements_do_not_run_custom_handlers():
    calls = []

    def start(state: HtmlDocumentState, _):
        calls.append("start")

    def end(state: HtmlDocumentState):
        calls.append("end")

    mapping = CustomHtmlTagHandlerMapping(start_tag_mapping={"b": start}, end_tag_mapping={"b": end})
    html_tree = fromstring("<body>a<b hidden>X</b>b</body>")
    config = ParserConfig(css=CSS_PROFILES["strict"], custom_html_tag_handler_mapping=mapping)
    assert Inscriptis(html_tree, config).get_text() == "ab"
    assert calls == []


def test_handler_hiding_element_still_runs_matching_end_handler():
    calls = []

    def start(state: HtmlDocumentState, _):
        calls.append("start")
        state.tags[-1].display = Display.none

    def end(state: HtmlDocumentState):
        calls.append("end")

    mapping = CustomHtmlTagHandlerMapping(start_tag_mapping={"b": start}, end_tag_mapping={"b": end})
    html_tree = fromstring("<body>a<b>X<!-- -->Y<br>Z</b>b</body>")
    config = ParserConfig(css=CSS_PROFILES["strict"], custom_html_tag_handler_mapping=mapping)
    assert Inscriptis(html_tree, config).get_text() == "ab"
    assert calls == ["start", "end"]


def test_custom_anchor_start_with_default_end():
    def start(state: HtmlDocumentState, _):
        state.tags[-1].write("custom ")

    mapping = CustomHtmlTagHandlerMapping(start_tag_mapping={"a": start}, end_tag_mapping={})
    config = ParserConfig(css=CSS_PROFILES["strict"], display_links=True, custom_html_tag_handler_mapping=mapping)
    assert Inscriptis(fromstring('<a href="target">text</a>'), config).get_text() == "custom text"
