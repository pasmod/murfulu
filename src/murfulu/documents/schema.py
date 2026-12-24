"""What a stored document may hold: an allowlist, applied on every write.

A document is the editor's own tree — blocks, and text with marks — kept as
JSON. **No HTML is stored and none is ever parsed**, so there is nothing a
script could hide in: a node, a mark or an attribute that is not named here
does not survive :func:`clean`, a colour is six hexadecimal digits or it is
gone, and there is no node for an image or a link at all.

**Cleaning drops what it does not know and keeps the words in it.** Refusing a
whole save because of one odd attribute would leave the writer with a text the
server will not take, which is the worse failure. An unknown block is replaced
by what it holds; only something that is not a document, or is too large, is
refused.

The result is **canonical**: defaults are left out, marks are in one order and
neighbouring text with the same marks is one piece. Two documents that say the
same thing are therefore equal as Python values, which is what
:mod:`murfulu.documents.merge` compares.

The editor's half of the same allowlist is ``web/src/screens/document/schema``.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from typing import Any

Node = dict[str, Any]

#: The largest document, as JSON. The one this was built for is about 0.1 MB.
MAX_BYTES = 4_000_000
#: Text inside a list inside a cell of a table is seven levels down; this
#: leaves room for lists in lists and ends anything built to be deep.
MAX_DEPTH = 40

_HEX = re.compile(r"#[0-9a-f]{6}")

#: Control characters, lone surrogates and non-characters: Postgres refuses
#: some of them inside JSONB, and none is something a person typed. A tab and
#: a line break stay.
_UNSTORABLE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff\ufffe\uffff]")

TEXTBLOCKS = ("paragraph", "heading")
LISTS = ("bulletList", "orderedList")
CELLS = ("tableCell", "tableHeader")
#: The blocks a table cell or a list item may hold. No table inside a table.
_INNER = (*TEXTBLOCKS, *LISTS)
_BLOCKS = (*_INNER, "table")


class DocumentRefusedError(ValueError):
    """What arrived is not a document, or is too large to be one."""


def _flag(value: object) -> bool | None:
    return True if value is True else None


def _colour(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    lowered = value.lower()
    return lowered if _HEX.fullmatch(lowered) else None


def _one_of(*allowed: str) -> Callable[[object], str | None]:
    return lambda value: (
        value if isinstance(value, str) and value in allowed else None
    )


def _whole(low: int, high: int, default: int) -> Callable[[object], int | None]:
    def checked(value: object) -> int | None:
        if isinstance(value, bool) or not isinstance(value, int):
            return None
        return value if low <= value <= high and value != default else None

    return checked


def _widths(value: object) -> list[int] | None:
    """The widths of the columns a cell spans, in pixels."""
    if not isinstance(value, list) or not 1 <= len(value) <= 50:
        return None
    if any(isinstance(one, bool) or not isinstance(one, int) for one in value):
        return None
    return value if all(8 <= one <= 4000 for one in value) else None


_LINE: dict[str, Callable[[object], Any]] = {
    # Which way the line runs, where the writer said so. Without it the
    # direction follows the letters — see `text.direction`.
    "dir": _one_of("rtl", "ltr"),
    "align": _one_of("center", "end", "justify"),
    # The Word file starts a new page here.
    "newPage": _flag,
    # Two people changed this paragraph at once and both versions are kept;
    # this is the second. Set by `merge`, taken off by the writer.
    "twin": _flag,
}

#: Every attribute a node may carry, with what makes its value acceptable. A
#: check answers None for a value that is refused *and* for the default, which
#: is not worth storing.
ATTRIBUTES: dict[str, dict[str, Callable[[object], Any]]] = {
    "paragraph": _LINE,
    "heading": _LINE,
    "orderedList": {"start": _whole(0, 9999, default=1)},
    "table": {"box": _flag, "twin": _flag},
    "tableCell": {
        "colspan": _whole(1, 50, default=1),
        "rowspan": _whole(1, 500, default=1),
        "colwidth": _widths,
        "background": _colour,
    },
}
ATTRIBUTES["tableHeader"] = ATTRIBUTES["tableCell"]

#: Every mark, with its attributes. A mark that needs a colour and has none
#: says nothing, so it goes.
MARKS: dict[str, dict[str, Callable[[object], Any]]] = {
    "bold": {},
    "italic": {},
    "underline": {},
    "strike": {},
    # A stretch set left to right with its punctuation — «bordam.» with the
    # full stop at the Latin sentence's own end.
    "latin": {},
    "textStyle": {"color": _colour},
    "highlight": {"color": _colour},
}


def _attributes(node: Node, allowed: dict[str, Callable[[object], Any]]) -> Node:
    given = node.get("attrs")
    if not isinstance(given, dict):
        return {}
    kept = {name: check(given.get(name)) for name, check in allowed.items()}
    return {name: value for name, value in kept.items() if value is not None}


def _marks(node: Node) -> list[Node]:
    given = node.get("marks")
    kept: dict[str, Node] = {}
    for mark in given if isinstance(given, list) else []:
        kind = mark.get("type") if isinstance(mark, dict) else None
        if not isinstance(kind, str) or kind not in MARKS:
            continue
        attributes = _attributes(mark, MARKS[kind])
        if MARKS[kind] and not attributes:
            continue
        kept[kind] = {"type": kind} | ({"attrs": attributes} if attributes else {})
    return [kept[kind] for kind in sorted(kept)]


def text_node(text: str, marks: list[Node]) -> Node:
    """One piece of text, in the canonical shape."""
    return {"type": "text", "text": text} | ({"marks": marks} if marks else {})


def _children(node: Node) -> list[Any]:
    given = node.get("content")
    return given if isinstance(given, list) else []


def join_text(nodes: list[Node]) -> list[Node]:
    """Neighbouring pieces with the same marks, made one."""
    joined: list[Node] = []
    for node in nodes:
        last = joined[-1] if joined else None
        if (
            last is not None
            and last["type"] == node["type"] == "text"
            and last.get("marks") == node.get("marks")
        ):
            joined[-1] = last | {"text": last["text"] + node["text"]}
        else:
            joined.append(node)
    return joined


def _inline(nodes: list[Any], depth: int) -> list[Node]:
    kept: list[Node] = []
    for node in nodes:
        if not isinstance(node, dict):
            continue
        kind = node.get("type")
        if kind == "text":
            said = node.get("text")
            said = _UNSTORABLE.sub("", said) if isinstance(said, str) else ""
            if said:
                kept.append(text_node(said, _marks(node)))
        elif kind == "hardBreak":
            kept.append({"type": "hardBreak"})
        else:
            kept.extend(_inline(_children(node), _deeper(depth)))
    return join_text(kept)


def _deeper(depth: int) -> int:
    if depth >= MAX_DEPTH:
        raise DocumentRefusedError("the document is nested too deeply")
    return depth + 1


def _is_inline(node: Any) -> bool:
    return isinstance(node, dict) and node.get("type") in ("text", "hardBreak")


def _with(kind: str, attributes: Node, content: list[Node]) -> Node:
    made: Node = {"type": kind}
    if attributes:
        made["attrs"] = attributes
    if content:
        made["content"] = content
    return made


def paragraph(content: list[Node] | None = None, **attributes: Any) -> Node:
    """One paragraph, in the canonical shape."""
    return _with("paragraph", attributes, content or [])


def _blocks(nodes: list[Any], allowed: tuple[str, ...], depth: int) -> list[Node]:
    """The blocks in *nodes*; what is not one is opened and its words kept."""
    kept: list[Node] = []
    loose: list[Any] = []

    def settle() -> None:
        if loose and (words := _inline(loose, depth)):
            kept.append(paragraph(words))
        loose.clear()

    for node in nodes:
        if _is_inline(node):
            loose.append(node)
            continue
        settle()
        if not isinstance(node, dict):
            continue
        kind = node.get("type")
        if kind in allowed:
            made = _block(node, depth)
            if made is not None:
                kept.append(made)
        else:
            kept.extend(_blocks(_children(node), allowed, _deeper(depth)))
    settle()
    return kept


def _block(node: Node, depth: int) -> Node | None:
    depth = _deeper(depth)
    kind = node["type"]
    attributes = _attributes(node, ATTRIBUTES.get(kind, {}))
    if kind == "heading":
        given = node.get("attrs")
        level = given.get("level") if isinstance(given, dict) else None
        whole = level if type(level) is int else 2
        attributes["level"] = min(max(whole, 1), 4)
    if kind in TEXTBLOCKS:
        return _with(kind, attributes, _inline(_children(node), depth))
    if kind in LISTS:
        items = [
            _with("listItem", {}, _item(one, depth))
            for one in _children(node)
            if isinstance(one, dict)
        ]
        return _with(kind, attributes, items) if items else None
    rows = [_row(one, depth) for one in _children(node) if isinstance(one, dict)]
    full = [row for row in rows if row is not None]
    return _with(kind, attributes, full) if full else None


def _item(node: Node, depth: int) -> list[Node]:
    inside = _blocks(_children(node), _INNER, _deeper(depth))
    # The editor's own rule: an item starts with a paragraph.
    if not inside or inside[0]["type"] != "paragraph":
        inside.insert(0, paragraph())
    return inside


def _row(node: Node, depth: int) -> Node | None:
    depth = _deeper(depth)
    cells = [
        _with(
            one["type"],
            _attributes(one, ATTRIBUTES["tableCell"]),
            _blocks(_children(one), _INNER, _deeper(depth)) or [paragraph()],
        )
        for one in _children(node)
        if isinstance(one, dict) and one.get("type") in CELLS
    ]
    return _with("tableRow", {}, cells) if cells else None


def clean(document: object) -> Node:
    """The document with only what this module names, in the canonical shape."""
    if not isinstance(document, dict) or document.get("type") != "doc":
        raise DocumentRefusedError("this is not a document")
    blocks = _blocks(_children(document), _BLOCKS, 0)
    return {"type": "doc", "content": blocks or [paragraph()]}


def size(document: Node) -> int:
    """How large a document is as the browser would send it, in bytes."""
    said = json.dumps(document, ensure_ascii=False, separators=(",", ":"))
    return len(said.encode())


def read(raw: bytes) -> object:
    """Parse a document's JSON, refusing one that is too large or too deep."""
    if len(raw) > MAX_BYTES:
        raise DocumentRefusedError("the document is too large")
    try:
        return json.loads(raw)
    except RecursionError:
        raise DocumentRefusedError("the document is nested too deeply") from None
    except ValueError as unreadable:
        raise DocumentRefusedError(f"not readable as JSON: {unreadable}") from None
