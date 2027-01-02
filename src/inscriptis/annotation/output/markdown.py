"""Markdown-style Annotation Processor."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, Any

from inscriptis.annotation.output import AnnotationProcessor

if TYPE_CHECKING:
    from collections.abc import Mapping

DEFAULT_MARKDOWN_MAPPING: dict[str, tuple[str, str]] = {"strong": ("*", "*"), "bold": ("*", "*"), "b": ("*", "*")}


def _trim_span(text: str, start: int, end: int) -> tuple[int, int] | None:
    """Return ``(start, end)`` stripped of outer whitespace, or ``None`` if empty."""
    left, right = start, end
    while left < right and text[left].isspace():
        left += 1
    while right > left and text[right - 1].isspace():
        right -= 1
    return (left, right) if left < right else None


class MarkdownExtractor(AnnotationProcessor):
    """Wrap annotated spans with Markdown-style delimiters (``strong``/``bold``/``b`` -> ``*...*`` by default)."""

    verbatim = True

    def __init__(self, mapping: Mapping[str, tuple[str, str]] | None = None):
        self.mapping: dict[str, tuple[str, str]] = dict(DEFAULT_MARKDOWN_MAPPING) if mapping is None else dict(mapping)

    def _collect_tags(self, text: str, labels: list[Any]) -> dict[int, list[str]]:
        spans: list[tuple[int, int, tuple[str, str]]] = []
        accepted: dict[tuple[str, str], list[tuple[int, int]]] = defaultdict(list)
        for start, end, label in reversed(labels):
            delimiters = self.mapping.get(label)
            if not delimiters or (trimmed := _trim_span(text, start, end)) is None:
                continue
            left, right = trimmed
            existing = accepted[delimiters]
            if any(ps <= left and right <= pe for ps, pe in existing):
                continue
            existing[:] = [(ps, pe) for ps, pe in existing if not (left <= ps and pe <= right)]
            existing.append((left, right))
            spans.append((left, right, delimiters))

        tag_dict: dict[int, list[str]] = defaultdict(list)
        for left, right, delimiters in spans:
            if (left, right) in accepted[delimiters]:
                tag_dict[left].append(delimiters[0])
                tag_dict[right].insert(0, delimiters[1])
        return tag_dict

    def __call__(self, annotated_text: dict[str, Any]) -> str:
        """Format the annotated text with configured delimiters.

        Args:
            annotated_text: dictionary with extracted ``text`` and ``label``.

        Returns:
            Text with matching annotation spans wrapped in delimiters.

        """
        text: str = annotated_text.get("text", "")
        labels = annotated_text.get("label", [])
        if not text or not labels or not self.mapping:
            return text

        parts: list[str] = []
        current_idx = 0
        for idx, tags in sorted(self._collect_tags(text, labels).items()):
            parts.append(text[current_idx:idx])
            parts.extend(tags)
            current_idx = idx
        parts.append(text[current_idx:])
        return "".join(parts)
