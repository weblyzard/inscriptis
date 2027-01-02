#!/usr/bin/env python

"""Classes used for rendering (parts) of the canvas.

Every parsed :class:`~inscriptis.model.html_element.HtmlElement` writes its
textual content to the canvas which is managed by the following three classes:

  - :class:`Canvas` provides the drawing board on which the HTML page is
    serialized and annotations are recorded.
  - :class:`~inscriptis.model.canvas.block.Block` contains the current line to
    which text is written.
  - :class:`~inscriptis.model.canvas.prefix.Prefix` handles indentation
    and bullets that prefix a line.
"""

from inscriptis.annotation import Annotation
from inscriptis.html_properties import Display, WhiteSpace
from inscriptis.model.canvas.block import Block
from inscriptis.model.canvas.prefix import Prefix
from inscriptis.model.html_element import HtmlElement

MAX_RENDERED_MARGIN = 1_000_000


class MarginOutputLimitError(ValueError):
    """Raised when rendered block margins exceed the output limit."""


class Canvas:
    r"""The text Canvas on which Inscriptis writes the HTML page.

    Attributes:
        margin: the current margin to the previous block (this is required to
            ensure that the `margin_after` and `margin_before` constraints of
            HTML block elements are met).
        current_block: A :class:`~inscriptis.model.canvas.block.Block` which
            merges the input text into a block (i.e., line).
        blocks: a list of strings containing the completed blocks (i.e.,
            text lines). Each block spawns at least one line.
        annotations: the list of recorded
            :class:`~inscriptis.annotation.Annotation`\s.
        _open_annotations: a map of open tags that contain annotations.

    """

    __slots__ = (
        "_open_annotations",
        "_rendered_margin",
        "annotations",
        "blocks",
        "current_block",
        "margin",
    )

    def __init__(self):
        self.margin = 1000  # margin to the previous block
        self._rendered_margin = 0
        self.current_block = Block(0, Prefix())
        self.blocks: list[str] | tuple[str, ...] = []
        self.annotations = []
        self._open_annotations = {}

    def open_tag(self, tag: HtmlElement) -> None:
        """Register that a tag is opened.

        Args:
            tag: the tag to open.

        """
        if tag.annotation:
            self.open_annotation(tag)

        if tag.display == Display.block:
            self.open_block(tag)

    def open_annotation(self, tag: HtmlElement) -> None:
        """Register an annotated tag before writing its content."""
        self._open_annotations.setdefault(tag, self.current_block.idx)

    def open_block(self, tag: HtmlElement) -> None:
        """Open an HTML block element."""
        # write missing bullets, if no content has been written
        if not self.flush_inline() and tag.list_bullet:
            self.write_unconsumed_bullet()
        self.current_block.prefix.register_prefix(tag.padding_inline, tag.list_bullet)
        self.write_block_margin(tag)

    def write_block_margin(self, tag: HtmlElement) -> None:
        """Write the top margin of the given HTML block element."""
        required_margin = max(tag.previous_margin_after, tag.margin_before)
        if required_margin > self.margin:
            self._write_margin(required_margin)

    def write_unconsumed_bullet(self) -> None:
        """Write unconsumed bullets to the blocks list."""
        bullet = self.current_block.prefix.unconsumed_bullet
        if bullet:
            self.blocks.append(bullet)
            self.current_block.idx += len(bullet)
            self.current_block = self.current_block.new_block()
            self.margin = 0

    def write(self, tag: HtmlElement, text: str, whitespace: WhiteSpace | None = None) -> None:
        """Write the given text to the current block."""
        whitespace = whitespace or tag.whitespace or WhiteSpace.normal
        if whitespace != WhiteSpace.pre_line:
            self.current_block.merge(text, whitespace)
            return

        # WhiteSpace.pre_line handling
        first_line, *lines = text.split("\n")
        self.current_block.merge(first_line, WhiteSpace.normal)
        for line in lines:
            self.write_newline()
            self.current_block.merge(line, WhiteSpace.normal)

    def close_tag(self, tag: HtmlElement) -> None:
        """Register that the given tag tag is closed.

        Args:
            tag: the tag to close.

        """
        if tag.display == Display.block:
            # write missing bullets, if no content has been written so far.
            if not self.flush_inline() and tag.list_bullet:
                self.write_unconsumed_bullet()
            self.current_block.prefix.remove_last_prefix()
            self.close_block(tag)

        if tag in self._open_annotations:
            start_idx = self._open_annotations.pop(tag)
            # do not record annotations with no content
            if start_idx == self.current_block.idx:
                return

            for annotation in tag.annotation:
                self.annotations.append(Annotation(start_idx, self.current_block.idx, annotation))

    def close_block(self, tag: HtmlElement) -> None:
        """Close the given HtmlElement by writing its bottom margin.

        Args:
            tag: the HTML Block element to close

        """
        if tag.margin_after > self.margin:
            self._write_margin(tag.margin_after)

    def _write_margin(self, required_margin: int) -> None:
        """Ensure that the required_margin is met by appending newlines.

        Args:
            required_margin: the required margin to the previous block.

        Raises:
            MarginOutputLimitError: if the rendered block margins exceed the
                output limit of {MAX_RENDERED_MARGIN} characters.
        """
        newlines = required_margin - self.margin
        new_rendered_margin = self._rendered_margin + newlines
        if new_rendered_margin > MAX_RENDERED_MARGIN:
            msg = f"Rendered block margins exceed the {MAX_RENDERED_MARGIN}-character limit."
            raise MarginOutputLimitError(msg)

        self.blocks.append("\n" * (newlines - 1))
        self.current_block.idx += newlines
        self._rendered_margin = new_rendered_margin
        self.margin = required_margin

    def write_newline(self) -> None:
        if not self.flush_inline():
            self.blocks.append("")
            self.current_block = self.current_block.new_block()

    def get_text(self) -> str:
        """Provide a text representation of the Canvas."""
        self.flush_inline()
        return "\n".join(self.blocks)

    def flush_inline(self) -> bool:
        """Attempt to flush the content in self.current_block into a new block.

        Notes:
            - If self.current_block does not contain any content (or only
              whitespaces) no changes are made.
            - Otherwise the content of current_block is added to blocks and a
              new current_block is initialized.

        Returns:
            True if the attempt was successful, False otherwise.

        """
        end_idx = self.current_block.idx
        if content := self.current_block.content:
            if self.annotations and self.current_block.idx < end_idx:
                # trailing whitespace has been removed from the block
                self._trim_annotations(self.current_block.idx)
            self.blocks.append(content)
            self.current_block = self.current_block.new_block()
            self.margin = 0
            return True

        return False

    def _trim_annotations(self, end_idx: int) -> None:
        """Ensure that no annotation extends beyond the given end index.

        Trailing whitespace is removed from a block once it is flushed. This
        method adjusts annotations that cover the removed whitespace, so that
        they do not refer to the line break of the next block (or point
        beyond the end of the text).

        Args:
            end_idx: the end index of the current block.

        """
        # trim all annotations that are effected by the removed whitespace
        pos = len(self.annotations)
        while pos and self.annotations[pos - 1].end > end_idx:
            pos -= 1

        self.annotations[pos:] = [a._replace(end=end_idx) for a in self.annotations[pos:] if a.start < end_idx]

    @property
    def left_margin(self) -> int:
        """Return the length of the current line's left margin."""
        return self.current_block.prefix.current_padding
