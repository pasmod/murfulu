"""The change lists for a new version of the word-formation rules.

Three readers, three forms, one source (a
:class:`~murfulu.rules.document.diff.DocumentDiff`):

* the **linguist** gets a list in Persian, one line per rule that changed:
  its number, then what it said before and what it says now, in short
  (:func:`lines_fa`, written as Markdown and as the Word file that gets
  forwarded by :mod:`.persian`);
* the **project lead** gets a short summary in German, and the next import
  every change as data (:mod:`murfulu.rules.document.report_de`).
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from murfulu.rules.document import realign
from murfulu.rules.document.diff import Change, DocumentDiff
from murfulu.rules.document.persian import Line, Version, fa_date, fa_digits, latin
from murfulu.rules.document.read import Rule

#: The linguist's own column names, in Persian.
FIELD_FA = {
    "table": "جدول",
    "affix": "وند",
    "attaches_to": "افزودن به",
    "produces": "برساخته",
    "examples": "نمونه‌ها",
}

#: The three tables by the headings the document gives them, in Persian.
TABLE_FA = {
    "prefixes": "واژه‌سازی با پیشوند",
    "suffixes": "واژه‌سازی با پسوند",
    "no_affix": "واژه‌سازی بی‌وند",
}


ORDINAL_FA = {2: "دومین", 3: "سومین", 4: "چهارمین"}

#: How many times, in words, for the counts a list names in a sentence.
TIMES_FA = {2: "دو", 3: "سه", 4: "چهار"}


def fa_key(key: str | None) -> str:
    """A rule's number in Persian: "46/2" → «۴۶ (دومین)»."""
    if key is None:
        return "بی‌شماره"
    number, _, occurrence = key.partition("/")
    if not occurrence:
        return fa_digits(number)
    nth = ORDINAL_FA.get(int(occurrence), f"{fa_digits(occurrence)}مین")
    return f"{fa_digits(number)} ({nth})"


def _words(examples: str) -> list[str]:
    return [w.strip() for w in re.split(r"[\n,/،]+", examples) if w.strip()]


def _field_change_fa(name: str, old: str, new: str) -> str:
    """One part of one rule, before and after, in short: «X» شد «Y»."""
    label = FIELD_FA[name]
    if name == "table":
        return f"{label}: «{TABLE_FA[old]}» شد «{TABLE_FA[new]}»"
    if not old.strip():
        return f"{label}: {latin(new)} (پیش‌تر خالی)"
    if not new.strip():
        return f"{label}: خالی شد (پیش‌تر {latin(old)})"
    if name == "examples":
        before, after = _words(old), _words(new)
        added = [w for w in after if w not in before]
        removed = [w for w in before if w not in after]
        if added or removed:
            parts = []
            if added:
                parts.append("افزوده شد " + "، ".join(latin(w) for w in added))
            if removed:
                parts.append("برداشته شد " + "، ".join(latin(w) for w in removed))
            return f"{label}: " + "، ".join(parts)
    return f"{label}: {latin(old)} شد {latin(new)}"


def _name_fa(rule: Rule, version: Version | None = None) -> str:
    """«دستور ۱۲۰», or for a row with no number, where it stands."""
    if rule.key is not None:
        return f"دستور {fa_key(rule.key)}"
    where = f" {version.fa()}" if version else ""
    return (
        f"ردیف {fa_digits(rule.position)} جدول «{TABLE_FA[rule.table]}»{where} "
        "(بی‌شماره)"
    )


def _describe_fa(rule: Rule) -> str:
    """What a rule says, in one line."""
    return "؛ ".join(
        f"{FIELD_FA[name]}: {latin(getattr(rule, name))}"
        for name in ("affix", "attaches_to", "produces", "examples")
    )


def _changed_line_fa(change: Change, realigned_to: Version | None = None) -> str:
    assert change.old is not None and change.new is not None
    old, new = change.old.fields(), change.new.fields()
    parts = [_field_change_fa(n, old[n], new[n]) for n in change.changed_fields]
    name = (
        realign.written_fa(change, realigned_to)
        if realigned_to
        else _name_fa(change.new)
    )
    return f"{name} ({latin(change.new.affix)}): " + "؛ ".join(parts)


def lines_fa(
    diff: DocumentDiff,
    old: Version,
    new: Version,
    *,
    in_use: bool = False,
    retired: Iterable[str] = (),
) -> list[Line]:
    """The linguist's change list, one line per rule that changed.

    ``in_use`` says the newer version already runs in the system (as version
    3 has since 2026-11-19), so the list asks for no confirmation. A diff
    matched by content although both versions are numbered names each rule by
    its fixed number and the document's (:mod:`.realign`); ``retired`` are
    numbers dropped earlier, which no new rule may take.
    """
    moved = new if diff.realigned else None
    counts = diff.counts()
    total = sum(1 for c in diff.changes if c.new is not None)
    real = [c for c in diff.of("changed") if not c.cosmetic]
    cosmetic = [c for c in diff.of("changed") if c.cosmetic]
    lines: list[Line] = [
        ("h1", "فهرست تغییرهای دستورهای واژه‌سازی"),
        ("p", f"از {old.fa()} به {new.fa()}"),
    ]

    def count(n: int, verb: str) -> str:
        # One rule takes the singular verb: «۱ دستور تازه است».
        return f"{fa_digits(n)} دستور {verb}" + ("‌اند" if n != 1 else " است")

    summary = (
        f"{new.fa()} {fa_digits(total)} دستور دارد. "
        f"{count(counts.get('unchanged', 0), 'بی‌تغییر مانده')}، "
        f"{count(len(real) + len(cosmetic), 'تغییر کرده')}"
        + (f" (در {fa_digits(len(cosmetic))} دستور تنها نوشتار)" if cosmetic else "")
        + f"، {count(counts.get('new', 0), 'تازه')} و "
        f"{count(counts.get('dropped', 0), 'کنار رفته')}."
    )
    lines.append(("p", summary))
    if diff.by_number:
        lines.append(
            (
                "p",
                "دستورها با شماره‌شان سنجیده شده‌اند: هر شماره همیشه همان دستور "
                "است، دستور تازه شمارهٔ آزاد بعدی را می‌گیرد و شمارهٔ دستوری که "
                "کنار رفته به دستور دیگری داده نمی‌شود.",
            )
        )
    elif moved:
        lines.append(realign.note_fa(diff, new, retired))
    else:
        lines.append(
            (
                "p",
                f"{old.fa()} هنوز شماره نداشت؛ از این رو دستورها با متنشان سنجیده "
                f"شده‌اند و شماره‌های این فهرست شماره‌های {new.fa()} است. "
                "از این نسخه به بعد هر شماره ثابت می‌ماند.",
            )
        )
    if in_use:
        lines.append(
            (
                "p",
                f"نسخهٔ {fa_digits(new.number)} از {fa_date(new.dated)} در سامانه "
                "به کار می‌رود. "
                "این فهرست نمونهٔ فهرستی است که از این پس پس از هر نسخهٔ تازه "
                "برای تأیید فرستاده می‌شود.",
            )
        )
    else:
        lines.append(
            (
                "p",
                "لطفاً فهرست را ببینید و بگویید که آیا همهٔ تغییرها همان است که "
                "خواسته بودید. تا تأیید شما، نسخهٔ تازه در سامانه به کار نمی‌رود.",
            )
        )

    def named(key: str | None) -> str:
        return realign.named_fa(diff, key, new) if moved else f"دستور {fa_key(key)}"

    flagged = diff.blocking
    unsure = realign.unsure_fa(diff, new) if moved else []
    if flagged or diff.duplicates or diff.repeats or unsure:
        lines.append(("h2", "نیازمند تصمیم شما"))
        lines += unsure
        for change in flagged:
            lines.append(("li", _flag_line_fa(change)))
        for number in diff.duplicates:
            carriers = [
                c.new
                for c in diff.changes
                if c.new is not None and c.new.number == number
            ]
            where = " و ".join(
                f"ردیف {fa_digits(r.position)} جدول «{TABLE_FA[r.table]}» "
                f"({latin(r.affix)})"
                for r in carriers
            )
            lines.append(
                (
                    "li",
                    f"شمارهٔ {fa_digits(number)} "
                    f"{TIMES_FA.get(len(carriers), fa_digits(len(carriers)))} بار "
                    f"آمده است: {where}. هر شماره تنها یک دستور است؛ دستور دوم "
                    "چه شماره‌ای باید داشته باشد؟",
                )
            )
        for first, later in diff.repeats:
            lines.append(
                (
                    "li",
                    f"{named(later)} درست همان {named(first)} است، "
                    "خانه به خانه. آیا یکی از آن دو باید برداشته شود؟",
                )
            )

    if real:
        lines.append(("h2", "دستورهای تغییرکرده"))
        lines += [("li", _changed_line_fa(c, moved)) for c in real]
    if diff.of("new"):
        lines.append(("h2", "دستورهای تازه"))
        fresh = realign.next_free(diff, retired)
        for change in diff.of("new"):
            assert change.new is not None
            name = _name_fa(change.new)
            if moved:
                name = f"{named(change.new.key)} (شمارهٔ ثابت: {fa_digits(fresh)})"
                fresh += 1
            lines.append(("li", f"{name}: {_describe_fa(change.new)}"))
    if diff.of("dropped"):
        lines.append(("h2", "دستورهای کنار رفته"))
        for change in diff.of("dropped"):
            assert change.old is not None
            text = f"{_name_fa(change.old, old)}: {_describe_fa(change.old)}"
            if change.resembles is not None and moved:
                text += f". شاید در {named(change.resembles.key)} آمده باشد"
            elif change.resembles is not None:
                text += (
                    f". شاید همان {_name_fa(change.resembles)} باشد که تغییر کرده است"
                )
            lines.append(("li", text))
    if cosmetic:
        lines.append(("h2", "تنها نوشتار تغییر کرده است"))
        lines.append(
            (
                "p",
                "در این دستورها تنها فاصله، نشانه‌گذاری یا حرف بزرگ و کوچک دیگر "
                "شده است، نه خود دستور.",
            )
        )
        lines += [("li", _changed_line_fa(c, moved)) for c in cosmetic]
    if moved:
        lines += realign.shifts_fa(diff, new)
    return lines


def _flag_line_fa(change: Change) -> str:
    old, new = change.old, change.new
    if change.kind == "renumbered":
        assert old is not None and new is not None
        return (
            f"{_name_fa(old)} ({latin(old.affix)}) اکنون با شمارهٔ "
            f"{fa_key(new.key)} آمده است. بنابر قرار، شمارهٔ هر دستور ثابت "
            f"می‌ماند؛ آیا این همان دستور {fa_key(old.key)} است؟"
        )
    if change.kind == "reused":
        assert new is not None
        return (
            f"شمارهٔ {fa_key(new.key)} اکنون دستور دیگری است: {_describe_fa(new)}. "
            "شمارهٔ یک دستور به دستور دیگری داده نمی‌شود؛ این دستور تازه شمارهٔ "
            "آزاد بعدی را می‌گیرد."
        )
    assert new is not None
    return (
        f"دستوری بی‌شماره در جدول «{TABLE_FA[new.table]}»: {_describe_fa(new)}. "
        "این دستور شمارهٔ آزاد بعدی را می‌گیرد."
    )
