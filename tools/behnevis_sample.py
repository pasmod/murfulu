"""Sample texts in automatic Behnevis, for the linguist (version 1 of the book).

The linguist sent version 1 of the Behnevis book on 2026-12-03 to be applied,
and asked to see it on sample texts first. This writes a few texts of
different kinds from the corpus as the system writes them now
(``murfulu.behnevis.sample``):

    python tools/behnevis_sample.py DOCUMENTS.json [DOCUMENTS.json …] [--out DIR]

The file opens with the linguist's own examples (``rules/behnevis_gold.yaml``,
``murfulu.behnevis.gold``): the system's line beside the linguist's, the
differences marked. ``DOCUMENTS.json`` is a list of corpus documents, as the
search index stores them (``document_id``, ``units`` …): those named in
``SAMPLE``, and the poems the examples name; on the local stack, export them
from the api container. ``MURFULU_BEHNEVIS_PATH`` and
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

from murfulu.behnevis import gold, gold_read, serve, writing
from murfulu.behnevis.sample import (
    Examples,
    GoldShown,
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
    "«به» با جانام: در دستور ۱۸ «Be man begu» جدا آمده است، در دستور ۱۹ "
    "«beman dāde budi» و «bešomā goft» پیوسته، و دستور ۱۱ «به» را به جانام "
    "می‌پیوندد. کدام درست است؟",
    "«az in Ruy»: در فهرست دستور ۲۳ «azinruy» پیوسته آمده است، اما دستور ۲۱ و "
    "نمونهٔ «U bimār bud, az in Ruy dar Xāne mānd.» آن را جدا می‌نویسند. سامانه "
    "اکنون آن را پیوسته می‌نویسد. کی پیوسته است و کی جدا؟",
    "«Bārf» دو بار در دستور ۲۳ آمده است («Ānčonān Bārf bārid»). آیا «Barf» "
    "منظور است؟ در این فایل این واژه شمرده نشده است.",
    "نام‌هایی که در نمونه‌های شما کوچک آمده‌اند: «Ruzí do bār varzeš mikonam»، "
    "«Hafteí se ruz kār mikonam»، «darāmad dāram»، «sad hezār tumān»، «anjām "
    "midaham». آیا بخشِ نامیِ کارواژه‌های ترکیبی (varzeš kardan، kār kardan، "
    "anjām dādan) و یکاها (tumān، yuro) همیشه کوچک نوشته می‌شوند؟ دستور ۳ "
    "(دومین) نام‌ها را بزرگ می‌نویسد.",
]

GOLD_HEADING = "سامانه در کنار نمونه‌های خودِ شما"

#: The poems' headings, by the set's id.
POEMS = {
    "r24-hafez": "دستور ۲۴: حافظ، «درخت دوستی بنشان»",
    "r24-khayyam": "دستور ۲۴: رباعیِ «این قافلهٔ عمر عجب می‌گذرد»",
    "r24-saadi": "دستور ۲۴: سعدی، «به جهان خرم از آنم»",
}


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


def _examples(
    documents: dict[str, dict[str, Any]],
) -> tuple[list[tuple[str, list[GoldShown]]], dict[str, Any]]:
    """The linguist's own examples, as the system writes them, in groups."""
    _, entries = gold.load()
    groups: dict[str, list[GoldShown]] = {}
    shown: list[GoldShown] = []
    for entry in entries:
        lines = gold_read.read_lines(entry, documents)
        if lines is None:
            continue
        group = POEMS.get(entry.id) or f"دستور {fa_digits(entry.rule)}"
        for line, linguist in zip(lines, entry.behnevis, strict=True):
            fa = " ".join(w["fa"] + w.get("after", "") for w in line["words"])
            compared = gold.compare(
                linguist, gold_read.system_line(line), entry.unsure, entry.arabic
            )
            one = GoldShown(fa, compared)
            groups.setdefault(group, []).append(one)
            shown.append(one)
    counts = gold.totals(one.compared for one in shown)
    counts["ezafe_missing"] = sum(gold.ezafe_missing(one.compared) for one in shown)
    return list(groups.items()), counts


def _gold_intro(counts: dict[str, Any]) -> list[str]:
    differ = "، ".join(
        f"{gold.LABELS_FA[c]} {fa_digits(counts['differ'][c])}"
        for c in gold.CATEGORIES
        if counts["differ"][c]
    )
    share = fa_digits(f"{counts['share'] * 100:.0f}")
    return [
        "در این بخش، سامانه نمونه‌هایی را می‌نویسد که خودتان در نسخهٔ ۱ به "
        "بهنویس نوشته‌اید: جمله‌های نثرِ دستورهای ۱۷ تا ۲۳ و سه شعرِ پس از "
        "دستور ۲۴. زیر هر سطر فارسی، نخست نوشتهٔ سامانه آمده است و سپس، به رنگ "
        "سبز، نوشتهٔ خودِ شما در کتاب. واژه‌هایی که در دو سطر یکسان نیستند، "
        "پررنگ و نارنجی‌اند، و زیر آن‌ها آمده است که فرقشان از چه گونه است.",
        "کتاب فارسیِ جمله‌های نثر را، جز «هیچ بودی، هیچ خواهی شد…»، نیاورده "
        "است. ما آن‌ها را به فارسیِ معمولی و بی‌اعراب نوشته‌ایم، بی کسرهٔ "
        "اضافه، و درنگ‌نشان‌ها را از سطرِ شما برداشته‌ایم؛ اگر فارسیِ جمله‌ای "
        "را جز این می‌نویسید، بفرمایید. فارسیِ شعرها از گنجور است و "
        "درنگ‌نشان‌هایش با پیشنهادِ شما یکی نیست.",
        f"از {fa_digits(counts['words'])} واژهٔ شما، سامانه "
        f"{fa_digits(counts['same'])} واژه را ({share} درصد) درست همان‌گونه "
        f"نوشته است. فرق‌ها: {differ}. هر واژه تنها یک بار شمرده شده است، "
        "و خوانشِ نادرست پیش از همه. درنگ‌نشان‌ها شمرده نشده‌اند، و نشانه‌های "
        "ع و ء (ˈ، ʿ و ') یکی گرفته شده‌اند.",
        "بیشترِ فرق‌ها در خوانشِ خودِ واژه‌اند، نه در دستورهای نوشتن: سامانه "
        "برخی کارواژه‌ها را چون نام می‌خواند، مانند «بود» که آن را «Bud» "
        "می‌نویسد، و کسرهٔ اضافه را تنها جایی می‌نویسد که در متن فارسی نشان "
        "داده شده است. این‌ها هنوز درست نشده‌اند.",
    ]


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
    if "examples" in counts:
        found = counts["examples"]
        out += [
            "",
            "## Die Beispiele des Linguisten (erster Abschnitt der Datei)",
            "",
            f"{found['same']} von {found['words']} Wörtern "
            f"({found['share'] * 100:.1f} %) schreibt das System genau wie der "
            f"Linguist; {found['lines_same']} von {found['lines']} Zeilen ganz. "
            "Abweichungen (jedes Wort einmal, eine falsche Lesung zuerst): "
            + ", ".join(
                f"{gold.LABELS_DE[c]} {found['differ'][c]}" for c in gold.CATEGORIES
            )
            + f". Die Ezafe des Linguisten fehlt an {found['ezafe_missing']} Wörtern.",
        ]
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
    parser.add_argument("documents", type=Path, nargs="+")
    parser.add_argument("--out", type=Path, default=Path("build/behnevis-sample"))
    args = parser.parse_args(argv)
    documents = {
        doc["document_id"]: doc
        for path in args.documents
        for doc in json.loads(path.read_text(encoding="utf-8"))
    }
    texts = _texts(documents)
    groups, found = _examples(documents)
    examples: list[Examples] = [(GOLD_HEADING, _gold_intro(found), groups)]
    rules = writing.load()
    counts = summary(texts)
    counts["examples"] = found
    closing = ["پرسش‌ها", *(f"{fa_digits(n)}. {q}" for n, q in enumerate(QUESTIONS, 1))]
    args.out.mkdir(parents=True, exist_ok=True)
    write_docx(texts, INTRO, rules, args.out / "sample.fa.docx", closing, examples)
    (args.out / "sample.fa.md").write_text(
        markdown(texts, INTRO, rules, closing, examples), encoding="utf-8"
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
