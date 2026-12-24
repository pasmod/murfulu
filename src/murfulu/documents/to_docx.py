"""A document of ours as a Word file, looking the way ours look.

What the screen works out from the letters — which way a line runs, which
stretches are Latin — Word has to be told: a paragraph is marked right to
left, a Latin run left to right in its own language, and an invisible
direction mark goes on each side of it, so that a full stop or a bracket next
to a Latin word stays where the writer sees it. The importer takes those marks
out again, and reading back what this writes gives the same document
(``tests/test_document_files.py``).
"""

from __future__ import annotations

import io
from collections.abc import Iterator
from typing import Any

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

from murfulu.documents.look import BOX_LINE, BOX_SHADE, DARK, HEAD_SHADE, LINE
from murfulu.documents.schema import LISTS, TEXTBLOCKS, Node
from murfulu.documents.text import LATIN, LRM, RLM, direction, is_box, plain

#: A face every machine with Word has, and that has both scripts.
_FACE = "Arial"
_SIZES = {1: 19.0, 2: 15.0, 3: 12.5, 4: 11.5}
_ABOVE = {1: 0.0, 2: 16.0, 3: 12.0, 4: 8.0}
_TEXT, _CELL = 11.5, 10.5
_ALIGN = {
    "center": WD_ALIGN_PARAGRAPH.CENTER,
    "end": WD_ALIGN_PARAGRAPH.RIGHT,
    "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
}
#: What fits between the margins of an A4 page, in centimetres.
_WIDTH = 16.6


def write(document: Node, title: str) -> bytes:
    """The document as the bytes of a ``.docx`` file."""
    file = docx.Document()
    page = file.sections[0]
    page.page_width, page.page_height = Cm(21), Cm(29.7)
    page.left_margin = page.right_margin = Cm(2.2)
    page.top_margin = page.bottom_margin = Cm(2.2)
    file.core_properties.title = title
    file.core_properties.author = ""
    # python-docx's own template says who made *it*.
    file.core_properties.comments = ""
    writer = _Writer(file)
    for block in document["content"]:
        writer.block(block, file)
    made = io.BytesIO()
    file.save(made)
    return made.getvalue()


def _set(parent: Any, tag: str, **attributes: str) -> Any:
    """Add ``w:tag`` with ``w:`` attributes under *parent*."""
    made = OxmlElement(f"w:{tag}")
    for name, value in attributes.items():
        made.set(qn(f"w:{name}"), value)
    parent.append(made)
    return made


class _Writer:
    def __init__(self, file: Any) -> None:
        self.file = file

    def block(self, node: Node, into: Any, *, size: float = _TEXT) -> None:
        """Write one block into the file or into a cell."""
        if node["type"] == "table":
            self._table(node)
        elif node["type"] in LISTS:
            self._list(node, into, 0, size)
        else:
            self._line(node, into.add_paragraph(), size=size)

    # -- lines ---------------------------------------------------------------

    def _line(
        self, node: Node, line: Any, *, size: float = _TEXT, head: bool = False
    ) -> None:
        attributes = node.get("attrs", {})
        level = attributes.get("level", 0)
        properties = line._p.get_or_add_pPr()
        if level:
            line.style = self.file.styles["Title" if level == 1 else f"Heading {level}"]
            _unruled(line)
            size = _SIZES[level]
        text = plain(node)
        towards = attributes.get("dir") or direction(text)
        # The element order inside pPr is fixed by the format, so python-docx
        # sets what it can and only the flag it does not know is placed here.
        shape = line.paragraph_format
        shape.space_before = Pt(_ABOVE.get(level, 0.0))
        shape.space_after = Pt(6 if text.strip() else 2)
        shape.line_spacing = 1.25
        shape.keep_with_next = bool(level)
        if attributes.get("newPage"):
            shape.page_break_before = True
        _bidi(properties, on=towards == "rtl")
        if attributes.get("align"):
            # Word's «right» means the end of the line, whichever side that is.
            line.alignment = _ALIGN[attributes["align"]]
        for piece in node.get("content", []):
            if piece["type"] == "hardBreak":
                line.add_run().add_break()
                continue
            marks = {
                one["type"]: one.get("attrs", {}) for one in piece.get("marks", [])
            }
            if level or head:
                marks["bold"] = {}
                marks.setdefault("textStyle", {"color": DARK})
            for said, latin in _stretches(piece["text"], whole="latin" in marks):
                self._run(line, said, marks, size, latin=latin, level=level)

    def _run(
        self,
        line: Any,
        said: str,
        marks: dict[str, Node],
        size: float,
        *,
        latin: bool,
        level: int,
    ) -> None:
        run = line.add_run(f"{LRM}{said}{LRM}" if latin else said)
        font = run.font
        font.name, font.size = _FACE, Pt(size)
        properties = run._r.get_or_add_rPr()
        for script in ("cs", "eastAsia"):
            properties.find(qn("w:rFonts")).set(qn(f"w:{script}"), _FACE)
        if "bold" in marks:
            font.bold = font.cs_bold = True
        if "italic" in marks:
            font.italic = font.cs_italic = True
        elif level:
            # Word's own fourth heading is set in italics; ours is not.
            font.italic = font.cs_italic = False
        font.strike = True if "strike" in marks else None
        if colour := marks.get("textStyle", {}).get("color"):
            font.color.rgb = RGBColor.from_string(colour[1:].upper())
        # The format fixes the order of these. python-docx places every one it
        # knows; those it does not are added where their turn is.
        _set(properties, "szCs", val=str(int(size * 2)))
        font.underline = True if "underline" in marks else None
        if behind := marks.get("highlight", {}).get("color"):
            _set(properties, "shd", val="clear", color="auto", fill=behind[1:].upper())
        if latin:
            _set(properties, "lang", val="en-US")
        else:
            _set(properties, "rtl")
            _set(properties, "lang", bidi="fa-IR")

    def _list(self, node: Node, into: Any, depth: int, size: float) -> None:
        name = "List Bullet" if node["type"] == "bulletList" else "List Number"
        style = f"{name} {depth + 1}" if 0 < depth < 3 else name
        number = None
        if node["type"] == "orderedList":
            number = self._numbering(style, node.get("attrs", {}).get("start", 1))
        for item in node["content"]:
            for at, one in enumerate(item["content"]):
                if one["type"] in LISTS:
                    self._list(one, into, min(depth + 1, 2), size)
                    continue
                line = into.add_paragraph()
                if at == 0:
                    line.style = self.file.styles[style]
                    if number is not None:
                        point = line._p.get_or_add_pPr().get_or_add_numPr()
                        point.get_or_add_ilvl().val = 0
                        point.get_or_add_numId().val = number
                self._line(one, line, size=size)

    def _numbering(self, style: str, start: int) -> int:
        """A numbering of its own, so each list counts from its start."""
        root = self.file.part.numbering_part.numbering_definitions._numbering
        point = self.file.styles[style].element.pPr.numPr
        scheme = root.num_having_numId(point.numId.val).abstractNumId.val
        made = root.add_num(scheme)
        made.add_lvlOverride(ilvl=0).add_startOverride(start)
        return int(made.numId)

    # -- tables --------------------------------------------------------------

    def _table(self, node: Node) -> None:
        box = is_box(node)
        rows = node["content"]
        slots = list(_slots(rows))
        columns = max(at + span for _, at, span, _, _ in slots)
        height = max(row + tall for row, _, _, tall, _ in slots)
        table = self.file.add_table(rows=height, cols=columns)
        table.style = "Table Grid"
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        properties = table._tbl.tblPr
        _first(properties, "bidiVisual", after=("tblStyle", "tblpPr", "tblOverlap"))
        lines = OxmlElement("w:tblBorders")
        colour = (BOX_LINE if box else LINE)[1:].upper()
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            _set(lines, side, val="single", sz="6" if box else "4", space="0",
                 color=colour)  # fmt: skip
        properties.find(qn("w:tblLayout")).addprevious(lines)
        widths = _widths(rows, slots, columns)
        for at, width in enumerate(widths):
            table.columns[at].width = Cm(width)
        for row, column, span, tall, cell in slots:
            into = table.cell(row, column)
            if span > 1 or tall > 1:
                into = into.merge(table.cell(row + tall - 1, column + span - 1))
            into.width = Cm(sum(widths[column : column + span]))
            self._cell(cell, into, box=box)
        for at, line in enumerate(rows):
            shape = table.rows[at]._tr.get_or_add_trPr()
            _set(shape, "cantSplit")
            if all(one["type"] == "tableHeader" for one in line["content"]):
                _set(shape, "tblHeader")

    def _cell(self, node: Node, into: Any, *, box: bool) -> None:
        head = node["type"] == "tableHeader"
        shade = node.get("attrs", {}).get("background")
        shade = shade or (HEAD_SHADE if head else BOX_SHADE if box else None)
        if shade:
            _set(into._tc.get_or_add_tcPr(), "shd", val="clear", color="auto",
                 fill=shade[1:].upper())  # fmt: skip
        size = _TEXT if box else _CELL
        empty = into.paragraphs[0]
        for one in node["content"]:
            if one["type"] in TEXTBLOCKS:
                line = empty if empty is not None else into.add_paragraph()
                self._line(one, line, size=size, head=head)
            else:
                self.block(one, into, size=size)
                if empty is not None:
                    empty._p.getparent().remove(empty._p)
            empty = None
        # Word wants a paragraph at the end of every cell.
        if node["content"][-1]["type"] in LISTS and not into.paragraphs:
            into.add_paragraph()


def _unruled(line: Any) -> None:
    """Take the template's blue rule under a title off: ours has none."""
    for one in line.style.element.findall(f"{qn('w:pPr')}/{qn('w:pBdr')}"):
        one.getparent().remove(one)


def _first(parent: Any, tag: str, *, after: tuple[str, ...]) -> None:
    """Place ``w:tag`` behind the last of *after*, or at the very front."""
    made = OxmlElement(f"w:{tag}")
    at = 0
    for index, one in enumerate(parent):
        if one.tag in {qn(f"w:{name}") for name in after}:
            at = index + 1
    parent.insert(at, made)


#: What stands before ``w:bidi`` in a paragraph's properties, by the format.
_BEFORE_BIDI = (
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
    "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs",
    "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct",
    "topLinePunct", "autoSpaceDE", "autoSpaceDN",
)  # fmt: skip


def _bidi(properties: Any, *, on: bool) -> None:
    if on:
        _first(properties, "bidi", after=_BEFORE_BIDI)


def _stretches(text: str, *, whole: bool) -> Iterator[tuple[str, bool]]:
    """The text cut where the script changes; True for a Latin stretch."""
    if whole:
        yield text, True
        return
    at = 0
    for found in LATIN.finditer(text):
        if found.start() > at:
            yield f"{RLM if at else ''}{text[at : found.start()]}{RLM}", False
        yield found.group(), True
        at = found.end()
    if at < len(text):
        yield f"{RLM if at else ''}{text[at:]}", False


def _slots(rows: list[Node]) -> Iterator[tuple[int, int, int, int, Node]]:
    """Every cell with the row, column, width and height it takes up."""
    taken: set[tuple[int, int]] = set()
    for at, row in enumerate(rows):
        column = 0
        for cell in row["content"]:
            while (at, column) in taken:
                column += 1
            attributes = cell.get("attrs", {})
            span, tall = attributes.get("colspan", 1), attributes.get("rowspan", 1)
            tall = min(tall, len(rows) - at)
            taken |= {
                (at + down, column + along)
                for down in range(tall)
                for along in range(span)
            }
            yield at, column, span, tall, cell
            column += span


def _widths(
    rows: list[Node], slots: list[tuple[int, int, int, int, Node]], columns: int
) -> list[float]:
    """The columns' widths in centimetres, in the proportions they have."""
    given = [0.0] * columns
    for _, column, span, _, cell in slots:
        for along, width in enumerate(cell.get("attrs", {}).get("colwidth", [])):
            if along < span:
                given[column + along] = given[column + along] or float(width)
    known = [one for one in given if one]
    middle = sum(known) / len(known) if known else 1.0
    full = [one or middle for one in given]
    return [_WIDTH * one / sum(full) for one in full]
