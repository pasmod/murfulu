"""Two people's versions of one document, brought together.

Two windows may be open on the same document. When a save arrives that was
written on an older version, nothing may be overwritten: the older version is
the *base*, and each side is what one person made of it.

* **What only one side changed is taken from that side** — another paragraph,
  another cell, another word of the same paragraph.
* **What both changed in the same place is kept twice**, one under the other,
  the second marked ``twin`` so the screen can say so. A person decides; the
  program never picks between two sentences.
* **A change beats a removal.** If one side deleted what the other was writing
  in, the writing stays.

A table stays a table: rows and cells are merged one by one, and when that
would leave rows of different lengths — one side added a column — both tables
are kept.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any

from murfulu.documents.align import align, key
from murfulu.documents.schema import CELLS, LISTS, TEXTBLOCKS, Node, join_text

#: A paragraph with more pieces than this is not merged word by word.
_MANY = 6000

_PIECE = re.compile(r"\s+|[^\s]+")


class _ApartError(Exception):
    """These two versions do not fit into one node; both are kept."""


@dataclass(frozen=True)
class Merged:
    """The document that holds both, and in how many places it holds two."""

    document: Node
    both: int


def merge(base: Node, mine: Node, theirs: Node) -> Merged:
    """Bring *mine* and *theirs* together; both were made from *base*."""
    tally = _Tally()
    blocks = _sequence(
        base["content"], mine["content"], theirs["content"], tally, top=True
    )
    if not blocks:
        blocks = [{"type": "paragraph"}]
    return Merged({"type": "doc", "content": blocks}, tally.both)


def shared(mine: Node, theirs: Node) -> Node:
    """What two versions have in common, to merge them on when nothing else is known.

    For a save whose base is gone. Merged on this, all that either side has is
    something it *added*, so every word of both stays: what one of them had
    deleted comes back, and that is the smaller fault.
    """
    return {"type": "doc", "content": _common(mine["content"], theirs["content"])}


def _common(mine: Sequence[Node], theirs: Sequence[Node]) -> list[Node]:
    parts: list[Node] = []
    for here, there in sorted(align(mine, theirs).items()):
        one, other = mine[here], theirs[there]
        if one == other:
            parts.append(one)
        elif one["type"] in TEXTBLOCKS:
            said, then = (
                _pieces(one.get("content", [])),
                _pieces(other.get("content", [])),
            )
            words = join_text([said[at] for at in sorted(_same(said, then))])
            parts.append({"type": "paragraph"} | ({"content": words} if words else {}))
        elif "content" in one and "content" in other:
            inner = _common(one["content"], other["content"])
            parts.append(one | {"content": inner})
    return parts


class _Tally:
    def __init__(self) -> None:
        self.both = 0


def _pick(base: Any, mine: Any, theirs: Any) -> Any:
    """One value from three; where both changed it, theirs, already stored."""
    return mine if theirs == base else theirs


def _sequence(
    base: Sequence[Node],
    mine: Sequence[Node],
    theirs: Sequence[Node],
    tally: _Tally,
    *,
    top: bool = False,
) -> list[Node]:
    """Blocks, rows or list items, side by side, in the stored order."""
    if mine == base:
        return list(theirs)
    if theirs in (base, mine):
        return list(mine)
    to_mine = align(base, mine)
    to_theirs = align(base, theirs)
    from_theirs = {there: at for at, there in to_theirs.items()}

    # What mine added, or kept where theirs took it out, by the part it
    # follows: -1 for the start.
    extra: dict[int, list[Node]] = {}
    from_mine = {here: at for at, here in to_mine.items()}
    anchor = -1
    for here, node in enumerate(mine):
        at = from_mine.get(here)
        if at is not None and at in to_theirs:
            anchor = at
        elif at is None or node != base[at]:
            extra.setdefault(anchor, []).append(node)

    merged: list[Node] = []
    # What theirs added after each part comes before what mine added there.
    waiting = extra.pop(-1, [])
    for there, node in enumerate(theirs):
        at = from_theirs.get(there)
        if at is None:
            merged.append(node)
            if node in waiting:
                # Both added the same thing in the same place: once is enough.
                waiting.remove(node)
            continue
        merged += waiting
        waiting = extra.pop(at, [])
        if at in to_mine:
            merged += _pair(base[at], mine[to_mine[at]], node, tally, top=top)
        elif node != base[at]:
            merged.append(node)
    merged += waiting
    if not merged and mine and theirs:
        # Each side took out just what the other had left. Nobody wanted
        # nothing, so what either of them had stays.
        tally.both += 1
        return [*theirs, *(_twin(node) for node in mine)]
    return merged


def _pair(
    base: Node, mine: Node, theirs: Node, tally: _Tally, *, top: bool
) -> list[Node]:
    """One block out of three versions of it, or two where both changed it."""
    if mine == base:
        return [theirs]
    if theirs in (base, mine):
        return [mine]
    if mine["type"] in TEXTBLOCKS and theirs["type"] in TEXTBLOCKS:
        # One side emptied the line the other wrote in: the writing stays.
        if not mine.get("content"):
            return [theirs]
        if not theirs.get("content"):
            return [mine]
    inner = _Tally()
    try:
        made = _node(base, mine, theirs, inner)
    except _ApartError:
        # A row or a list item has no mark of its own: only a block that
        # carries one can be kept twice. The table or the list decides.
        if mine["type"] not in (*TEXTBLOCKS, "table") and not top:
            raise
        tally.both += 1
        return [theirs, _twin(mine)]
    tally.both += inner.both
    return [made]


def _twin(node: Node) -> Node:
    if node["type"] in (*TEXTBLOCKS, "table"):
        return node | {"attrs": node.get("attrs", {}) | {"twin": True}}
    return node


def _node(base: Node, mine: Node, theirs: Node, tally: _Tally) -> Node:
    kinds = {base["type"], mine["type"], theirs["type"]}
    lines = kinds <= set(TEXTBLOCKS)
    if len(kinds) > 1 and not (lines or kinds <= set(CELLS) or kinds <= set(LISTS)):
        raise _ApartError
    kind = _pick(base["type"], mine["type"], theirs["type"])
    made: Node = {"type": kind}
    attributes = _attributes(base, mine, theirs)
    if lines and kind == "paragraph":
        attributes.pop("level", None)
    elif lines:
        attributes.setdefault("level", 2)
    if attributes:
        made["attrs"] = attributes

    was, one, two = (part.get("content", []) for part in (base, mine, theirs))
    if lines:
        content = _words(was, one, two)
    elif kind == "tableRow":
        content = _cells(was, one, two, tally)
    else:
        content = _sequence(was, one, two, tally)
    if kind == "table" and not _is_even(content, was):
        raise _ApartError
    if content:
        made["content"] = content
    elif not lines:
        # Each side emptied a different half; an empty cell keeps a line.
        if kind not in CELLS and kind != "listItem":
            raise _ApartError
        made["content"] = [{"type": "paragraph"}]
    return made


def _attributes(base: Node, mine: Node, theirs: Node) -> Node:
    given = [one.get("attrs", {}) for one in (base, mine, theirs)]
    names = sorted({name for attributes in given for name in attributes})
    picked = {name: _pick(*(one.get(name) for one in given)) for name in names}
    return {name: value for name, value in picked.items() if value is not None}


def _cells(
    base: list[Node], mine: list[Node], theirs: list[Node], tally: _Tally
) -> list[Node]:
    if not len(base) == len(mine) == len(theirs):
        raise _ApartError
    return [
        one if two == was else two if one in (was, two) else _node(was, one, two, tally)
        for was, one, two in zip(base, mine, theirs, strict=True)
    ]


def _is_even(rows: list[Node], base: list[Node]) -> bool:
    """Whether the merged rows still make a table.

    Every row spans as many columns as the first. With a cell reaching into
    the next rows, counting columns is not enough, so then the merge is
    trusted only when the shape is the one both sides started from.
    """

    def shape(table: list[Node]) -> list[list[tuple[int, int]]]:
        spans = [[cell.get("attrs", {}) for cell in row["content"]] for row in table]
        return [
            [(one.get("colspan", 1), one.get("rowspan", 1)) for one in row]
            for row in spans
        ]

    made = shape(rows)
    if made == shape(base):
        return True
    if any(rowspan > 1 for row in made for _, rowspan in row):
        return False
    return len({sum(colspan for colspan, _ in row) for row in made}) == 1


def _pieces(content: list[Node]) -> list[Node]:
    """A line as its words, spaces and breaks, each with its marks."""
    pieces: list[Node] = []
    for node in content:
        if node["type"] != "text":
            pieces.append(node)
            continue
        pieces += [node | {"text": one} for one in _PIECE.findall(node["text"])]
    return pieces


def _words(base: list[Node], mine: list[Node], theirs: list[Node]) -> list[Node]:
    """One line out of three, word by word; refuses where both wrote."""
    was, one, two = _pieces(base), _pieces(mine), _pieces(theirs)
    if max(len(was), len(one), len(two)) > _MANY:
        raise _ApartError
    to_one, to_two = _same(was, one), _same(was, two)
    merged: list[Node] = []
    at = here = there = 0
    while at < len(was) or here < len(one) or there < len(two):
        if to_one.get(at) == here and to_two.get(at) == there:
            merged.append(was[at])
            at, here, there = at + 1, here + 1, there + 1
            continue
        until = next(
            (i for i in range(at, len(was)) if i in to_one and i in to_two), len(was)
        )
        end_one = to_one.get(until, len(one))
        end_two = to_two.get(until, len(two))
        old, new, stored = was[at:until], one[here:end_one], two[there:end_two]
        if new == old:
            merged += stored
        elif stored in (old, new):
            merged += new
        else:
            raise _ApartError
        at, here, there = until, end_one, end_two
    return join_text(merged)


def _same(base: list[Node], other: list[Node]) -> dict[int, int]:
    said, then = [key(one) for one in base], [key(one) for one in other]
    matcher = SequenceMatcher(None, said, then, autojunk=False)
    return {
        block.a + step: block.b + step
        for block in matcher.get_matching_blocks()
        for step in range(block.size)
    }
