"""Sample texts in automatic Behnevis, for the linguist to read.

The linguist sent version 1 of the Behnevis book on 2026-12-03 "to be
applied", and asked to see it on sample texts before going through them
together. This module lays such texts out: each line in Persian script, the
same line as the system writes it in Behnevis (:mod:`.serve` reads the
words, :mod:`.writing` applies the book's writing rules), and under it every
word the system is not sure of — its reading below the *sure* level, or a
writing rule that needs a person — with the rule's number where there is one.

``tools/behnevis_sample.py`` runs it and writes the Word file for the
linguist (Persian, right to left) and a German summary for the project lead.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from murfulu.behnevis import gold, writing
from murfulu.behnevis.serve import MID, SURE
from murfulu.behnevis.transcribe import key
from murfulu.rules.document.behnevis_report import rule_fa
from murfulu.rules.document.persian import LRI, LRM, PDI, fa_digits, latin


@dataclass
class Mark:
    """One word the system is not sure of, and why."""

    fa: str
    written: str
    #: The reading's confidence, where it is below the *mid* level (unsure).
    confidence: float | None
    #: Other readings the transcriber offered, likeliest first.
    others: list[str]
    notes: list[writing.Note]

    def fa_text(self, rules: writing.Rules) -> str:
        """The mark as the linguist reads it, in Persian."""
        reasons: list[str] = []
        if self.confidence is not None:
            reason = f"خوانش نامطمئن ({fa_digits(round(self.confidence * 100))}٪)"
            if self.others:
                reason += "، شاید " + "، ".join(latin(o) for o in self.others[:2])
            reasons.append(reason)
        for note in self.notes:
            said = rules.notes.get(note.what, {}).get("fa", note.what)
            number = rule_fa(writing.shown(note.rule)) if note.rule else ""
            reasons.append(f"دستور {number}: {said}" if note.rule else said)
        shown = latin(self.written) if self.written else "(پیوسته)"
        return f"«{self.fa}» ← {shown}: " + "؛ ".join(reasons)


@dataclass
class SampleLine:
    """A line: Persian, Behnevis as pieces (text, mark number or None), marks."""

    fa: str
    pieces: list[tuple[str, int | None]]
    marks: list[Mark]
    words: int
    notes: list[writing.Note] = field(default_factory=list)
    #: Words read at the *mid* level: likely, not marked.
    mid: int = 0

    def latin_text(self, marked: str = "{}") -> str:
        """The Behnevis line; ``marked`` formats a marked word with its number."""
        return " ".join(
            marked.format(text, fa_digits(n)) if n is not None else text
            for text, n in self.pieces
        )


@dataclass
class SampleText:
    """One text of the sample: where it is from, and its lines."""

    heading: str
    lines: list[SampleLine]


@dataclass
class GoldShown:
    """One of the linguist's own examples, the system's line beside it."""

    fa: str
    compared: gold.Comparison

    def notes_fa(self) -> list[str]:
        """Each difference as the linguist reads it, in Persian."""
        return [
            f"{fa_digits(n)}. شما {latin(theirs)}، سامانه {latin(ours)}: "
            + gold.LABELS_FA[verdict]
            for n, (theirs, ours, verdict) in enumerate(self.compared.differences(), 1)
        ]


#: The colours of a difference, and of the linguist's own line.
_DIFFERENT = (0xB0, 0x30, 0x00)
_THEIRS = (0x1B, 0x6E, 0x3A)


def lay_out_line(
    line: dict[str, Any], *, verse: bool, start: bool, known: Any, **asked: Any
) -> SampleLine:
    """One annotated line (:func:`.serve.annotate`) as the sample shows it.

    ``asked`` carries the rest of what the writing rules ask of the model
    (``verb``, ``classes``, ``participle``; :func:`.serve.knowing`), so the
    sample writes as the reading screen does.
    """
    every = line.get("words") or []
    pieces = writing.write(
        [
            (
                w["fa"],
                w.get("after", ""),
                key(w["s"]) if w.get("s") else None,
                (w.get("auto") or {}).get("latin") if w.get("s") else None,
                (w.get("auto") or {}).get("split") if w.get("s") else None,
            )
            for w in every
        ],
        verse=verse,
        start=start,
        known=known,
        **asked,
    )
    # A word joined into a neighbour hands its doubt to the word it joined.
    doubt: list[dict[str, Any] | None] = [None] * len(pieces)
    for i, (word, piece) in enumerate(zip(every, pieces, strict=True)):
        auto = word.get("auto")
        if not auto or auto["confidence"] >= MID:
            continue
        target = i
        if not piece.written:
            step = 1 if (piece.spelling or "") in _BEFORE else -1
            target = i + step
            while 0 <= target < len(pieces) and not pieces[target].written:
                target += step
            target = min(max(target, 0), len(pieces) - 1)
        if doubt[target] is None or auto["confidence"] < doubt[target]["confidence"]:  # type: ignore[index]
            doubt[target] = {**auto, "fa": word["fa"]}
    shown: list[tuple[str, int | None]] = []
    marks: list[Mark] = []
    for i, (word, piece) in enumerate(zip(every, pieces, strict=True)):
        if not piece.written:
            continue
        unsure = doubt[i]
        if unsure is not None or piece.open:
            others = [c for c, _ in (unsure or {}).get("candidates", [])[1:]]
            marks.append(
                Mark(
                    word["fa"],
                    piece.written,
                    unsure["confidence"] if unsure else None,
                    others,
                    piece.open,
                )
            )
            shown.append((piece.written + piece.after, len(marks)))
        else:
            shown.append((piece.written + piece.after, None))
    fa = " ".join(w["fa"] + w.get("after", "") for w in every)
    counted = sum(1 for w in every if w.get("s"))
    notes = [note for piece in pieces for note in piece.notes]
    mid = sum(
        1 for w in every if w.get("auto") and MID <= w["auto"]["confidence"] < SURE
    )
    return SampleLine(fa, shown, marks, counted, notes, mid)


#: Words that join the word after them (a prefix, a marker before a pronoun).
_BEFORE = frozenset({"می", "همی", "نمی", "به", "از", "برای", "بر", "فرو", "فرا", "در"})


def summary(texts: Sequence[SampleText]) -> dict[str, Any]:
    """The counts the German summary gives."""
    lines = [line for text in texts for line in text.lines]
    marks = [mark for line in lines for mark in line.marks]
    applied: Counter[str] = Counter()
    left: Counter[str] = Counter()
    for line in lines:
        for note in line.notes:
            (applied if note.done else left)[note.rule or "–"] += 1
    return {
        "per_text": [
            {
                "heading": text.heading,
                "words": sum(line.words for line in text.lines),
                "unsure": sum(
                    1
                    for line in text.lines
                    for m in line.marks
                    if m.confidence is not None
                ),
                "open_rule": sum(
                    1 for line in text.lines for m in line.marks if m.notes
                ),
            }
            for text in texts
        ],
        "mid": sum(line.mid for line in lines),
        "texts": len(texts),
        "lines": len(lines),
        "words": sum(line.words for line in lines),
        "marked": len(marks),
        "unsure_reading": sum(1 for m in marks if m.confidence is not None),
        "open_rule": sum(1 for m in marks if m.notes),
        "applied": dict(sorted(applied.items(), key=lambda kv: -kv[1])),
        "left": dict(sorted(left.items(), key=lambda kv: -kv[1])),
    }


#: A section of the linguist's own examples: its heading, its paragraphs, and
#: the examples in groups (a rule, a poem), each with its heading.
Examples = tuple[str, Sequence[str], Sequence[tuple[str, Sequence[GoldShown]]]]


def markdown(
    texts: Sequence[SampleText],
    intro: Sequence[str],
    rules: writing.Rules,
    closing: Sequence[str] = (),
    examples: Sequence[Examples] = (),
) -> str:
    """The sample as Markdown; ``closing`` starts with its heading.

    ``examples`` come first, before the texts: the linguist's own lines.
    """
    out = ["# بهنویسیِ خودکار بر پایهٔ نسخهٔ ۲", ""]
    out += [*(p for para in intro for p in (para, ""))]
    for heading, paragraphs, shown in examples:
        out += [f"## {heading}", "", *(p for para in paragraphs for p in (para, ""))]
        for group, lines in shown:
            out += [f"### {group}", ""]
            for one in lines:
                ours = " ".join(f"**{t}**" if v else t for t, v in one.compared.system)
                theirs = " ".join(
                    f"**{t}**" if v else t for t, v in one.compared.linguist
                )
                out += [one.fa, "", ours, "", f"*{theirs}*", ""]
                out += [*one.notes_fa(), ""]
    for text in texts:
        out += [f"## {text.heading}", ""]
        for line in text.lines:
            out += [line.fa, "", line.latin_text("**{}**^{}^"), ""]
            out += [
                f"{fa_digits(n)}. {m.fa_text(rules)}"
                for n, m in enumerate(line.marks, 1)
            ]
            out.append("")
    if closing:
        out += [
            f"## {closing[0]}",
            "",
            *(p for para in closing[1:] for p in (para, "")),
        ]
    return re.sub(f"[{LRI}{PDI}]", "", "\n".join(out)).rstrip() + "\n"


def write_docx(
    texts: Sequence[SampleText],
    intro: Sequence[str],
    rules: writing.Rules,
    path: Path,
    closing: Sequence[str] = (),
    examples: Sequence[Examples] = (),
) -> None:
    """The sample as a Word file: Persian right to left, Behnevis left to right."""
    import docx
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    document = docx.Document()
    normal = document.styles["Normal"]
    normal.font.name = "Tahoma"
    normal.element.rPr.rFonts.set(qn("w:cs"), "Tahoma")

    def rtl(paragraph: Any, text: str, size: float | None = None) -> None:
        paragraph._p.get_or_add_pPr().insert(0, OxmlElement("w:bidi"))
        for part in re.split(f"({LRI}.*?{PDI})", text):
            if not part:
                continue
            if part.startswith(LRI):
                run = paragraph.add_run(f"{LRM}{part[1:-1]}{LRM}")
            else:
                run = paragraph.add_run(part)
                run._r.get_or_add_rPr().append(OxmlElement("w:rtl"))
            if size:
                run.font.size = Pt(size)
                run._r.get_or_add_rPr().append(_size_cs(size))

    def _size_cs(size: float) -> Any:
        element = OxmlElement("w:szCs")
        element.set(qn("w:val"), str(int(size * 2)))
        return element

    def tight(paragraph: Any) -> Any:
        paragraph.paragraph_format.space_after = Pt(2)
        return paragraph

    def ltr(tokens: Sequence[tuple[str, str | None]], colour: Any = None) -> None:
        paragraph = tight(document.add_paragraph())
        for i, (token, verdict) in enumerate(tokens):
            run = paragraph.add_run(("" if i == 0 else " ") + token)
            run.font.size = Pt(12)
            run.bold = verdict is not None
            if verdict is not None:
                run.font.color.rgb = RGBColor(*_DIFFERENT)
            elif colour:
                run.font.color.rgb = RGBColor(*colour)

    rtl(document.add_heading(level=1), "بهنویسیِ خودکار بر پایهٔ نسخهٔ ۲")
    for paragraph in intro:
        rtl(document.add_paragraph(), paragraph)
    for heading, paragraphs, shown in examples:
        rtl(document.add_heading(level=2), heading)
        for paragraph in paragraphs:
            rtl(document.add_paragraph(), paragraph)
        for group, lines in shown:
            rtl(document.add_heading(level=3), group)
            for one in lines:
                fa = document.add_paragraph()
                fa.paragraph_format.space_before = Pt(8)
                rtl(tight(fa), one.fa, 13)
                ltr(one.compared.system)
                ltr(one.compared.linguist, _THEIRS)
                for note in one.notes_fa():
                    rtl(tight(document.add_paragraph()), note, 9)
    for text in texts:
        rtl(document.add_heading(level=2), text.heading)
        for line in text.lines:
            rtl(document.add_paragraph(), line.fa, 13)
            behnevis = document.add_paragraph()
            for i, (written, number) in enumerate(line.pieces):
                run = behnevis.add_run(("" if i == 0 else " ") + written)
                run.font.size = Pt(12)
                if number is not None:
                    run.bold = True
                    run.font.color.rgb = RGBColor(0xB0, 0x30, 0x00)
                    mark = behnevis.add_run(fa_digits(number))
                    mark.font.superscript = True
                    mark.font.color.rgb = RGBColor(0xB0, 0x30, 0x00)
            for n, m in enumerate(line.marks, 1):
                rtl(document.add_paragraph(), f"{fa_digits(n)}. {m.fa_text(rules)}", 9)
    if closing:
        rtl(document.add_heading(level=2), closing[0])
        for paragraph in closing[1:]:
            rtl(document.add_paragraph(), paragraph)
    document.save(str(path))
