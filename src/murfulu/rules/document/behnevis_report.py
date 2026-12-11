"""The change lists for a new version of the Behnevis book.

The linguist gets a list in Persian (:func:`lines_fa`): each writing rule that
changed, by its number, with the lines it gained and lost; then the book's
other text and the tables. The project lead's German summary is
:mod:`.behnevis_summary`'s.
"""

from __future__ import annotations

import difflib
import re
from collections.abc import Mapping, Sequence

from murfulu.rules.document.behnevis import (
    BookDiff,
    CellChange,
    ProseChange,
    RuleChange,
)
from murfulu.rules.document.persian import Line, Version, fa_digits, latin

#: Arabic-script letters: a line holding one is Persian, else Latin.
_PERSIAN = re.compile(r"[؀-ۿ]")

#: The longest stretch of a line a list quotes.
_LONGEST = 300

#: How alike two paragraphs must be (word for word) to be shown as one edited.
_EDITED = 0.4

#: More edits than this in one paragraph read as a rewrite, not a list.
_MANY = 8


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
            if len(lost) + len(gained) > _MANY:
                # Rewritten more than edited: say so, the text is in the book.
                many = fa_digits(len(lost) + len(gained))
                phrases.append(f"{where}: بازنویسی شد ({many} جا)")
                continue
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


def rule_fa(number: str) -> str:
    """A writing rule's number for the linguist: «۳», «۳ (دومین)» for «3b»."""
    if number[-1:].isalpha():
        nth = {"b": "دومین", "c": "سومین", "d": "چهارمین"}.get(number[-1], number[-1])
        return f"{fa_digits(number[:-1])} ({nth})"
    return fa_digits(number)


def _rule_fa(change: RuleChange, moved: Mapping[str, str], old: Version) -> str:
    head = f"دستور {rule_fa(change.number)}"
    if change.old_number and change.old_number != change.number:
        head += f" (در {old.short_fa()}: {rule_fa(change.old_number)})"
    if change.kind == "from_text" and change.old and change.new:
        where = _chapter_fa(change.chapter or "")
        return f"{head}: پیش‌تر بندی از {where} بود، بی‌شماره؛ " + "؛ ".join(
            changes_fa(change.old.body(), change.new.body(), moved)
        )
    if change.kind == "to_text" and change.old:
        where = _chapter_fa(change.chapter or "")
        return f"{head}: اکنون بندی از {where} است، بی‌شماره: {quote(change.old.text)}"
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
    from_text = diff.of("from_text")
    total = diff.unchanged_rules + len(changed) + len(fresh) + len(from_text)
    counts = (
        f"{new.fa()} {fa_digits(total)} دستور نوشتن دارد: "
        f"{fa_digits(diff.unchanged_rules)} بی‌تغییر، "
        f"{fa_digits(len(changed))} تغییرکرده، {fa_digits(len(fresh))} تازه، "
    )
    if from_text:
        counts += f"{fa_digits(len(from_text))} برآمده از متن کتاب، "
    if diff.of("to_text"):
        counts += f"{fa_digits(len(diff.of('to_text')))} رفته به متن کتاب، "
    counts += (
        f"و {fa_digits(len(dropped))} کنار رفته. افزون بر آن، متن کتاب در "
        f"{fa_digits(len(diff.prose))} جا و جدول‌ها در "
        f"{fa_digits(len(diff.cells))} خانه یا ردیف تغییر کرده‌اند."
    )
    how = (
        "در این نسخه شمارهٔ دستورها جابه‌جا شده است؛ از این رو دستورها با "
        "متنشان سنجیده شده‌اند و شمارهٔ پیشین هر دستور کنار شمارهٔ تازه آمده است."
        if diff.by_content
        else "دستورهای نوشتن با شماره‌شان سنجیده شده‌اند، همچون دستورهای "
        "واژه‌سازی: شمارهٔ هر دستور ثابت می‌ماند."
    )
    lines: list[Line] = [
        ("h1", "فهرست تغییرهای بهنویسی فارسی"),
        ("p", f"از {old.fa()} به {new.fa()}"),
        ("p", counts),
        ("p", how),
    ]
    if not in_use:
        lines.append(
            (
                "p",
                "لطفاً فهرست را ببینید و بگویید که آیا همهٔ تغییرها همان است که "
                "خواسته بودید.",
            )
        )
    twice = [
        f"شمارهٔ {fa_digits(number)} دو بار آمده است: "
        + " و ".join(
            f"«{_short(' '.join(text.split()[:8]))} …»"
            for text in diff.twice.get(number, [])
        )
        + ". هر شماره تنها یک دستور است؛ دستور دوم چه شماره‌ای بگیرد؟"
        for number in diff.duplicates
    ]
    sections: list[tuple[str, list[str]]] = [
        ("نیازمند تصمیم شما", twice),
        (
            "دستورهای نوشتن که تغییر کرده‌اند",
            [_rule_fa(c, diff.moved, old) for c in changed],
        ),
        (
            "بندهایی از متن که اکنون دستور شماره‌دار شده‌اند",
            [_rule_fa(c, diff.moved, old) for c in from_text],
        ),
        ("دستورهای تازه", [_rule_fa(c, diff.moved, old) for c in fresh]),
        (
            "دستورهایی که اکنون بندی از متن کتاب‌اند",
            [_rule_fa(c, diff.moved, old) for c in diff.of("to_text")],
        ),
        ("دستورهای کنار رفته", [_rule_fa(c, diff.moved, old) for c in dropped]),
        (
            "دستورهایی که بی‌تغییر، اما با شمارهٔ تازه آمده‌اند",
            [_shift_fa(shift, old) for shift in diff.shifts()],
        ),
        ("متن کتاب", [_prose_fa(p) for p in diff.prose]),
        ("جدول‌ها", [_cell_fa(c) for c in diff.cells]),
    ]
    for heading, items in sections:
        if items:
            lines.append(("h2", heading))
            lines += [("li", item) for item in items]
    return lines


def _shift_fa(shift: tuple[str, str, str, str], old: Version) -> str:
    old_first, old_last, new_first, new_last = shift
    if old_first == old_last:
        return (
            f"دستور {rule_fa(old_first)} {old.short_fa()}: اکنون {rule_fa(new_first)}"
        )
    return (
        f"دستورهای {rule_fa(old_first)} تا {rule_fa(old_last)} {old.short_fa()}: "
        f"اکنون {rule_fa(new_first)} تا {rule_fa(new_last)}"
    )


def _cell_fa(c: CellChange) -> str:
    if c.column == 0:
        table, row = fa_digits(c.table), fa_digits(c.row)
        if c.new:
            return f"جدول {table}، ردیف تازهٔ {row}: {quote(c.new)}"
        return f"جدول {table}، ردیف {row} برداشته شد: {quote(c.old)}"
    return (
        f"جدول {fa_digits(c.table)}، ردیف {fa_digits(c.row)}، ستون "
        f"{fa_digits(c.column)}: "
        + (f"{quote(c.old)} شد " if c.old.strip() else "خالی بود، اکنون ")
        + (quote(c.new) if c.new.strip() else "خالی")
    )
