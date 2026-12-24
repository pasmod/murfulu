"""Lines of Persian with Latin in them, and a document read as places.

**Which stretches are Latin is worked out, never stored.** The editor colours
nothing and marks nothing as the writer types; it finds the Latin letters in a
line and sets each stretch left to right in the Latin face. The exporter finds
them the same way. The one thing that is stored is the ``latin`` mark, for a
stretch whose punctuation belongs to it — a Latin sentence with its full stop —
because nothing in the letters says so.

The patterns here have a twin in ``web/src/screens/document/schema/latin.ts``; the
cases both must agree on are in ``tests/document_lines.json``.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass

from murfulu.documents.schema import CELLS, LISTS, TEXTBLOCKS, Node

_LETTER = "A-Za-z\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\u1e00-\u1eff"
#: Accents, the ˈ and ʼ of Behnevis: part of a word, never the start of one,
#: except ˈ, which can stand first.
_PART = f"{_LETTER}\u0300-\u036f\u02b0-\u02ff'\u2019"
_WORD = f"\u02c8?[{_LETTER}][{_PART}0-9]*"

#: One Latin stretch: words with the spaces, commas, hyphens and slashes
#: between them, and the hyphen that makes -ār a suffix or nā- a prefix. The
#: hyphen before counts only where no letter or digit stands before it.
LATIN = re.compile(
    rf"(?:(?<![\w])-)?{_WORD}(?:(?:, | - | |-|\u2013|/){_WORD})*(?:-(?!\w))?"
)
_LATIN_LETTER = re.compile(f"[{_LETTER}]")
_PERSIAN_LETTER = re.compile("[\u0620-\u064a\u066e-\u06d3\u06fa-\u06ff\u0750-\u077f]")

#: The marks that steer direction and draw nothing. The Word file carries them
#: around every Latin word; here the direction comes from the letters, and an
#: invisible character is one the arrow keys stop at for no visible reason.
CONTROLS = re.compile("[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]")
LRM = "\u200e"
RLM = "\u200f"


def has_latin(text: str) -> bool:
    """Whether a Latin letter stands in *text*."""
    return bool(_LATIN_LETTER.search(text))


def has_persian(text: str) -> bool:
    """Whether a letter of the Persian script stands in *text*."""
    return bool(_PERSIAN_LETTER.search(text))


def direction(text: str) -> str:
    """Which way a line runs when nobody said: ``ltr`` for a Latin line.

    A line is Latin when it has Latin letters and no Persian ones, or when it
    starts in Latin and the Persian is a word here and there. A line with no
    letters yet is Persian: that is what will be written in it.
    """
    latin = len(_LATIN_LETTER.findall(text))
    persian = len(_PERSIAN_LETTER.findall(text))
    if not latin:
        return "rtl"
    if not persian:
        return "ltr"
    first = min(
        (_LATIN_LETTER.search(text), "ltr"),
        (_PERSIAN_LETTER.search(text), "rtl"),
        key=lambda found: found[0].start() if found[0] else len(text),
    )
    return "ltr" if first[1] == "ltr" and latin > 8 * persian else "rtl"


def plain(node: Node) -> str:
    """The text of one block, a line break as a line break."""
    if node["type"] == "text":
        said: str = node["text"]
        return said
    if node["type"] == "hardBreak":
        return "\n"
    glue = "" if node["type"] in TEXTBLOCKS else "\n"
    return glue.join(plain(one) for one in node.get("content", []))


@dataclass(frozen=True)
class Place:
    """One paragraph of a document, and where it stands."""

    #: ``paragraph``, ``heading``, ``item`` or ``cell``.
    kind: str
    text: str
    node: Node
    #: The headings above it, outermost first.
    under: tuple[str, ...]
    #: Which table of the document, which row and which column, from 1.
    table: int = 0
    row: int = 0
    column: int = 0
    #: True inside an answer box, a table of one cell.
    box: bool = False
    #: What the column is called, and what the row starts with.
    heads: tuple[str, str] = ("", "")


def places(document: Node) -> Iterator[Place]:
    """Every paragraph of *document* in reading order, cells included."""
    trail: dict[int, str] = {}
    tables = 0
    for node in document["content"]:
        under = tuple(trail[level] for level in sorted(trail))
        if node["type"] == "heading":
            level = node["attrs"]["level"]
            trail = {one: said for one, said in trail.items() if one < level}
            under = tuple(trail[one] for one in sorted(trail))
            trail[level] = plain(node)
            yield Place("heading", plain(node), node, under)
        elif node["type"] == "table":
            tables += 1
            yield from _cells(node, tables, under)
        else:
            kind = "item" if node["type"] in LISTS else "paragraph"
            for one in _lines(node):
                yield Place(kind, plain(one), one, under)


def _cells(table: Node, number: int, under: tuple[str, ...]) -> Iterator[Place]:
    rows = table["content"]
    heads = [" ".join(plain(cell).split()) for cell in rows[0]["content"]]
    headed = all(cell["type"] == "tableHeader" for cell in rows[0]["content"])
    box = is_box(table)
    for at, row in enumerate(rows, start=1):
        first = " ".join(plain(row["content"][0]).split())
        for column, cell in enumerate(row["content"], start=1):
            head = heads[column - 1] if headed and column <= len(heads) else ""
            for one in _lines(cell):
                yield Place(
                    "cell",
                    plain(one),
                    one,
                    under,
                    table=number,
                    row=at,
                    column=column,
                    box=box,
                    heads=(head, first if column > 1 else ""),
                )


def _lines(node: Node) -> Iterator[Node]:
    """The paragraphs inside a block, however deep, in reading order."""
    if node["type"] in TEXTBLOCKS:
        yield node
        return
    for one in node.get("content", []):
        yield from _lines(one)


def is_box(table: Node) -> bool:
    """Whether this table is an answer box: one cell, or marked as one."""
    rows = table["content"]
    single = len(rows) == 1 and len(rows[0]["content"]) == 1
    return bool(table.get("attrs", {}).get("box")) or (
        single and rows[0]["content"][0]["type"] in CELLS
    )
