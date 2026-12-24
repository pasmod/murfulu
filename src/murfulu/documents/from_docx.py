"""A Word file as a document of ours.

Read from the file's own XML, in order: paragraphs, headings, lists and
tables, and in them bold, italic, underline, strike, colours and which way a
run goes. What a page looks like beyond that — fonts, sizes, spacing — is the
screen's, which is drawn to look like the files we prepare.

**Nothing is dropped in silence.** What has no place in a document of ours —
a picture, a footnote, a text box — is named in :attr:`Read.lost`, and the
loader refuses the file. :mod:`.fidelity` then checks the text a second time,
by a way that shares no code with this one.
"""

from __future__ import annotations

import io
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from typing import Any

import docx
from docx.oxml.ns import qn

from murfulu.documents.look import DARK, HIGHLIGHTS
from murfulu.documents.numbering import Numbering, Point
from murfulu.documents.schema import Node, clean, text_node
from murfulu.documents.text import CONTROLS, LATIN, has_latin, has_persian

#: Wrappers that change nothing about the words in them. Tracked insertions
#: count as text; tracked deletions are not descended into, so they are gone,
#: as they are for a reader.
_OPEN = {
    qn(f"w:{name}")
    for name in (
        "hyperlink",
        "ins",
        "moveTo",
        "smartTag",
        "customXml",
        "sdt",
        "sdtContent",
        "fldSimple",
    )
}
#: What a tracked change took away, or moved to where it is read as well.
_GONE = {qn("w:del"), qn("w:moveFrom")}
_MATH = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
_LOST = {
    qn("w:drawing"): "a picture or a drawing",
    qn("w:pict"): "a picture or a drawing",
    qn("w:object"): "an embedded object",
    qn("w:footnoteReference"): "a footnote",
    qn("w:endnoteReference"): "an endnote",
    qn("w:sym"): "a symbol from a symbol font",
    f"{_MATH}oMath": "a formula",
    f"{_MATH}oMathPara": "a formula",
}
_CHARACTERS = {
    qn("w:tab"): "\t",
    qn("w:noBreakHyphen"): "\u2011",
    qn("w:softHyphen"): "\u00ad",
}
_HEADING = re.compile(r"heading (\d)", re.IGNORECASE)
#: What stands between paragraphs and between runs and says nothing.
_QUIET = {
    qn(f"w:{name}")
    for name in (
        "pPr",
        "tcPr",
        "sdtPr",
        "sdtEndPr",
        "customXmlPr",
        "smartTagPr",
        "sectPr",
        "bookmarkStart",
        "bookmarkEnd",
        "commentRangeStart",
        "commentRangeEnd",
        "moveFromRangeStart",
        "moveFromRangeEnd",
        "moveToRangeStart",
        "moveToRangeEnd",
        "permStart",
        "permEnd",
        "proofErr",
    )
}


@dataclass
class Read:
    """The document, and what the file held that it does not."""

    document: Node
    title: str
    lost: list[str] = field(default_factory=list)


def read(raw: bytes) -> Read:
    """Read a ``.docx`` file's bytes."""
    reader = _Reader(docx.Document(io.BytesIO(raw)))
    blocks = reader.blocks(reader.file.element.body)
    return Read(
        clean({"type": "doc", "content": blocks}),
        (reader.file.core_properties.title or "").strip(),
        reader.lost,
    )


def _on(properties: Any, name: str) -> bool:
    """Whether a yes-or-no property of a run is set."""
    if properties is None:
        return False
    found = properties.find(qn(f"w:{name}"))
    if found is None:
        return False
    return found.get(qn("w:val"), "true") not in ("0", "false", "none", "off")


def _value(properties: Any, name: str, attribute: str = "val") -> str:
    found = properties.find(qn(f"w:{name}")) if properties is not None else None
    return "" if found is None else (found.get(qn(f"w:{attribute}")) or "")


def _hex(value: str) -> str | None:
    return f"#{value.lower()}" if re.fullmatch(r"[0-9A-Fa-f]{6}", value) else None


class _Reader:
    def __init__(self, file: Any) -> None:
        self.file = file
        self.lost: list[str] = []
        self.numbering = Numbering(file)
        self.styles = {one.style_id: one.name for one in file.styles}

    # -- blocks --------------------------------------------------------------

    def blocks(self, parent: Any, *, inside: bool = False) -> list[Node]:
        """The blocks of the body or of a cell, points gathered into lists."""
        made: list[Node] = []
        points: list[tuple[Point, Node]] = []

        def settle() -> None:
            if points:
                made.extend(_lists(points))
            points.clear()

        for one in self._opened(parent):
            if one.tag == qn("w:p"):
                line, listed = self._line(one)
                if listed is not None:
                    points.append((listed, line))
                    continue
                settle()
                made.append(line)
            elif one.tag == qn("w:tbl"):
                settle()
                if inside:
                    self.lost.append("the shape of a table inside a table")
                    for cell in one.iter(qn("w:tc")):
                        made += self.blocks(cell, inside=True)
                else:
                    made.append(self._table(one))
            elif one.tag not in _QUIET:
                self._unread(one)
        settle()
        return made

    def _unread(self, one: Any) -> None:
        """Name a part of the file that has no place in a document of ours."""
        name = one.tag.rpartition("}")[2]
        self.lost.append(_LOST.get(one.tag, f"a part we cannot read ({name})"))

    def _opened(self, parent: Any) -> Iterator[Any]:
        for one in parent:
            if one.tag in _OPEN:
                yield from self._opened(one)
            elif one.tag in _GONE:
                continue
            else:
                yield one

    def _line(self, line: Any) -> tuple[Node, Point | None]:
        properties = line.find(qn("w:pPr"))
        style = self.styles.get(_value(properties, "pStyle"), "") or ""
        heading = _HEADING.match(style)
        level = 1 if style == "Title" else int(heading.group(1)) if heading else 0
        words = self._words(line, plain_look=bool(level))
        text = "".join(one.get("text", "") for one in words)

        attributes: dict[str, Any] = {}
        justified = _value(properties, "jc")
        align = {"center": "center", "both": "justify", "right": "end", "end": "end"}
        towards_end = justified in align and not (
            # In a left-to-right paragraph «right» is the end as well; a
            # Persian line without the bidi flag is one Word shows as such.
            justified == "right" and not _on(properties, "bidi") and has_persian(text)
        )
        if towards_end:
            attributes["align"] = align[justified]
        if _on(properties, "pageBreakBefore"):
            attributes["newPage"] = True
        first = text.lstrip()[:1]
        if (
            not _on(properties, "bidi")
            and has_persian(text)
            and has_latin(first)
            and not has_persian(first)
        ):
            # An English or Behnevis line with Persian words in it.
            attributes["dir"] = "ltr"
        if level:
            attributes["level"] = level
        made: Node = {
            "type": "heading" if level else "paragraph",
            "attrs": attributes,
            "content": words,
        }
        return made, None if level else self.numbering.point(properties)

    # -- the words of a line -------------------------------------------------

    def _words(self, line: Any, *, plain_look: bool) -> list[Node]:
        made: list[Node] = []
        for run in self._opened(line):
            if run.tag == qn("w:r"):
                made += self._run(run, plain_look=plain_look)
            elif run.tag not in _QUIET:
                self._unread(run)
        return made

    def _run(self, run: Any, *, plain_look: bool) -> list[Node]:
        marks = _marks(run.find(qn("w:rPr")), plain_look=plain_look)
        leftward = _on(run.find(qn("w:rPr")), "rtl")
        made: list[Node] = []
        for piece in run:
            if piece.tag == qn("w:t"):
                said = CONTROLS.sub("", piece.text or "")
                if said and leftward:
                    made.append(text_node(said, marks))
                elif said:
                    made += _latin(said, marks)
            elif piece.tag in _CHARACTERS:
                made.append(text_node(_CHARACTERS[piece.tag], marks))
            elif piece.tag in (qn("w:br"), qn("w:cr")):
                if piece.get(qn("w:type")) not in ("page", "column"):
                    made.append({"type": "hardBreak"})
            elif piece.tag in _LOST:
                self._unread(piece)
            elif piece.tag.endswith("}AlternateContent"):
                self.lost.append("a text box or a drawing")
        return made

    # -- tables --------------------------------------------------------------

    def _table(self, table: Any) -> Node:
        grid = [
            int(one.get(qn("w:w")) or 0)
            for one in table.findall(f"{qn('w:tblGrid')}/{qn('w:gridCol')}")
        ]
        rows: list[Node] = []
        #: The cell that reaches down into each column, for vertical merges.
        reaching: dict[int, Node] = {}
        for row in (one for one in self._opened(table) if one.tag == qn("w:tr")):
            head = _on(row.find(qn("w:trPr")), "tblHeader")
            cells: list[Node] = []
            column = 0
            for cell in (one for one in self._opened(row) if one.tag == qn("w:tc")):
                properties = cell.find(qn("w:tcPr"))
                span = int(_value(properties, "gridSpan") or 1)
                merged = (
                    properties.find(qn("w:vMerge")) if properties is not None else None
                )
                inside = self.blocks(cell, inside=True)
                if (
                    merged is not None
                    and merged.get(qn("w:val")) != "restart"
                    and column in reaching
                ):
                    above = reaching[column]
                    above["attrs"]["rowspan"] = above["attrs"].get("rowspan", 1) + 1
                    if any(one.get("content") for one in inside):
                        above["content"] += inside
                    column += span
                    continue
                made = self._cell(properties, inside, head=head, span=span)
                widths = [round(one / 15) for one in grid[column : column + span]]
                if len(widths) == span and all(widths):
                    made["attrs"]["colwidth"] = widths
                reaching.pop(column, None)
                if merged is not None:
                    reaching[column] = made
                cells.append(made)
                column += span
            if cells:
                rows.append({"type": "tableRow", "content": cells})
        single = len(rows) == 1 and len(rows[0]["content"]) == 1
        return {
            "type": "table",
            "attrs": {"box": True} if single else {},
            "content": rows,
        }

    def _cell(
        self, properties: Any, inside: list[Node], *, head: bool, span: int
    ) -> Node:
        attributes: dict[str, Any] = {"colspan": span}
        shade = _hex(_value(properties, "shd", "fill"))
        if shade and shade != "#ffffff":
            attributes["background"] = shade
        if head:
            inside = [_plain_look(one) for one in inside]
        return {
            "type": "tableHeader" if head else "tableCell",
            "attrs": attributes,
            "content": inside,
        }


def _plain_look(line: Node) -> Node:
    """A head cell's words without the look every head cell has."""
    words = []
    for one in line.get("content", []):
        marks = [
            mark
            for mark in one.get("marks", [])
            if mark["type"] != "bold" and mark.get("attrs", {}).get("color") != DARK
        ]
        words.append({**one, "marks": marks})
    return {**line, "content": words}


def _marks(properties: Any, *, plain_look: bool) -> list[Node]:
    if properties is None:
        return []
    marks: list[Node] = []
    if not plain_look and (_on(properties, "b") or _on(properties, "bCs")):
        marks.append({"type": "bold"})
    if _on(properties, "i") or _on(properties, "iCs"):
        marks.append({"type": "italic"})
    if _on(properties, "u"):
        marks.append({"type": "underline"})
    if _on(properties, "strike") or _on(properties, "dstrike"):
        marks.append({"type": "strike"})
    colour = _hex(_value(properties, "color"))
    if colour and colour != "#000000" and not (plain_look and colour == DARK):
        marks.append({"type": "textStyle", "attrs": {"color": colour}})
    behind = HIGHLIGHTS.get(_value(properties, "highlight")) or _hex(
        _value(properties, "shd", "fill")
    )
    if behind and behind != "#ffffff":
        marks.append({"type": "highlight", "attrs": {"color": behind}})
    return marks


def _latin(said: str, marks: list[Node]) -> list[Node]:
    """A run set left to right, marked where its letters would not say so."""
    core = said.strip()
    if not has_latin(core) or has_persian(core) or LATIN.fullmatch(core):
        return [text_node(said, marks)]
    start = said.index(core)
    pieces = [
        (said[:start], marks),
        (core, [*marks, {"type": "latin"}]),
        (said[start + len(core) :], marks),
    ]
    return [text_node(piece, with_marks) for piece, with_marks in pieces if piece]


def _lists(points: list[tuple[Point, Node]]) -> list[Node]:
    """Points with their depths and numbers, as lists inside lists."""
    made: list[Node] = []
    #: The open lists, outermost first, each with its last point.
    open_lists: list[tuple[Point, Node]] = []
    for point, line in points:
        while open_lists and open_lists[-1][0].depth > point.depth:
            open_lists.pop()
        if open_lists and open_lists[-1][0].depth == point.depth:
            last, there = open_lists.pop()
            goes_on = point.kind == "bulletList" or point.number == last.number + 1
            if point.kind == last.kind and goes_on:
                there["content"].append({"type": "listItem", "content": [line]})
                open_lists.append((point, there))
                continue
        fresh: Node = {
            "type": point.kind,
            "attrs": {"start": point.number} if point.kind == "orderedList" else {},
            "content": [{"type": "listItem", "content": [line]}],
        }
        if open_lists:
            open_lists[-1][1]["content"][-1]["content"].append(fresh)
        else:
            made.append(fresh)
        open_lists.append((point, fresh))
    return made
