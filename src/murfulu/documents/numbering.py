"""What number stands before each point of a list in a Word file.

Word writes no numbers down. A paragraph names a numbering, the numbering a
scheme, and the number is counted while reading: a list that goes on after a
sentence goes on counting, and one that starts anew says so. The linguist will
answer «to point 3», so the number he sees must be the one in the file.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from docx.oxml.ns import qn

#: Word's own list styles; «List Bullet 2» is a list inside a list.
_LISTED = re.compile(r"list (bullet|number)(?: (\d))?", re.IGNORECASE)


@dataclass(frozen=True)
class Point:
    """One point: how deep, in which kind of list, and its number there."""

    depth: int
    kind: str
    number: int


def value(properties: Any, name: str) -> str:
    """The ``w:val`` of one property, or nothing."""
    found = properties.find(qn(f"w:{name}")) if properties is not None else None
    return "" if found is None else (found.get(qn("w:val")) or "")


class Numbering:
    """The file's numberings, and how far each has been counted."""

    def __init__(self, file: Any) -> None:
        self._styles = {one.style_id: one for one in file.styles}
        self._nums: dict[str, Any] = {}
        self._schemes: dict[str, Any] = {}
        part = next(
            (
                one.target_part
                for one in file.part.rels.values()
                if one.reltype.endswith("/numbering")
            ),
            None,
        )
        if part is not None:
            for one in part.element.findall(qn("w:num")):
                self._nums[one.get(qn("w:numId"))] = one
            for one in part.element.findall(qn("w:abstractNum")):
                self._schemes[one.get(qn("w:abstractNumId"))] = one
        #: How far each scheme has counted, by level.
        self._counted: dict[str, dict[int, int]] = {}
        self._started: set[tuple[str, int]] = set()

    def point(self, properties: Any) -> Point | None:
        """The point a paragraph is, counted; ``None`` when it is none."""
        style = self._styles.get(value(properties, "pStyle"))
        named = _LISTED.match(style.name or "") if style is not None else None
        depth = int(named.group(2) or 1) - 1 if named else 0
        numbering = self._named(properties, style)
        number = value(numbering, "numId")
        level = int(value(numbering, "ilvl") or 0)
        if number == "0" or (not number and not named):
            return None
        known = self._level(number, level)
        if known is not None:
            bullet = value(known, "numFmt") in ("bullet", "none")
        else:
            bullet = not named or named.group(1).lower() == "bullet"
        at = max(level, depth)
        # A bullet is counted as well: the numbers inside it start anew.
        count = self._count(number, level)
        if bullet:
            return Point(at, "bulletList", 1)
        return Point(at, "orderedList", count)

    def _named(self, properties: Any, style: Any) -> Any:
        """The numbering a paragraph names itself, or its style does."""
        own = properties.find(qn("w:numPr")) if properties is not None else None
        while own is None and style is not None:
            look = style.element.find(qn("w:pPr"))
            own = look.find(qn("w:numPr")) if look is not None else None
            style = style.base_style
        return own

    def _level(self, number: str, level: int) -> Any:
        """How a numbering sets one level: its own way, or its scheme's."""
        num = self._nums.get(number)
        own = self._override(num, level)
        if own is not None and own.find(qn("w:lvl")) is not None:
            return own.find(qn("w:lvl"))
        scheme = self._schemes.get(value(num, "abstractNumId"))
        return _at(scheme, "lvl", level)

    def _override(self, num: Any, level: int) -> Any:
        return _at(num, "lvlOverride", level)

    def _begin(self, number: str, level: int) -> int:
        own = value(self._override(self._nums.get(number), level), "startOverride")
        return int(own or value(self._level(number, level), "start") or 1)

    def _count(self, number: str, level: int) -> int:
        num = self._nums.get(number)
        counted = self._counted.setdefault(value(num, "abstractNumId") or number, {})
        if (number, level) not in self._started:
            self._started.add((number, level))
            if value(self._override(num, level), "startOverride"):
                counted.pop(level, None)
        counted[level] = counted.get(level, self._begin(number, level) - 1) + 1
        for deeper in [one for one in counted if one > level]:
            # A point further out starts the ones inside it anew, unless the
            # level says after which one it does, or never (0).
            after = value(self._level(number, deeper), "lvlRestart")
            if level < int(after or deeper):
                del counted[deeper]
        return counted[level]


def _at(parent: Any, tag: str, level: int) -> Any:
    """The child of that name that is about one level."""
    if parent is None:
        return None
    return next(
        (
            one
            for one in parent.findall(qn(f"w:{tag}"))
            if one.get(qn("w:ilvl")) == str(level)
        ),
        None,
    )
