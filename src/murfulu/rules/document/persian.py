"""Persian text for the linguist: dates, digits, Latin inside it, and the files.

Shared by the change lists of both rule documents (:mod:`.report_fa` for the
word-formation rules, :mod:`.behnevis` for the Behnevis rules). The linguist's
own values are Latin (Behnevis) and stay as he wrote them; inside Persian text
each is wrapped in a left-to-right isolate, so "-āne" does not turn into
"āne-" on a right-to-left line.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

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
    #: The linguist's own name for the version, where it differs from the
    #: project's number: «پیش‌نویس ۳», «نسخه ۱». What the linguist reads uses it.
    label: str | None = None

    def short_fa(self) -> str:
        """«نسخهٔ ۳», or the linguist's own name for it."""
        if self.label:
            return self.label.replace("نسخه ", "نسخهٔ ")
        return f"نسخهٔ {fa_digits(self.number)}"

    def fa(self) -> str:
        """«نسخهٔ ۳ (۱۹ نوامبر ۲۰۲۶)»."""
        return f"{self.short_fa()} ({fa_date(self.dated)})"

    def date_de(self) -> str:
        """As in "19.11.2026"."""
        year, month, day = self.dated.split("-")
        return f"{int(day)}.{int(month)}.{year}"

    def de(self) -> str:
        """As in "Version 3 (19.11.2026)", with the linguist's name beside it."""
        if self.label:
            return f"Version {self.number} = «{self.label}» ({self.date_de()})"
        return f"Version {self.number} ({self.date_de()})"


def fa_digits(value: object) -> str:
    """Western digits as Persian digits."""
    return str(value).translate(_DIGITS_FA)


def fa_date(iso: str) -> str:
    """``2026-11-19`` → «۱۹ نوامبر ۲۰۲۶»."""
    year, month, day = (int(part) for part in iso.split("-"))
    return f"{fa_digits(day)} {MONTHS_FA[month - 1]} {fa_digits(year)}"


def latin(text: str) -> str:
    """A cell value as written, quoted and isolated left to right."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return "(خالی)"
    # The quotation marks go inside the isolate: outside, on a right-to-left
    # line, a renderer mirrors them and the pair no longer closes.
    return f"{LRI}«{text}»{PDI}"


#: One line of a report: its kind ("h1", "h2", "p" or "li") and its text.
Line = tuple[str, str]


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
