"""A version written before the numbers were fixed, matched by content.

The version of 2026-12-02 was written the day before the rule numbers were
fixed (DECISIONS 2026-12-03): rules were put in where they belong and every
number after them moved. Compared by number, nearly every rule would read as
renumbered. :func:`~murfulu.rules.document.diff.compare` with ``by_content``
matches such a version by what its rules say; this module tells the readers
what that means for the numbers:

* every rule keeps its **fixed number** (the older version's), and the number
  the new document writes stands beside it;
* a new rule gets the next free number, never the one the document gives it;
* a pair matched only by resemblance (:attr:`.diff.Change.unsure`) is shown
  for the linguist to confirm.
"""

from __future__ import annotations

from collections.abc import Iterable

from murfulu.rules.document.diff import Change, DocumentDiff, numeric
from murfulu.rules.document.persian import Line, Version, fa_digits, latin

#: A run of rules that moved together: fixed from, fixed to, the offset.
Shift = tuple[int, int, int]


def _matched(diff: DocumentDiff) -> list[Change]:
    pairs = [c for c in diff.of("unchanged", "changed") if c.old and c.new]
    return sorted(pairs, key=lambda c: numeric(c.old.key if c.old else None))


def shifts(diff: DocumentDiff) -> list[Shift]:
    """The runs of consecutive fixed numbers the document moved by the same step."""
    runs: list[Shift] = []
    for change in _matched(diff):
        assert change.old is not None and change.new is not None
        if "/" in (change.old.key or "") or "/" in (change.new.key or ""):
            continue
        fixed, offset = (
            numeric(change.old.key),
            numeric(change.new.key) - numeric(change.old.key),
        )
        if offset == 0:
            continue
        if runs and runs[-1][1] == fixed - 1 and runs[-1][2] == offset:
            runs[-1] = (runs[-1][0], fixed, offset)
        else:
            runs.append((fixed, fixed, offset))
    return runs


def next_free(diff: DocumentDiff, retired: Iterable[str] = ()) -> int:
    """The first number no rule has carried, in either version.

    The newer version's own numbers count too, as in the import
    (:func:`murfulu.rules.document.merge.merge`): a fixed number never equals one
    the document gives another rule.
    """
    used = [numeric(c.old.key) for c in diff.changes if c.old is not None]
    used += [numeric(c.new.key) for c in diff.changes if c.new is not None]
    return max([*used, *(numeric(n) for n in retired)], default=0) + 1


def _span_fa(first: int, last: int) -> str:
    if first == last:
        return f"دستور {fa_digits(first)}"
    return f"دستورهای {fa_digits(first)} تا {fa_digits(last)}"


def written_fa(change: Change, new: Version) -> str:
    """«دستور ۷۹ (در نسخهٔ ۴: ۸۲)»: the fixed number and the document's."""
    assert change.old is not None and change.new is not None
    head = f"دستور {fa_digits(change.old.key)}"
    if change.old.key == change.new.key:
        return head
    return f"{head} (در نسخهٔ {fa_digits(new.number)}: {fa_digits(change.new.key)})"


def _before_fixed(new: Version) -> bool:
    """Whether a version was written before the numbers were fixed (2026-12-03)."""
    return str(new.dated) < "2026-12-03"


def note_fa(diff: DocumentDiff, new: Version, retired: Iterable[str] = ()) -> Line:
    """Why the list names two numbers for a rule."""
    why = (
        f"{new.fa()} پیش از قرار ۳ دسامبر دربارهٔ شماره‌های ثابت نوشته شده "
        "است و در آن بیشتر شماره‌ها جابه‌جا شده‌اند."
        if _before_fixed(new)
        else f"{new.fa()} شماره‌ها را مانند نسخهٔ پیشین می‌نویسد، که با "
        "شماره‌های ثابت یکی نیستند."
    )
    return (
        "p",
        f"{why} از این رو دستورها با "
        "متنشان سنجیده شده‌اند، نه با شماره‌شان. هر دستور شمارهٔ ثابت پیشین "
        f"خود را نگه می‌دارد و شمارهٔ نسخهٔ {fa_digits(new.number)} کنار آن "
        "آمده است. دستور تازه شمارهٔ آزاد بعدی را می‌گیرد، یعنی "
        f"{fa_digits(next_free(diff, retired))} و پس از آن.",
    )


def shifts_fa(diff: DocumentDiff, new: Version) -> list[Line]:
    """Which runs of rules the document moved, and by how much."""
    lines: list[Line] = [
        ("h2", f"شماره‌هایی که در نسخهٔ {fa_digits(new.number)} جابه‌جا شده‌اند")
    ]
    for first, last, offset in shifts(diff):
        lines.append(
            (
                "li",
                f"{_span_fa(first, last)}: در نسخهٔ {fa_digits(new.number)} با "
                f"شمارهٔ {fa_digits(first + offset)}"
                + (f" تا {fa_digits(last + offset)}" if last != first else ""),
            )
        )
    return lines


def named_fa(diff: DocumentDiff, rule_key: str | None, new: Version) -> str:
    """A rule of the newer version by its fixed number, or as a new rule."""
    fixed = diff.fixed_key(rule_key)
    if fixed is None:
        return f"دستور تازه‌ای که در نسخهٔ {fa_digits(new.number)} شمارهٔ " + (
            f"{fa_digits(rule_key)} دارد"
        )
    for change in diff.of("unchanged", "changed"):
        if change.old is not None and change.old.key == fixed:
            return written_fa(change, new)
    return f"دستور {fa_digits(fixed)}"


def unsure_fa(diff: DocumentDiff, new: Version) -> list[Line]:
    """One question per pair matched only by resemblance."""
    return [
        (
            "li",
            f"{written_fa(c, new)}: این دو را به خاطر همانندی یک دستور گرفتیم "
            f"({latin(c.old.affix)} و {latin(c.new.affix)}). آیا درست است؟",
        )
        for c in diff.of("changed")
        if c.unsure and c.old is not None and c.new is not None
    ]


def numbers_de(
    diff: DocumentDiff, new: Version, retired: Iterable[str] = ()
) -> list[str]:
    """The same for the project lead, in German."""
    lines = [
        (
            f"{new.de()} entstand vor der Abmachung vom 3.12. über feste Nummern "
            "und verschiebt die meisten Nummern."
            if _before_fixed(new)
            else f"{new.de()} schreibt die Nummern wie die Version davor, die "
            "nicht die festen sind."
        )
        + " Das Werkzeug hat die Regeln deshalb "
        "nach ihrem Inhalt zugeordnet. Jede Regel behält ihre feste Nummer; die "
        f"Nummer im Dokument steht daneben. Neue Regeln bekommen ab "
        f"{next_free(diff, retired)} die nächste freie Nummer.",
        "",
        "**Verschobene Nummern (feste Nummer → Nummer im Dokument):**",
        "",
    ]
    for first, last, offset in shifts(diff):
        span = f"{first}" if first == last else f"{first}–{last}"
        moved = (
            f"{first + offset}"
            if first == last
            else (f"{first + offset}–{last + offset}")
        )
        lines.append(f"- {span} → {moved}")
    unsure = [c for c in diff.of("changed") if c.unsure and c.old and c.new]
    if unsure:
        lines += [
            "",
            "**Nur nach Ähnlichkeit zugeordnet, der Linguist bestätigt:**",
            "",
        ]
        lines += [
            f"- Regel {c.old.key} = Nummer {c.new.key} im Dokument "
            f"({c.old.affix} / {c.new.affix})"
            for c in unsure
            if c.old and c.new
        ]
    return [*lines, ""]
