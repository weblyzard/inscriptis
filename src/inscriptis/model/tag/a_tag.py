"""Handle the <a> tag."""

from inscriptis.model.html_document_state import HtmlDocumentState


def a_start_handler(state: HtmlDocumentState, attrs: dict) -> None:
    """Handle the <a> tag."""
    link_target = ""
    if state.config.display_links:
        link_target = attrs.get("href", "")
    if state.config.display_anchors:
        link_target = link_target or attrs.get("name", "")
    state.link_targets.append(link_target)

    if link_target:
        state.tags[-1].write("[")


def a_end_handler(state: HtmlDocumentState) -> None:
    """Handle the </a> tag."""
    # A custom start handler may not add a target.
    if state.link_targets and (link_target := state.link_targets.pop()):
        state.tags[-1].write(f"]({link_target})")
