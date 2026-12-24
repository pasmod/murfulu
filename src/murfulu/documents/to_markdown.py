"""A document of ours as Markdown, for reading in a diff or a terminal.

Not a second way to store it: colours, widths and merged cells have no
Markdown and are left out, underline becomes nothing. The words are all there,
in order. A table's answer boxes come out as quotations, so that an answer is
not a table of one cell.
"""

from __future__ import annotations

import re

from murfulu.documents.schema import LISTS, Node
from murfulu.documents.text import is_box

_SIGNS = (("strike", "~~"), ("italic", "*"), ("bold", "**"))
_SPECIAL = re.compile(r"([\\*_`\[\]<>~|])")
#: What would start a heading, a list or a quotation at the front of a line.
_OPENING = re.compile(r"^(\s*)(#{1,6}\s|[-+]\s|\d+[.)]\s)")


def write(document: Node) -> str:
    """The document as Markdown text."""
    return "\n\n".join(filter(None, map(_block, document["content"]))) + "\n"


def _block(node: Node) -> str:
    if node["type"] == "heading":
        return f"{'#' * node['attrs']['level']} {_words(node).strip()}"
    if node["type"] == "table":
        return _box(node) if is_box(node) else _table(node)
    if node["type"] in LISTS:
        return _list(node, "")
    said = _words(node)
    if not said.strip():
        return ""
    opened = _OPENING.match(said)
    if opened:
        said = f"{opened.group(1)}\\{said[len(opened.group(1)) :]}"
    return f"{said}  \n*(other version)*" if _twin(node) else said


def _twin(node: Node) -> bool:
    return bool(node.get("attrs", {}).get("twin"))


def _words(node: Node) -> str:
    said = ""
    for piece in node.get("content", []):
        if piece["type"] == "hardBreak":
            said += "  \n"
            continue
        marks = {one["type"] for one in piece.get("marks", [])}
        text = _SPECIAL.sub(r"\\\1", piece["text"])
        core = text.strip()
        if not core:
            said += text
            continue
        before, after = text[: text.index(core)], text[text.index(core) + len(core) :]
        for mark, sign in _SIGNS:
            if mark in marks:
                core = f"{sign}{core}{sign}"
        said += f"{before}{core}{after}"
    return said


def _list(node: Node, indent: str) -> str:
    lines: list[str] = []
    start = node.get("attrs", {}).get("start", 1)
    for at, item in enumerate(node["content"]):
        sign = "-" if node["type"] == "bulletList" else f"{start + at}."
        deeper = indent + " " * (len(sign) + 1)
        for place, one in enumerate(item["content"]):
            if one["type"] in LISTS:
                lines.append(_list(one, deeper))
            else:
                said = _words(one).replace("\n", f"\n{deeper}")
                lines.append(f"{indent}{sign} {said}" if place == 0 else deeper + said)
    return "\n".join(lines)


def _box(table: Node) -> str:
    blocks = [
        said
        for row in table["content"]
        for cell in row["content"]
        for said in map(_block, cell["content"])
        if said
    ]
    quoted = "\n\n".join(blocks).replace("\n", "\n> ")
    return f"> {quoted}" if blocks else ">"


def _table(table: Node) -> str:
    rows = [
        [
            "<br>".join(
                part.replace("  \n", "<br>").replace("\n", "<br>")
                for part in map(_block, cell["content"])
                if part
            )
            for cell in row["content"]
        ]
        for row in table["content"]
    ]
    width = max(map(len, rows))
    lines = [f"| {' | '.join(row + [''] * (width - len(row)))} |" for row in rows]
    return "\n".join([lines[0], f"|{' --- |' * width}", *lines[1:]])
