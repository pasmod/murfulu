"""The change lists for a new version of the word-formation rules.

Three readers, three forms, one source (a
:class:`~murfulu.rules.document.diff.DocumentDiff`):

* the **linguist** gets a list in Persian, one line per rule that changed:
  its number, then what it said before and what it says now, in short
  (:func:`lines_fa`, written as Markdown by :func:`markdown_fa` and as a Word
  file by :func:`write_docx_fa`, which is what gets forwarded);
* the **project lead** gets a short summary in German, and the next import
  every change as data (:mod:`murfulu.rules.document.report_de`).

The linguist's own cell values are Latin (Behnevis) and stay as he wrote them.
Inside Persian text each is wrapped in a left-to-right isolate, so "-āne"
does not turn into "āne-" on a right-to-left line.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from murfulu.rules.document.diff import Change, DocumentDiff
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


MONTHS_FA = (
    "ژانویه",
    "فوریه",
    "مارس",
    "آوریل",
    "مه",
    "ژوئن",
    "ژوئیه",
    "اوت",
    "سپتامبر",
    "اکتبر",
    "نوامبر",
    "دسامبر",
)

ORDINAL_FA = {2: "دومین", 3: "سومین", 4: "چهارمین"}

#: How many times, in words, for the counts a list names in a sentence.
TIMES_FA = {2: "دو", 3: "سه", 4: "چهار"}


_DIGITS_FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

#: Left-to-right isolate and its end: a Latin value inside a Persian line.
LRI, PDI = "\u2066", "\u2069"

#: Left-to-right mark, for the Word file (see :func:`write_docx_fa`).
LRM = "\u200e"


@dataclass(frozen=True)
class Version:
    """One version of the document as a report names it."""

    number: int | str
    #: The date the document carries, ISO.
    dated: str

    def fa(self) -> str:
        """«نسخهٔ ۳ (۱۹ نوامبر ۲۰۲۶)»."""
        return f"نسخهٔ {fa_digits(self.number)} ({fa_date(self.dated)})"

    def date_de(self) -> str:
        """As in "19.11.2026"."""
        year, month, day = self.dated.split("-")
        return f"{int(day)}.{int(month)}.{year}"

    def de(self) -> str:
        """As in "Version 3 (19.11.2026)"."""
        return f"Version {self.number} ({self.date_de()})"


def fa_digits(value: object) -> str:
    """Western digits as Persian digits."""
    return str(value).translate(_DIGITS_FA)


def fa_date(iso: str) -> str:
    """``2026-11-19`` → «۱۹ نوامبر ۲۰۲۶»."""
    year, month, day = (int(part) for part in iso.split("-"))
    return f"{fa_digits(day)} {MONTHS_FA[month - 1]} {fa_digits(year)}"


def fa_key(key: str | None) -> str:
    """A rule's number in Persian: "46/2" → «۴۶ (دومین)»."""
    if key is None:
        return "بی‌شماره"
    number, _, occurrence = key.partition("/")
    if not occurrence:
        return fa_digits(number)
    nth = ORDINAL_FA.get(int(occurrence), f"{fa_digits(occurrence)}مین")
    return f"{fa_digits(number)} ({nth})"


def latin(text: str) -> str:
    """A cell value as written, quoted and isolated left to right."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return "(خالی)"
    # The quotation marks go inside the isolate: outside, on a right-to-left
    # line, a renderer mirrors them and the pair no longer closes.
    return f"{LRI}«{text}»{PDI}"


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


def _changed_line_fa(change: Change) -> str:
    assert change.old is not None and change.new is not None
    old, new = change.old.fields(), change.new.fields()
    parts = [_field_change_fa(n, old[n], new[n]) for n in change.changed_fields]
    head = f"{_name_fa(change.new)} ({latin(change.new.affix)})"
    return f"{head}: " + "؛ ".join(parts)


#: One line of a report: its kind ("h1", "h2", "p" or "li") and its text.
Line = tuple[str, str]


def lines_fa(
    diff: DocumentDiff, old: Version, new: Version, *, in_use: bool = False
) -> list[Line]:
    """The linguist's change list, one line per rule that changed.

    ``in_use`` says the newer version already runs in the system (as version
    3 has since 2026-11-19), so the list asks for no confirmation.
    """
    counts = diff.counts()
    total = sum(1 for c in diff.changes if c.new is not None)
    real = [c for c in diff.of("changed") if not c.cosmetic]
    cosmetic = [c for c in diff.of("changed") if c.cosmetic]
    lines: list[Line] = [
        ("h1", "فهرست تغییرهای دستورهای واژه‌سازی"),
        ("p", f"از {old.fa()} به {new.fa()}"),
    ]
    summary = (
        f"{new.fa()} {fa_digits(total)} دستور دارد. "
        f"{fa_digits(counts.get('unchanged', 0))} دستور بی‌تغییر مانده‌اند، "
        f"{fa_digits(len(real) + len(cosmetic))} دستور تغییر کرده‌اند"
        + (f" (در {fa_digits(len(cosmetic))} دستور تنها نوشتار)" if cosmetic else "")
        + f"، {fa_digits(counts.get('new', 0))} دستور تازه‌اند و "
        f"{fa_digits(counts.get('dropped', 0))} دستور کنار رفته‌اند."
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

    flagged = diff.blocking
    if flagged or diff.duplicates or diff.repeats:
        lines.append(("h2", "نیازمند تصمیم شما"))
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
                    f"دستور {fa_key(later)} درست همان دستور {fa_key(first)} است، "
                    "خانه به خانه. آیا یکی از آن دو باید برداشته شود؟",
                )
            )

    if real:
        lines.append(("h2", "دستورهای تغییرکرده"))
        lines += [("li", _changed_line_fa(c)) for c in real]
    if diff.of("new"):
        lines.append(("h2", "دستورهای تازه"))
        for change in diff.of("new"):
            assert change.new is not None
            lines.append(("li", f"{_name_fa(change.new)}: {_describe_fa(change.new)}"))
    if diff.of("dropped"):
        lines.append(("h2", "دستورهای کنار رفته"))
        for change in diff.of("dropped"):
            assert change.old is not None
            text = f"{_name_fa(change.old, old)}: {_describe_fa(change.old)}"
            if change.resembles is not None:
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
        lines += [("li", _changed_line_fa(c)) for c in cosmetic]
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


def markdown_fa(lines: list[Line]) -> str:
    """The Persian list as Markdown, for the repository."""
    out: list[str] = []
    for kind, text in lines:
        if kind == "h1":
            out += [f"# {text}", ""]
        elif kind == "h2":
            out += ["", f"## {text}", ""]
        elif kind == "li":
            out.append(f"- {text}")
        else:
            out += [text, ""]
    return "\n".join(out).rstrip() + "\n"


def write_docx_fa(lines: list[Line], path: Path) -> None:
    """The Persian list as a right-to-left Word file, the one to forward."""
    import docx
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    document = docx.Document()
    style = document.styles["Normal"]
    style.font.name = "Tahoma"
    style.element.rPr.rFonts.set(qn("w:cs"), "Tahoma")

    def _rtl_paragraph(paragraph: Any) -> None:
        properties = paragraph._p.get_or_add_pPr()
        properties.insert(0, OxmlElement("w:bidi"))

    def _add_runs(paragraph: Any, text: str) -> None:
        # Persian runs are right to left; a Latin value is its own run, left
        # to right, so Word lays out the line the way the isolates ask for.
        for piece in re.split(f"({LRI}.*?{PDI})", text):
            if not piece:
                continue
            if piece.startswith(LRI):
                # A left-to-right mark on each side holds a leading or
                # trailing hyphen to its Latin word; Word does not understand
                # the isolates everywhere.
                paragraph.add_run(f"{LRM}{piece[1:-1]}{LRM}")
            else:
                run = paragraph.add_run(piece)
                run._r.get_or_add_rPr().append(OxmlElement("w:rtl"))

    for kind, text in lines:
        if kind in ("h1", "h2"):
            paragraph = document.add_heading(level=1 if kind == "h1" else 2)
        elif kind == "li":
            paragraph = document.add_paragraph(style="List Bullet")
        else:
            paragraph = document.add_paragraph()
        _rtl_paragraph(paragraph)
        _add_runs(paragraph, text)
    path.parent.mkdir(parents=True, exist_ok=True)
    document.save(str(path))
