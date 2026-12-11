"""The project lead's German summary of a new version of the Behnevis book.

:func:`summary_de` lists what changed and names, for each change, the part of
the system it would touch (``rules/behnevis_areas.yaml``); :func:`as_json`
gives every change as data. The linguist's Persian list is
:mod:`.behnevis_report`'s.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from murfulu.rules.document.behnevis import BookDiff
from murfulu.rules.document.persian import Version

AREAS_DE = {
    "bank": "Wortbank (Formen aus karbon)",
    "reading_screen": "automatische Umschrift",
    "word_formation": "Wortbildung",
    "terms": "Grammatikbegriffe",
    "conjugation": "Verbformen",
    "none": "nichts im Projekt",
}


def _areas_de(names: list[str]) -> str:
    return ", ".join(AREAS_DE.get(name, name) for name in names)


def _count_de(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


#: Words in a chapter heading that name its part of the book, first match
#: wins. «نسخه ۲» renumbered the chapters (the script is chapter 2, the old
#: chapters 2 and 3 are sections 1-2 and 1-3), so a heading is known by what
#: it says before its number.
_CHAPTER_WORDS = (
    ("سجاوندی", "punctuation"),
    ("واژه‌سازی", "word_formation"),
    ("دگرش", "chapter_2"),
    ("گردانش", "chapter_3"),
    ("نویسان", "letters"),
    ("بهنویسی", "letters"),
)


def _chapter_key(chapter: str) -> str:
    digits = re.match(r"\s*([0-9۰-۹]+)", chapter)
    if not digits:
        return "preface"
    for word, key in _CHAPTER_WORDS:
        if word in chapter:
            return key
    number = digits.group(1).translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))
    return "letters" if number == "4" else f"chapter_{number}"


def summary_de(
    diff: BookDiff,
    old: Version,
    new: Version,
    *,
    areas: Mapping[str, Any],
    report_name: str,
) -> str:
    """A short German summary, with what each change would touch.

    The area map is numbered as the linguist's version 1; a draft before it
    (``new.number`` below ``areas["numbered_from"]``) is mapped through
    ``areas["draft_numbers"]`` first.
    """
    rules: Mapping[Any, Any] = areas.get("writing_rules", {})
    book: Mapping[str, Any] = areas.get("book", {})
    tables: Mapping[Any, Any] = areas.get("tables", {})
    draft = int(new.number) < int(areas.get("numbered_from", 0))
    drafts: Mapping[Any, Any] = areas.get("draft_numbers", {}) if draft else {}

    def rule_areas(number: str) -> str:
        number = str(drafts.get(int(number), number)) if number.isdigit() else number
        entry = rules.get(number) or {}
        return (
            _areas_de(entry.get("areas", ["none"]))
            if entry
            else "noch nicht zugeordnet"
        )

    changed, fresh, dropped = diff.of("changed"), diff.of("new"), diff.of("dropped")
    from_text = diff.of("from_text")
    places, cells = len(diff.prose), len(diff.cells) + len(diff.reshaped)
    rest = (
        "Buchtext und Tabellen sind unverändert."
        if not (places or cells)
        else f"Dazu hat sich der Buchtext an {_count_de(places, 'Stelle', 'Stellen')} "
        f"geändert und die Tabellen in {_count_de(cells, 'Zelle', 'Zellen')}."
    )
    total = diff.unchanged_rules + len(changed) + len(fresh) + len(from_text)
    taken = f", {len(from_text)} aus dem Buchtext übernommen" if from_text else ""
    if diff.of("to_text"):
        taken += f", {len(diff.of('to_text'))} in den Buchtext verschoben"
    out = [
        f"# Behnevis-Buch: {old.de()} → {new.de()}",
        "",
        f"{new.de()} hat {total} Schreibregeln: {diff.unchanged_rules} "
        f"unverändert, {len(changed)} geändert{taken}, {len(fresh)} neu, "
        f"{len(dropped)} gestrichen. {rest}",
        "",
    ]
    if diff.empty:
        out += ["Die beiden Fassungen sagen dasselbe.", ""]
    if diff.by_content:
        out += [
            "Diese Fassung nummeriert die Schreibregeln neu; das Werkzeug hat sie "
            "deshalb nach Inhalt zugeordnet. Regelnummern unten sind die neuen, "
            "die alte steht in Klammern.",
            "",
        ]
    for number, texts in diff.twice.items():
        out += [
            f"**Die Nummer {number} steht {len(texts)}-mal** im Dokument; eine "
            "Nummer darf nur eine Regel tragen (an den Linguisten gefragt). Hier "
            f"heißt die zweite «{number}b».",
            "",
        ]
    for title, items in (
        ("Geändert", changed),
        ("Aus dem Buchtext zu nummerierten Regeln geworden", from_text),
        ("Neu", fresh),
        ("In den Buchtext verschoben (ein Absatz ohne Nummer)", diff.of("to_text")),
        ("Gestrichen", dropped),
    ):
        if items:
            out += [f"**{title}:**", ""]
            out += [
                f"- Regel {c.number}"
                + (
                    f" (vorher {c.old_number})"
                    if c.old_number and c.old_number != c.number
                    else ""
                )
                + f" (betrifft: {rule_areas(c.old_number or c.number)})"
                for c in items
            ]
            out.append("")
    if diff.shifts():
        out += ["**Unverändert, aber neu nummeriert:**", ""]
        out += [
            f"- {a}–{b} → {c}–{d}" if a != b else f"- {a} → {c}"
            for a, b, c, d in diff.shifts()
        ]
        out.append("")
    if diff.prose:
        out += ["**Buchtext:**", ""]
        for change in diff.prose:
            key = _chapter_key(change.chapter)
            what = (
                "neuer Absatz"
                if not change.removed
                else "Absatz gestrichen"
                if not change.added
                else "Absatz geändert"
            )
            entry = book.get(key, {})
            place = "der Einleitung" if key == "preface" else change.chapter
            out.append(
                f"- {what} in {place}"
                f" (betrifft: {_areas_de(entry.get('areas', ['none']))})"
            )
        out.append("")
    if diff.cells or diff.reshaped:
        out += ["**Tabellen:**", ""]
        # A cell carries its table's place in the new book; the area map knows
        # the old book's places, and «نسخه ۲» moved tables (the terms table
        # went from 1 to 11; a review of 2026-12-11 found it read as nothing).
        old_place = {new_at: old_at for old_at, new_at in diff.tables_moved}
        for cell in diff.cells:
            entry = tables.get(old_place.get(cell.table, cell.table), {})
            where = (
                f"Tabelle {cell.table}, {'neue ' if cell.new else ''}Zeile {cell.row}"
                + ("" if cell.new else " gestrichen")
                if cell.column == 0
                else f"Tabelle {cell.table}, Zeile {cell.row}, Spalte {cell.column}"
            )
            out.append(
                f"- {where}: «{cell.old or 'leer'}» → «{cell.new or 'leer'}» "
                f"(betrifft: {_areas_de(entry.get('areas', ['none']))})"
            )
        for table, before, after in diff.reshaped:
            out.append(f"- Tabelle {table}: Größe {before} → {after}")
        out.append("")
    out += [f"Die Liste für den Linguisten (Persisch): {report_name}", ""]
    return "\n".join(out)


def as_json(diff: BookDiff, old: Version, new: Version) -> dict[str, Any]:
    """Every change as data."""
    return {
        "old": {"version": old.number, "dated": old.dated},
        "new": {"version": new.number, "dated": new.dated},
        "unchanged_rules": diff.unchanged_rules,
        "rules": [
            {
                "kind": c.kind,
                "number": c.number,
                "old_number": c.old_number,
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
        "by_content": diff.by_content,
        "renumbered": [list(pair) for pair in diff.renumbered],
    }
