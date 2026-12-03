"""The change lists for a new version of the Behnevis book.

The linguist gets a list in Persian (:func:`lines_fa`): each writing rule that
changed, by its number, with the lines it gained and lost; then the book's
other text and the tables. The project lead gets a German summary
(:func:`summary_de`) that also names, for each change, which part of the
system it would touch (``rules/behnevis_areas.yaml``).
"""

from __future__ import annotations

import difflib
import re
from collections.abc import Mapping, Sequence
from typing import Any

from murfulu.rules.document.behnevis import BookDiff, ProseChange, RuleChange
from murfulu.rules.document.persian import Line, Version, fa_digits, latin

#: Arabic-script letters: a line holding one is Persian, else Latin.
_PERSIAN = re.compile(r"[؀-ۿ]")

#: The longest stretch of a line a list quotes.
_LONGEST = 300

#: How alike two paragraphs must be (word for word) to be shown as one edited.
_EDITED = 0.4

AREAS_DE = {
    "bank": "Wortbank (Formen aus karbon)",
    "reading_screen": "automatische Umschrift",
    "word_formation": "Wortbildung",
    "terms": "Grammatikbegriffe",
    "conjugation": "Verbformen",
    "none": "nichts im Projekt",
}


def _short(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= _LONGEST else text[: _LONGEST - 1].rstrip() + "…"


def quote(text: str) -> str:
    """A line as the list quotes it: Persian as it is, Latin isolated."""
    if _PERSIAN.search(text):
        return f"«{_short(text)}»"
    return latin(_short(text))


def _words_changed(before: str, after: str) -> tuple[list[str], list[str]]:
    """The runs of words one line lost and gained."""
    old, new = before.split(), after.split()
    lost: list[str] = []
    gained: list[str] = []
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op in ("replace", "delete"):
            lost.append(" ".join(old[i1:i2]))
        if op in ("replace", "insert"):
            gained.append(" ".join(new[j1:j2]))
    return lost, gained


def _alike(a: str, b: str) -> float:
    return difflib.SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()


def changes_fa(
    before: Sequence[str],
    after: Sequence[str],
    moved: Mapping[str, str] | None = None,
) -> list[str]:
    """What a run of lines lost and gained, in short Persian phrases.

    A line edited in place (at least :data:`_EDITED` alike word for word) is
    shown by the words it gained and lost; any other line whole. A line that
    ``moved`` to another writing rule says which, and is quoted only once.
    """
    moved = moved or {}
    phrases: list[str] = []
    matcher = difflib.SequenceMatcher(None, list(before), list(after), autojunk=False)
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            continue
        removed, added = list(before[i1:i2]), list(after[j1:j2])
        for line in list(added):
            match = max(removed, key=lambda old: _alike(old, line), default=None)
            if match is None or _alike(match, line) < _EDITED:
                continue
            removed.remove(match)
            added.remove(line)
            lost, gained = _words_changed(match, line)
            where = f"در «{_short(' '.join(line.split()[:6]))} …»"
            edits = [f"افزوده شد {quote(g)}" for g in gained]
            edits += [f"برداشته شد {quote(x)}" for x in lost]
            phrases.append(f"{where}: " + "، ".join(edits))
        phrases += [f"افزوده شد {quote(line)}" for line in added]
        gone = [line for line in removed if line not in moved]
        phrases += [f"برداشته شد {quote(line)}" for line in gone]
        targets = sorted({moved[line] for line in removed if line in moved}, key=int)
        for target in targets:
            count = sum(1 for line in removed if moved.get(line) == target)
            phrases.append(f"{fa_digits(count)} سطر به دستور {fa_digits(target)} رفت")
    return phrases


def _chapter_fa(chapter: str) -> str:
    return f"فصل «{chapter}»" if chapter else "دیباچه"


def _prose_fa(change: ProseChange) -> str:
    return f"{_chapter_fa(change.chapter)}: " + "؛ ".join(
        changes_fa(change.removed, change.added)
    )


def _rule_fa(change: RuleChange, moved: Mapping[str, str]) -> str:
    head = f"دستور {fa_digits(change.number)}"
    if change.kind == "new" and change.new:
        extra = len(change.new.lines)
        tail = f" (و {fa_digits(extra)} سطر نمونه)" if extra else ""
        return f"{head}: {quote(change.new.text)}{tail}"
    if change.kind == "dropped" and change.old:
        return f"{head}: {quote(change.old.text)}"
    assert change.old is not None and change.new is not None
    return f"{head}: " + "؛ ".join(
        changes_fa(change.old.body(), change.new.body(), moved)
    )


def lines_fa(
    diff: BookDiff, old: Version, new: Version, *, in_use: bool = False
) -> list[Line]:
    """The linguist's change list for the Behnevis book."""
    changed, fresh, dropped = diff.of("changed"), diff.of("new"), diff.of("dropped")
    total = diff.unchanged_rules + len(changed) + len(fresh)
    lines: list[Line] = [
        ("h1", "فهرست تغییرهای بهنویسی فارسی"),
        ("p", f"از {old.fa()} به {new.fa()}"),
        (
            "p",
            f"{new.fa()} {fa_digits(total)} دستور نوشتن دارد: "
            f"{fa_digits(diff.unchanged_rules)} بی‌تغییر، "
            f"{fa_digits(len(changed))} تغییرکرده، {fa_digits(len(fresh))} تازه و "
            f"{fa_digits(len(dropped))} کنار رفته. افزون بر آن، متن کتاب در "
            f"{fa_digits(len(diff.prose))} جا و جدول‌ها در "
            f"{fa_digits(len(diff.cells) + len(diff.reshaped))} خانه تغییر کرده‌اند.",
        ),
        (
            "p",
            "دستورهای نوشتن با شماره‌شان سنجیده شده‌اند، همچون دستورهای "
            "واژه‌سازی: شمارهٔ هر دستور ثابت می‌ماند.",
        ),
    ]
    if not in_use:
        lines.append(
            (
                "p",
                "لطفاً فهرست را ببینید و بگویید که آیا همهٔ تغییرها همان است که "
                "خواسته بودید.",
            )
        )
    for number in diff.duplicates:
        lines.append(
            (
                "p",
                f"شمارهٔ {fa_digits(number)} دو بار آمده است؛ "
                "هر شماره تنها یک دستور است.",
            )
        )
    sections: list[tuple[str, list[str]]] = [
        ("دستورهای نوشتن که تغییر کرده‌اند", [_rule_fa(c, diff.moved) for c in changed]),
        ("دستورهای تازه", [_rule_fa(c, diff.moved) for c in fresh]),
        ("دستورهای کنار رفته", [_rule_fa(c, diff.moved) for c in dropped]),
        ("متن کتاب", [_prose_fa(p) for p in diff.prose]),
        (
            "جدول‌ها",
            [
                f"جدول {fa_digits(c.table)}، ردیف {fa_digits(c.row)}، ستون "
                f"{fa_digits(c.column)}: "
                + (f"{quote(c.old)} شد " if c.old.strip() else "خالی بود، اکنون ")
                + (quote(c.new) if c.new.strip() else "خالی")
                for c in diff.cells
            ]
            + [
                f"جدول {fa_digits(t)}: اندازه {fa_digits(a)} شد {fa_digits(b)}"
                for t, a, b in diff.reshaped
            ],
        ),
    ]
    for heading, items in sections:
        if items:
            lines.append(("h2", heading))
            lines += [("li", item) for item in items]
    return lines


def _areas_de(names: list[str]) -> str:
    return ", ".join(AREAS_DE.get(name, name) for name in names)


def _count_de(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _chapter_key(chapter: str) -> str:
    digits = re.match(r"\s*([0-9۰-۹]+)", chapter)
    if not digits:
        return "preface"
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
    """A short German summary, with what each change would touch."""
    rules: Mapping[Any, Any] = areas.get("writing_rules", {})
    book: Mapping[str, Any] = areas.get("book", {})
    tables: Mapping[Any, Any] = areas.get("tables", {})

    def rule_areas(number: str) -> str:
        entry = rules.get(int(number)) or rules.get(number) or {}
        return (
            _areas_de(entry.get("areas", ["none"]))
            if entry
            else "noch nicht zugeordnet"
        )

    changed, fresh, dropped = diff.of("changed"), diff.of("new"), diff.of("dropped")
    places, cells = len(diff.prose), len(diff.cells) + len(diff.reshaped)
    rest = (
        "Buchtext und Tabellen sind unverändert."
        if not (places or cells)
        else f"Dazu hat sich der Buchtext an {_count_de(places, 'Stelle', 'Stellen')} "
        f"geändert und die Tabellen in {_count_de(cells, 'Zelle', 'Zellen')}."
    )
    out = [
        f"# Behnevis-Buch: {old.de()} → {new.de()}",
        "",
        f"{new.de()} hat {diff.unchanged_rules + len(changed) + len(fresh)} "
        f"Schreibregeln: {diff.unchanged_rules} unverändert, {len(changed)} "
        f"geändert, {len(fresh)} neu, {len(dropped)} gestrichen. {rest}",
        "",
    ]
    if diff.empty:
        out += ["Die beiden Fassungen sagen dasselbe.", ""]
    for title, items in (
        ("Geändert", changed),
        ("Neu", fresh),
        ("Gestrichen", dropped),
    ):
        if items:
            out += [f"**{title}:**", ""]
            out += [
                f"- Regel {c.number} (betrifft: {rule_areas(c.number)})" for c in items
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
        for cell in diff.cells:
            entry = tables.get(cell.table, {})
            out.append(
                f"- Tabelle {cell.table}, Zeile {cell.row}, Spalte {cell.column}: "
                f"«{cell.old or 'leer'}» → «{cell.new or 'leer'}» "
                f"(betrifft: {_areas_de(entry.get('areas', ['none']))})"
            )
        for table, before, after in diff.reshaped:
            out.append(f"- Tabelle {table}: Größe {before} → {after}")
        out.append("")
    out += [f"Die Liste für den Linguisten (Persisch): {report_name}", ""]
    return "\n".join(out)
