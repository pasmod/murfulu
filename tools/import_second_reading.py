"""Import the Daneshnameh sample: Persian beside a second, machine-made Latin.

    python tools/import_second_reading.py SAMPLE.docx [--out PATH]

``SAMPLE.docx`` is «Daneshnameh_Behnevis_Sample_10p.docx», received on
2026-12-10 with «نسخه ۲»: ten pages of «دانشنامهٔ علائی», each a one-row table
whose first cell is a Latin version made with an AI model and whose second is
the Persian. Writes ``rules/behnevis_second_reading.yaml``, one entry per
paragraph, the Persian and the Latin side by side, which
:mod:`murfulu.behnevis.second_reading` sets against the program's own
Behnevis.

**The Latin is not a reference.** It was made by a machine, not by the
linguist, and is used only as a second reading: where the two differ, the
book's rules decide, not the Latin (docs/DECISIONS.md 2026-12-11).

The cells' headings («Behnevis», «متن فارسی») are dropped, and so are the
word joiners (U+2060) the Latin has around ˈ. A paragraph that opens with an
Arabic sentence is marked with the question that asks how such sentences are
written (L66) and with how many of its words the sentence takes.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from typing import Any

import docx
import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "rules" / "behnevis_second_reading.yaml"

#: Cells' own headings, not text.
_HEADINGS = {"Behnevis", "متن فارسی"}
#: Persian openings that start an Arabic sentence (L66), and how the Latin
#: writes its last word.
_ARABIC = ("بسم اللّه", "بسم الله")
_ARABIC_END = "ajma"

HEADER = """\
# The Daneshnameh sample: ten pages of «دانشنامهٔ علائی», the Persian beside a
# Latin version made with an AI model. Written by
# tools/import_second_reading.py; do not edit by hand.
#
# The Latin is NOT a reference. It is a second reading, made by a machine:
# where it and the program differ, the book's rules decide
# (murfulu.behnevis.second_reading, the comparison screen).
"""


def read(path: Path) -> list[dict[str, Any]]:
    """The pages, each a list of paragraphs with their Persian and Latin."""
    pages: list[dict[str, Any]] = []
    for number, table in enumerate(docx.Document(str(path)).tables, 1):
        cells = table.rows[0].cells
        latin, persian = (
            [
                text
                for text in (p.text.replace("⁠", "").strip() for p in c.paragraphs)
                if text and text not in _HEADINGS
            ]
            for c in cells[:2]
        )
        if len(latin) != len(persian):
            raise SystemExit(
                f"page {number}: {len(persian)} Persian paragraphs, {len(latin)} Latin"
            )
        paragraphs = []
        for fa, ai in zip(persian, latin, strict=True):
            one: dict[str, Any] = {"fa": fa, "ai": ai}
            if fa.startswith(_ARABIC):
                # The sentence's words in the Latin, counted from the
                # paragraph's start (15 for the blessing, 16 in the Persian).
                words = ai.split()
                ends = [k for k, w in enumerate(words) if w.startswith(_ARABIC_END)]
                one["question"] = "L66"
                one["arabic_words"] = ends[0] + 1 if ends else len(words)
            paragraphs.append(one)
        pages.append({"page": number, "paragraphs": paragraphs})
    return pages


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("sample", type=Path)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    pages = read(args.sample)
    data: dict[str, Any] = {
        "version": 1,
        "source": {
            "file": args.sample.name,
            "sha256": hashlib.sha256(args.sample.read_bytes()).hexdigest(),
            "received": "2026-12-10",
            "latin": "made with an AI model; a second reading, not a reference",
        },
        "pages": pages,
    }
    args.out.write_text(
        HEADER
        + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100000),
        encoding="utf-8",
    )
    paragraphs = sum(len(p["paragraphs"]) for p in pages)
    print(f"written {args.out}: {paragraphs} paragraphs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
