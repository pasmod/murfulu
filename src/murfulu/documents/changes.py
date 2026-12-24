"""What was written in a document, told against the file it came from.

For the people who prepared the file: they know what they asked, and need to
see what the linguist answered — every answer box, every table cell and every
sentence that is not as it was, with where it stands, and nothing else.

Read out of the same alignment the merge uses (:mod:`.align`), so a paragraph
that was moved past is not reported as gone and new.
"""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import dataclass
from difflib import SequenceMatcher

from murfulu.documents.align import align, key
from murfulu.documents.schema import LISTS, TEXTBLOCKS, Node
from murfulu.documents.text import is_box, plain


@dataclass(frozen=True)
class Change:
    """One place that is not as it was."""

    #: ``answer`` (in an answer box), ``cell``, ``text``, ``added``,
    #: ``removed``, ``look`` (only the formatting) or ``table`` (its shape).
    kind: str
    #: The headings above it, and in a table the row and the column.
    where: str
    before: str
    after: str
    #: The second of two versions that two people wrote at once.
    twin: bool = False


def changes(original: Node, now: Node) -> list[Change]:
    """Every difference, in the order of the document as it stands."""
    return [
        one
        for one in _blocks(original["content"], now["content"], "", "text")
        if one.before.strip() or one.after.strip()
    ]


def _under(trail: dict[int, str], node: Node) -> None:
    level = node["attrs"]["level"]
    for one in [one for one in trail if one >= level]:
        del trail[one]
    trail[level] = " ".join(plain(node).split())


def _blocks(
    base: list[Node], now: list[Node], place: str, kind: str
) -> Iterator[Change]:
    """Compare two runs of blocks: a document's, a cell's or an item's."""
    to = align(base, now)
    source = {there: here for here, there in to.items()}
    trail: dict[int, str] = {}
    old_trail: dict[int, str] = {}
    told = 0

    def where(path: dict[int, str]) -> str:
        return " › ".join(filter(None, [*(path[one] for one in sorted(path)), place]))

    def gone(until: int) -> Iterator[Change]:
        nonlocal told
        for at in range(told, until):
            if at not in to:
                yield Change("removed", where(old_trail), _said(base[at]), "")
            if base[at]["type"] == "heading":
                _under(old_trail, base[at])
        told = max(told, until)

    for at, node in enumerate(now):
        if at not in source:
            new = "answer" if kind == "answer" else "added"
            yield Change(new, where(trail), "", _said(node), _twin(node))
        else:
            yield from gone(source[at])
            yield from _pair(base[source[at]], node, where(trail), kind)
        if node["type"] == "heading":
            _under(trail, node)
    yield from gone(len(base))


def _numbered(points: Node) -> str:
    count = f"{len(points['content'])} points"
    if points["type"] == "bulletList":
        return f"a list of {count}"
    start = points.get("attrs", {}).get("start", 1)
    return f"a numbered list of {count} from {start}"


def _twin(node: Node) -> bool:
    return bool(node.get("attrs", {}).get("twin"))


def _pair(base: Node, now: Node, where: str, kind: str) -> Iterator[Change]:
    if key(base) == key(now):
        return
    if now["type"] == "table":
        yield from _table(base, now, where)
        return
    if now["type"] in LISTS and base["type"] in LISTS:
        before = [one for item in base["content"] for one in item["content"]]
        after = [one for item in now["content"] for one in item["content"]]
        inside = list(_blocks(before, after, where, kind))
        if not inside or _numbered(base) != _numbered(now):
            # The lines alone would not tell: another kind of list, another
            # first number, or two points made of one.
            yield Change("look", where, plain(now), f"now {_numbered(now)}")
        yield from inside
        return
    said, then = plain(base), plain(now)
    if said == then:
        yield Change("look", where, said, _look(base, now), _twin(now))
    else:
        yield Change(kind, where, said, then, _twin(now))


_NAMES = {
    "bold": "bold",
    "italic": "italic",
    "underline": "underlined",
    "strike": "struck out",
    "textStyle": "coloured",
    "highlight": "highlighted",
}


def _look(base: Node, now: Node) -> str:
    """What was done to the look of a line whose words are as they were."""
    if now["type"] not in TEXTBLOCKS:
        return "set differently"
    had = _dressed(base)
    pieces = []
    for mark, name in _NAMES.items():
        there = _dressed(now).get(mark, [])
        if there != had.get(mark, []):
            words = ", ".join(f"«{one}»" for one in there)
            pieces.append(f"{name}: {words}" if there else f"no longer {name}")
    if base["type"] != now["type"] or base.get("attrs") != now.get("attrs"):
        pieces.append("the line's own setting changed (heading, direction, alignment)")
    return "; ".join(pieces) or "set differently"


def _dressed(line: Node) -> dict[str, list[str]]:
    worn: dict[str, list[str]] = {}
    for piece in line.get("content", []):
        for mark in piece.get("marks", []):
            colour = mark.get("attrs", {}).get("color", "")
            said = f"{plain(piece).strip()} {colour}".strip()
            worn.setdefault(mark["type"], []).append(said)
    return worn


def _table(base: Node, now: Node, where: str) -> Iterator[Change]:
    kind = "answer" if is_box(base) else "cell"
    if kind == "answer" and _is_single(now) and _is_single(base):
        cells = [table["content"][0]["content"][0]["content"] for table in (base, now)]
        yield from _blocks(cells[0], cells[1], where, "answer")
        return
    if base["type"] != "table":
        yield Change("added", where, "", _said(now), _twin(now))
        return
    rows, new = base["content"], now["content"]
    heads = [" ".join(plain(cell).split()) for cell in new[0]["content"]]
    widths = {len(row["content"]) for row in (*rows, *new)}
    if len(widths) > 1:
        yield Change("table", where, _shape(base), _shape(now))
    to = align(rows, new)
    source = {there: here for here, there in to.items()}
    for at, row in enumerate(rows):
        if at not in to:
            yield Change("removed", _at(where, at, ""), _said(row), "")
    for at, row in enumerate(new):
        if at not in source:
            yield Change("added", _at(where, at, ""), "", _said(row))
            continue
        old = rows[source[at]]["content"]
        first = " ".join(plain(row["content"][0]).split())
        columns = align(old, row["content"])
        back = {there: here for here, there in columns.items()}
        for column, cell in enumerate(row["content"]):
            head = heads[column] if at and column < len(heads) else ""
            name = " / ".join(filter(None, [first if column else "", head]))
            stands = _at(where, at, name, column)
            if column not in back:
                yield Change("added", stands, "", _said(cell))
                continue
            was = old[back[column]]
            if key(was) == key(cell):
                continue
            inside = list(_blocks(was["content"], cell["content"], stands, kind))
            yield from inside or [
                Change("look", stands, _said(cell), "the cell's own setting changed")
            ]
        for column, cell in enumerate(old):
            if column not in columns:
                yield Change("removed", _at(where, at, first, column), _said(cell), "")


def _is_single(table: Node) -> bool:
    """Whether it still is one cell: a table pasted into an answer box is not."""
    return len(table["content"]) == 1 and len(table["content"][0]["content"]) == 1


def _at(where: str, row: int, name: str, column: int | None = None) -> str:
    place = f"row {row + 1}" + ("" if column is None else f", column {column + 1}")
    shown = f"{place} ({name})" if name else place
    return f"{where} › {shown}" if where else shown


def _shape(table: Node) -> str:
    rows = table["content"]
    return f"{len(rows)} rows, {max(len(row['content']) for row in rows)} columns"


def _said(node: Node) -> str:
    if node["type"] == "tableRow":
        cells = (" ".join(plain(one).split()) for one in node["content"])
        return " | ".join(cells)
    return plain(node)


# -- as text -----------------------------------------------------------------

_TITLES = (
    ("answer", "Answers written in the answer boxes"),
    ("cell", "Table cells written or changed"),
    ("text", "Sentences changed"),
    ("added", "Added"),
    ("removed", "Taken out"),
    ("table", "Tables with another shape"),
    ("look", "Only the look changed"),
)
_WORDS = re.compile(r"\s+|[^\s]+")


def report(found: list[Change], title: str) -> str:
    """The changes as Markdown, grouped by what kind they are."""
    counts = ", ".join(
        f"{sum(one.kind == kind for one in found)} {name.lower()}"
        for kind, name in _TITLES
        if any(one.kind == kind for one in found)
    )
    lines = [f"# What was written in «{title}»", "", counts or "Nothing was changed."]
    for kind, name in _TITLES:
        group = [one for one in found if one.kind == kind]
        if not group:
            continue
        lines += ["", f"## {name}"]
        place = None
        for one in group:
            if one.where != place:
                place = one.where
                lines += ["", f"### {place or 'At the start'}"]
            lines += ["", *_told(one)]
    return "\n".join(lines) + "\n"


def _told(one: Change) -> list[str]:
    note = " *(the second of two versions written at the same time)*"
    end = note if one.twin else ""
    if one.kind == "look":
        return [f"- {_flat(one.before)}", f"  - {one.after}{end}"]
    if not one.before.strip():
        return [f"- new: {_flat(one.after)}{end}"]
    if not one.after.strip():
        return [f"- was: {_flat(one.before)}", "- now: *(empty)*"]
    was, now = _marked(one.before, one.after)
    return [f"- was: {was}", f"- now: {now}{end}"]


def _flat(said: str) -> str:
    return " ⏎ ".join(part.strip() for part in said.splitlines() if part.strip())


def _marked(before: str, after: str) -> tuple[str, str]:
    """Both lines, with the words that differ in bold."""
    old, new = _WORDS.findall(_flat(before)), _WORDS.findall(_flat(after))
    was: list[str] = []
    now: list[str] = []
    matcher = SequenceMatcher(None, old, new, autojunk=False)
    for kind, a, b, c, d in matcher.get_opcodes():
        for words, into in ((old[a:b], was), (new[c:d], now)):
            said = "".join(words)
            if kind == "equal" or not said.strip():
                into.append(said)
            else:
                core = said.strip()
                into.append(said.replace(core, f"**{core}**", 1))
    return "".join(was), "".join(now)
