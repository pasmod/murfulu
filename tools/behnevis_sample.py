"""Sample texts in automatic Behnevis, for the linguist (version 1 of the book).

The linguist sent version 1 of the Behnevis book on 2026-12-03 to be applied,
and asked to see it on sample texts first. This writes a few texts of
different kinds from the corpus as the system writes them now
(``murfulu.behnevis.sample``):

    python tools/behnevis_sample.py DOCUMENTS.json [--out DIR]

``DOCUMENTS.json`` is a list of the corpus documents named in ``SAMPLE``, as
the search index stores them (``document_id``, ``units`` …); on the local
stack, export them from the api container. ``MURFULU_BEHNEVIS_PATH`` and
``MURFULU_LEXICON_PATH`` name the model and the lexicon, as for the api; the
metre labels beside the model are used where they exist.

Writes into ``--out`` (default ``build/behnevis-sample``): the linguist's file
in Persian (``sample.fa.docx`` and ``.fa.md``), the project lead's summary in
German (``summary.de.md``) and every line as data (``sample.json``).
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from murfulu.behnevis import serve, writing
from murfulu.behnevis.sample import (
    SampleText,
    lay_out_line,
    markdown,
    summary,
    write_docx,
)
from murfulu.rules.document.persian import fa_digits
from murfulu.search.texts import lay_out

#: (document, the units shown, the heading the linguist reads).
SAMPLE: list[tuple[str, list[int], str]] = [
    (
        "ganjoor:saadi:41293",
        [1, 2, 6, 7, 8],
        "سعدی، گلستان، دیباچه: نثر آمیخته با شعر (سدهٔ هفتم)",
    ),
    ("ganjoor:hafez:2384", [0, 1, 2, 3, 4], "حافظ، غزل ۲۵۵: غزل کلاسیک (پنج بیت)"),
    (
        "ganjoor:beyhaghi:140770",
        [5],
        "بیهقی، تاریخ بیهقی، بر دار کردن حسنک: نثر تاریخی (سدهٔ پنجم)",
    ),
    (
        "ganjoor:iraj:86538",
        list(range(8)),
        "ایرج میرزا، قلب مادر: شعر سدهٔ بیستم، با زبانی نزدیک به گفتار امروز",
    ),
]

INTRO = [
    "این فایل دستورهای نوشتن نسخهٔ ۱ را، آن‌گونه که سامانه اکنون به کار می‌برد، "
    "روی چند متن نمونه نشان می‌دهد. زیر هر سطر فارسی همان سطر به بهنویس آمده است. "
    "هیچ‌چیز در آن دستی درست نشده است: این خروجیِ خودِ سامانه است.",
    "واژه‌هایی که سامانه درباره‌شان مطمئن نیست، پررنگ و شماره‌دار آمده‌اند و زیر سطر "
    "گفته شده چرا: یا خوانشِ خودِ واژه نامطمئن است، یعنی سامانه کمتر از ۷۰ درصد "
    "به آن اطمینان دارد (با درصد و خوانش‌های دیگری که در نظر داشت)، یا دستوری از "
    "نسخهٔ ۱ هست که سامانه به‌تنهایی نمی‌تواند درباره‌اش تصمیم بگیرد (با شمارهٔ "
    "دستور). واژه‌های بی‌نشان را سامانه دست‌کم ۷۰ درصد درست می‌داند؛ این هم به "
    "معنای درستیِ آن‌ها نیست.",
    "سامانه این دستورها را به کار می‌برد: ۳ (دومین) و ۲۴ (نویسهٔ بزرگ آغاز "
    "واژه‌چین؛ در شعر تنها آغاز شعر و پس از نقطه)، ۴ (پیشوندِ کارواژه)، ۸، ۱۴ و ۲۰ "
    "(پسوندهای جدا نوشته‌شده)، ۱۰ («را»)، ۱۱ (نشانگر و جانام)، ۱۳ (پیش‌واژه با é)، "
    "۱۷ (کسرهٔ اضافه)، ۱۸ (فهرستِ ناروشن‌واژه‌ها) و ۲۳ (پیوندگرهای ترکیبی).",
    "آنچه سامانه هنوز نمی‌کند: کسرهٔ اضافه را تنها جایی می‌نویسد که در متن فارسی "
    "نوشته شده است، پس بیشترِ اضافه‌ها در این نمونه‌ها نیامده‌اند. درنگ‌نشان‌ها "
    "(دستور ۱۹) همان‌اند که در متن گنجور آمده‌اند و سامانه چیزی نمی‌افزاید. "
    "خوانشِ خودِ هر واژه، از جمله «ˈ» برای ع و ء (دستور ۳)، از بانک واژه‌ها "
    "می‌آید و این فایل آن را تغییر نمی‌دهد.",
    "متن‌ها از پیکرهٔ گنجور برگزیده شده‌اند. پیکره متن نثر امروزی ندارد؛ شعر "
    "ایرج میرزا به جای زبانِ نزدیک به امروز آمده است.",
]

QUESTIONS = [
    "شمارهٔ ۳ دو بار آمده است (ع و ء، و نویسهٔ بزرگ). در این فایل دومی "
    "«۳ (دومین)» نامیده شده است. کدام شمارهٔ تازه را می‌گیرد؟",
    "دستور ۲۴ برای درنگ‌نشان (ویرگول) به «دستور ۱۷» برمی‌گردد؛ در نسخهٔ ۱ "
    "درنگ‌نشان دستور ۱۹ است. آیا ۱۹ منظور است؟",
    "«ای» ندایی: دستور ۱۲ «Eydust» را پیوسته می‌نویسد، نمونه‌های دستور ۲۴ "
    "«ey Del» و «ey Dust» را جدا. کدام درست است؟",
    "اضافه پس از «ه» پایانی: دستورهای ۸، ۱۷ و ۲۰ «Xāneé» می‌نویسند، دستورهای ۲۳ "
    "و ۲۴ «Xāneyé». سامانه اکنون «Xāneé» می‌نویسد. کدام درست است؟",
    "جمله‌های عربی در متن فارسی (آیه، حدیث، مَثَل؛ نمونه در متن بیهقی): نسخهٔ ۱ "
    "دستوری برایشان ندارد و سامانه آن‌ها را چون واژهٔ فارسی می‌خواند. چگونه "
    "نوشته شوند؟",
]


def _texts(documents: dict[str, dict[str, Any]]) -> list[SampleText]:
    transcriber = serve.loaded()
    if transcriber is None:
        raise SystemExit("no model: set MURFULU_BEHNEVIS_PATH and MURFULU_LEXICON_PATH")
    texts: list[SampleText] = []
    for document_id, wanted, heading in SAMPLE:
        source = documents[document_id]
        units, _, _ = lay_out(source, 0, max(wanted) + 1)
        units = [unit for unit in units if unit["index"] in wanted]
        serve.annotate(units, transcriber, serve.metre_of(document_id))
        lines = []
        for unit in units:
            verse = unit.get("kind") in ("couplet", "half")
            for number, line in enumerate(unit.get("lines") or []):
                if not line.get("words"):
                    continue
                start = number == 0 and (not verse or unit["index"] == 0)
                lines.append(
                    lay_out_line(
                        line,
                        verse=verse,
                        start=start,
                        known=lambda spelling: spelling in transcriber.bank,
                    )
                )
        texts.append(SampleText(heading, lines))
    return texts


def _summary_de(texts: list[SampleText], counts: dict[str, Any]) -> str:
    rules = writing.load()
    out = [
        "# Automatisches Behnevis nach Version 1: Beispieltexte",
        "",
        f"{counts['texts']} Texte, {counts['lines']} Zeilen, {counts['words']} Wörter. "
        f"Markiert: {counts['marked']} Wörter; davon {counts['unsure_reading']} mit "
        f"unsicherer Lesung (unter 70 % Konfidenz, die Stufe *unsure* des "
        f"Leseschirms) und {counts['open_rule']} mit einer Schreibregel, die das "
        "System nicht allein entscheiden kann. Weitere "
        f"{counts['mid']} Wörter liegen auf der mittleren Stufe (70–90 %) und sind "
        "nicht markiert.",
        "",
        "| Text | Wörter | unsichere Lesung | offene Regel |",
        "|---|---:|---:|---:|",
        *(
            f"| {t['heading']} | {t['words']} | {t['unsure']} | {t['open_rule']} |"
            for t in counts["per_text"]
        ),
        "",
        "## Angewandte Regeln (Anzahl Stellen)",
        "",
    ]
    out += [f"- Regel {rule}: {n}" for rule, n in counts["applied"].items()]
    out += ["", "## Offene Regelentscheidungen (Anzahl Stellen)", ""]
    reasons: Counter[str] = Counter()
    for text in texts:
        for line in text.lines:
            for note in line.notes:
                if not note.done:
                    said = rules.notes.get(note.what, {}).get("de", note.what)
                    reasons[f"Regel {note.rule or '–'}: {said}"] += 1
    out += [f"- {reason}: {n}" for reason, n in reasons.most_common()]
    out += ["", "## Die unsichersten Lesungen", ""]
    marks = [m for t in texts for line in t.lines for m in line.marks if m.confidence]
    for mark in sorted(marks, key=lambda m: m.confidence or 0)[:15]:
        others = ", ".join(mark.others[:2])
        out.append(
            f"- {mark.fa} → {mark.written} ({round((mark.confidence or 0) * 100)} %"
            + (f"; sonst {others})" if others else ")")
        )
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("documents", type=Path)
    parser.add_argument("--out", type=Path, default=Path("build/behnevis-sample"))
    args = parser.parse_args(argv)
    raw = json.loads(args.documents.read_text(encoding="utf-8"))
    texts = _texts({doc["document_id"]: doc for doc in raw})
    rules = writing.load()
    counts = summary(texts)
    closing = ["پرسش‌ها", *(f"{fa_digits(n)}. {q}" for n, q in enumerate(QUESTIONS, 1))]
    args.out.mkdir(parents=True, exist_ok=True)
    write_docx(texts, INTRO, rules, args.out / "sample.fa.docx", closing)
    (args.out / "sample.fa.md").write_text(
        markdown(texts, INTRO, rules, closing), encoding="utf-8"
    )
    (args.out / "summary.de.md").write_text(_summary_de(texts, counts), "utf-8")
    data = {
        "counts": counts,
        "texts": [
            {
                "heading": t.heading,
                "lines": [
                    {
                        "fa": line.fa,
                        "behnevis": line.latin_text(),
                        "marks": [
                            {
                                "fa": m.fa,
                                "written": m.written,
                                "confidence": m.confidence,
                                "others": m.others,
                                "rules": [n.as_dict() for n in m.notes],
                            }
                            for m in line.marks
                        ],
                    }
                    for line in t.lines
                ],
            }
            for t in texts
        ],
    }
    (args.out / "sample.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(json.dumps(counts, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
