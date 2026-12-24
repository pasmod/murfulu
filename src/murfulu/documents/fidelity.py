"""The proof that a Word file arrived whole.

**It shares no code with the importer.** It opens the file as a zip, walks the
XML with the standard library and lists every paragraph and every cell with
its text; then it lists the same out of the document we made, and the two must
be the same list in the same order. A run the importer skipped, a cell it
misread or two paragraphs it swapped all show here, whatever the reason.

The one difference allowed is the invisible direction marks, which the
importer takes out on purpose (:data:`murfulu.documents.text.CONTROLS`), and
they are counted.
"""

from __future__ import annotations

import io
import re
import zipfile
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field

# The file is one of our own, handed over on the command line, and Python's
# parser has refused entity bombs since expat 2.4.
from xml.etree import ElementTree

from murfulu.documents.schema import Node
from murfulu.documents.text import CONTROLS, places

_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_SPACES = re.compile(r"\s+")

#: Parts of a file that hold text the reader sees and the body does not have.
_BESIDE = re.compile(r"word/(header|footer|footnotes|endnotes|comments)\d*\.xml")


@dataclass
class Report:
    """What was compared, and every difference found."""

    counts: Counter[str] = field(default_factory=Counter)
    differences: list[str] = field(default_factory=list)
    #: Text outside the body — a footer, a comment — that is not carried over.
    beside: list[str] = field(default_factory=list)
    #: Invisible direction marks left out on purpose.
    controls: int = 0

    @property
    def whole(self) -> bool:
        """Whether every paragraph and cell of the file is in the document."""
        return not self.differences


#: Where a text stands (table, row, column; zeros outside) and what it says.
_Line = tuple[tuple[int, int, int], str]


def _said(paragraph: ElementTree.Element) -> str:
    """The text of one paragraph as a reader sees it, tracked deletions out."""
    pieces: list[str] = []

    def walk(element: ElementTree.Element) -> None:
        for one in element:
            name = one.tag.removeprefix(_W)
            if name in ("del", "moveFrom", "pPr", "rPr", "instrText"):
                continue
            # The letters of a formula or a drawing are a `t` as well, in a
            # namespace of their own, and count as text that must have arrived.
            if name == "t" or name.endswith("}t"):
                pieces.append(one.text or "")
            elif name == "tab":
                pieces.append("\t")
            elif name == "cr" or (
                name == "br" and one.get(f"{_W}type") not in ("page", "column")
            ):
                pieces.append("\n")
            elif name == "noBreakHyphen":
                pieces.append("\u2011")
            elif name == "softHyphen":
                pieces.append("\u00ad")
            else:
                walk(one)

    walk(paragraph)
    return "".join(pieces)


def _file_lines(body: ElementTree.Element) -> Iterator[_Line]:
    tables = 0

    def children(
        element: ElementTree.Element, wanted: str
    ) -> Iterator[ElementTree.Element]:
        for one in element:
            if one.tag == _W + wanted or (wanted == "*" and one.tag in _BLOCKS):
                yield one
            elif one.tag in _THROUGH:
                yield from children(one, wanted)

    for block in children(body, "*"):
        if block.tag == f"{_W}p":
            yield (0, 0, 0), _said(block)
            continue
        tables += 1
        for row_at, row in enumerate(children(block, "tr"), start=1):
            for column, cell in enumerate(children(row, "tc"), start=1):
                for line in cell.iter(f"{_W}p"):
                    yield (tables, row_at, column), _said(line)


_BLOCKS = {f"{_W}p", f"{_W}tbl"}
_THROUGH = {
    f"{_W}{one}"
    for one in ("sdt", "sdtContent", "ins", "moveTo", "smartTag", "customXml")
}
#: What a document of ours has no place for, whatever is written in it.
_DRAWN = re.compile(
    r"\{.*\}(drawing|pict|object|AlternateContent|oMath|oMathPara|altChunk)"
)


def _without_drawn(root: ElementTree.Element) -> None:
    for parent in list(root.iter()):
        for one in list(parent):
            if _DRAWN.fullmatch(one.tag):
                parent.remove(one)


def compare(raw: bytes, document: Node, *, without: bool = False) -> Report:
    """Hold the file against the document made from it.

    *without*: somebody has said that formulas, text boxes and the like may
    stay out. Their letters are then not looked for; everything else is.
    """
    report = Report()
    with zipfile.ZipFile(io.BytesIO(raw)) as file:
        root = ElementTree.fromstring(file.read("word/document.xml"))
        for name in file.namelist():
            if _BESIDE.fullmatch(name):
                part = ElementTree.fromstring(file.read(name))
                said = " ".join(_said(one) for one in part.iter(f"{_W}p")).strip()
                if said:
                    report.beside.append(f"{name}: {_short(said)}")
    body = root.find(f"{_W}body")
    if body is None:
        report.differences.append("the file has no body")
        return report

    if without:
        _without_drawn(body)
    if any(True for _ in body.iter(f"{_W}altChunk")):
        report.differences.append("the file holds another file, which is not read")
    merged = any(True for _ in body.iter(f"{_W}vMerge"))
    there = list(_file_lines(body))
    report.controls = sum(len(CONTROLS.findall(said)) for _, said in there)
    there = [(where, CONTROLS.sub("", said)) for where, said in there]
    # All the text there is, read in one go, must be the text of the lines:
    # otherwise something stands where neither reader looked.
    everything = _SPACES.sub("", CONTROLS.sub("", _said(body)))
    if everything != _SPACES.sub("", "".join(said for _, said in there)):
        report.differences.append("the file has text outside its paragraphs")
    here = [((one.table, one.row, one.column), one.text) for one in places(document)]
    if merged:
        # Cells merged downwards are one cell of ours, so rows further down
        # have fewer: the text and its order are compared, not the positions,
        # and the empty lines of the cells that were merged away do not count.
        there = [((where[0], 0, 0), said) for where, said in there if said]
        here = [((where[0], 0, 0), said) for where, said in here if said]

    for at in range(max(len(there), len(here))):
        wanted = there[at] if at < len(there) else None
        found = here[at] if at < len(here) else None
        if wanted != found:
            report.differences.append(
                f"line {at + 1}: the file has {_shown(wanted)}, "
                f"the document {_shown(found)}"
            )
            if len(report.differences) == 20:
                report.differences.append("… and maybe more")
                break
    _count(report, document, there)
    return report


def _count(report: Report, document: Node, there: list[_Line]) -> None:
    blocks = document["content"]
    tables = [one for one in blocks if one["type"] == "table"]
    boxes = [one for one in tables if one.get("attrs", {}).get("box")]
    cells = sum(len(row["content"]) for one in tables for row in one["content"])
    report.counts.update(
        {
            "lines": len(there),
            "lines with text": sum(bool(said.strip()) for _, said in there),
            "characters": sum(len(_SPACES.sub("", said)) for _, said in there),
            "headings": sum(one["type"] == "heading" for one in blocks),
            "tables": len(tables) - len(boxes),
            "answer boxes": len(boxes),
            "cells": cells,
        }
    )


def _short(said: str) -> str:
    return said if len(said) <= 60 else f"{said[:57]}…"


def _shown(line: _Line | None) -> str:
    if line is None:
        return "nothing"
    (table, row, column), said = line
    where = f" (table {table}, row {row}, column {column})" if table else ""
    return f"{_short(said)!r}{where}"
