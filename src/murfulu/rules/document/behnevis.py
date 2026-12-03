"""Versions of the Behnevis book, compared rule by rule, paragraph and cell.

Since 2026-12-02 the linguist's Behnevis rules come as a whole book,
«Behnevisié Fārsi»: the grammar's terms (chapter 1), declension and
conjugation (chapters 2 and 3), and the Behnevis script (chapter 4) — a letter
table and the numbered **writing rules** (24 in the version of 2026-12-03),
each a paragraph followed by its example lines. Nine tables hold the
alphabet and the paradigms.

:func:`read_book` splits a version into those parts; :func:`compare_books`
compares two:

* the writing rules **by number**, as the word-formation rules are (the same
  agreement of 2026-12-03 fixes these numbers); a rule's text and examples are
  compared line by line;
* the rest of the text **paragraph by paragraph**, each change placed under
  the chapter heading it falls in;
* the tables **cell by cell**, by their place in the document.

Nothing is interpreted. What each writing rule feeds in this project is
recorded in ``rules/behnevis_areas.yaml``.
"""

from __future__ import annotations

import difflib
import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from murfulu.rules.document.read import norm

#: A numbered paragraph: «۱۶- پسوندِ …», «2- دگرش نام …».
_NUMBERED = re.compile(r"^\s*([0-9۰-۹]+)\s*-\s*")

#: The paragraph that opens the writing rules in chapter 4.
_RULES_HEADING = re.compile(r"^دستورها[یﻱ]?ِ?\s*نوشتن")

_TO_WESTERN = str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")


@dataclass(frozen=True)
class WritingRule:
    """One numbered writing rule: its first paragraph and the lines under it."""

    number: str
    text: str
    #: The example lines and any further paragraphs, up to the next rule.
    lines: tuple[str, ...] = ()

    def body(self) -> tuple[str, ...]:
        """Every line of the rule, spacing made uniform."""
        return tuple(norm(line) for line in (self.text, *self.lines))


@dataclass
class Book:
    """One version of the Behnevis book, in the parts it is compared by."""

    name: str
    sha256: str
    #: Every paragraph before the writing rules: (chapter heading, text).
    prose: list[tuple[str, str]]
    rules: list[WritingRule]
    #: Every table, as rows of cell texts.
    tables: list[list[list[str]]]


def split_book(
    paragraphs: list[str],
) -> tuple[list[tuple[str, str]], list[WritingRule]]:
    """The prose with its chapter headings, and the numbered writing rules.

    The rules start after the paragraph «دستورهایِ نوشتن …»; a numbered
    paragraph before it is a chapter heading. A book without that paragraph
    is an error, not a book without rules.
    """
    starts = [i for i, text in enumerate(paragraphs) if _RULES_HEADING.match(text)]
    if len(starts) != 1:
        raise ValueError(f"the heading of the writing rules found {len(starts)} times")
    prose: list[tuple[str, str]] = []
    chapter = ""
    for text in paragraphs[: starts[0] + 1]:
        if _NUMBERED.match(text):
            chapter = text
        prose.append((chapter, text))
    rules: list[WritingRule] = []
    for text in paragraphs[starts[0] + 1 :]:
        numbered = _NUMBERED.match(text)
        if numbered:
            number = numbered.group(1).translate(_TO_WESTERN)
            rules.append(WritingRule(number, text[numbered.end() :].strip()))
        elif rules:
            last = rules[-1]
            rules[-1] = WritingRule(last.number, last.text, (*last.lines, text))
        else:
            raise ValueError(f"text before the first writing rule: {text[:40]!r}")
    return prose, rules


def read_book(path: Path) -> Book:
    """One version, read from its .docx."""
    import docx  # only needed when a .docx is read

    document = docx.Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    prose, rules = split_book(paragraphs)
    tables = [
        [[cell.text.strip() for cell in row.cells] for row in table.rows]
        for table in document.tables
    ]
    return Book(
        name=path.name,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        prose=prose,
        rules=rules,
        tables=tables,
    )


# -- comparing two versions ---------------------------------------------------


@dataclass(frozen=True)
class RuleChange:
    """What happened to one writing rule: changed, new or dropped."""

    kind: str
    number: str
    old: WritingRule | None = None
    new: WritingRule | None = None

    def removed(self) -> list[str]:
        """Lines the older version has and the newer does not."""
        old = self.old.body() if self.old else ()
        new = set(self.new.body() if self.new else ())
        return [line for line in old if line not in new]

    def added(self) -> list[str]:
        """Lines the newer version has and the older does not."""
        old = set(self.old.body() if self.old else ())
        return [
            line for line in (self.new.body() if self.new else ()) if line not in old
        ]


@dataclass(frozen=True)
class ProseChange:
    """Paragraphs of the text that were replaced, added or removed."""

    chapter: str
    removed: tuple[str, ...]
    added: tuple[str, ...]


@dataclass(frozen=True)
class CellChange:
    """One cell of one table: (table, row, column), before and after."""

    table: int
    row: int
    column: int
    old: str
    new: str


@dataclass
class BookDiff:
    """Everything that differs between two versions of the book."""

    rules: list[RuleChange] = field(default_factory=list)
    unchanged_rules: int = 0
    prose: list[ProseChange] = field(default_factory=list)
    cells: list[CellChange] = field(default_factory=list)
    #: Tables whose shape changed: (table, old rows×columns, new rows×columns).
    reshaped: list[tuple[int, str, str]] = field(default_factory=list)
    #: Numbers a version writes more than once.
    duplicates: list[str] = field(default_factory=list)
    #: A line one rule lost and another rule now holds: line → that rule.
    moved: dict[str, str] = field(default_factory=dict)

    def of(self, kind: str) -> list[RuleChange]:
        """The writing-rule changes of one kind, in number order."""
        return [c for c in self.rules if c.kind == kind]

    @property
    def empty(self) -> bool:
        """True when the two versions say the same."""
        return not (self.rules or self.prose or self.cells or self.reshaped)


def _numbered(rules: list[WritingRule]) -> dict[str, WritingRule]:
    return {rule.number: rule for rule in rules}


def compare_books(old: Book, new: Book) -> BookDiff:
    """Writing rules by number, the text by paragraph, the tables by cell."""
    diff = BookDiff()
    numbers = [rule.number for rule in new.rules]
    diff.duplicates = sorted({n for n in numbers if numbers.count(n) > 1}, key=int)
    old_by, new_by = _numbered(old.rules), _numbered(new.rules)
    for number in sorted(old_by.keys() | new_by.keys(), key=int):
        before, after = old_by.get(number), new_by.get(number)
        if before and after and before.body() == after.body():
            diff.unchanged_rules += 1
        elif before and after:
            diff.rules.append(RuleChange("changed", number, before, after))
        elif after:
            diff.rules.append(RuleChange("new", number, new=after))
        else:
            diff.rules.append(RuleChange("dropped", number, old=before))
    holder = {line: rule.number for rule in new.rules for line in rule.body()}
    for change in diff.rules:
        for line in change.removed():
            if line in holder and holder[line] != change.number:
                diff.moved[line] = holder[line]

    old_text = [norm(text) for _, text in old.prose]
    new_text = [norm(text) for _, text in new.prose]
    matcher = difflib.SequenceMatcher(None, old_text, new_text, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        chapter = (new.prose[j1] if j1 < len(new.prose) else old.prose[i1])[0]
        diff.prose.append(
            ProseChange(chapter, tuple(old_text[i1:i2]), tuple(new_text[j1:j2]))
        )

    for index, (before_t, after_t) in enumerate(
        zip(old.tables, new.tables, strict=False)
    ):
        shape_a = f"{len(before_t)}×{len(before_t[0]) if before_t else 0}"
        shape_b = f"{len(after_t)}×{len(after_t[0]) if after_t else 0}"
        if shape_a != shape_b:
            diff.reshaped.append((index + 1, shape_a, shape_b))
            continue
        for r, (row_a, row_b) in enumerate(zip(before_t, after_t, strict=True)):
            for c, (a, b) in enumerate(zip(row_a, row_b, strict=True)):
                if norm(a) != norm(b):
                    diff.cells.append(CellChange(index + 1, r + 1, c + 1, a, b))
    for index in range(len(old.tables), len(new.tables)):
        diff.reshaped.append((index + 1, "–", f"{len(new.tables[index])} rows"))
    for index in range(len(new.tables), len(old.tables)):
        diff.reshaped.append((index + 1, f"{len(old.tables[index])} rows", "–"))
    return diff


def as_json(diff: BookDiff, old: Any, new: Any) -> dict[str, Any]:
    """Every change as data."""
    return {
        "old": {"version": old.number, "dated": old.dated},
        "new": {"version": new.number, "dated": new.dated},
        "unchanged_rules": diff.unchanged_rules,
        "rules": [
            {
                "kind": c.kind,
                "number": c.number,
                "removed": c.removed(),
                "added": c.added(),
            }
            for c in diff.rules
        ],
        "prose": [
            {"chapter": p.chapter, "removed": list(p.removed), "added": list(p.added)}
            for p in diff.prose
        ],
        "cells": [vars(c) for c in diff.cells],
        "reshaped": [list(r) for r in diff.reshaped],
        "duplicates": diff.duplicates,
        "moved": diff.moved,
    }
