"""How often the unmarked ezafe (``murfulu.behnevis.ezafe``) is right.

    python tools/measure_behnevis_ezafe.py DOCUMENTS.json [...] [--out FILE]

Two measures, as the writing rules stand in ``rules/behnevis_writing.yaml``:

1. **The linguist's examples** (``rules/behnevis_gold.yaml``): every *é* the
   analysis wrote, and whether the linguist's word it lines up with has one
   too (precision), by half (development, held out); and how many of the
   linguist's ezafes the system still lacks. Verse is counted apart.
2. **The corpus texts** of ``tools/behnevis_sample.py``: every *é* the
   analysis wrote, with its line, for a person to judge. There is no key
   for them; the count of wrong ones is a person's reading.

``DOCUMENTS.json``, ``MURFULU_BEHNEVIS_PATH`` and ``MURFULU_LEXICON_PATH`` as
for ``tools/measure_behnevis_gold.py``.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from murfulu.behnevis import gold, gold_causes, gold_read, serve
from murfulu.search.texts import lay_out

sys.path.insert(0, str(Path(__file__).resolve().parent))
from behnevis_sample import SAMPLE  # noqa: E402

NOTES = frozenset({"ezafe_unmarked", "ezafe_plural"})


def _written(line: dict[str, Any]) -> list[tuple[str, bool]]:
    """Each written token of a line, and whether the analysis gave it its é."""
    out: list[tuple[str, bool]] = []
    for word in line.get("words") or []:
        auto = word.get("auto") or {}
        written = auto.get("written")
        if written is None:
            written = word["fa"] if not word.get("s") else ""
        if not written:
            continue
        ours = any(n.get("what") in NOTES for n in auto.get("rules") or [])
        out += [(token, ours) for token in written.split()]
    return out


def examples(path: Path, documents: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Precision on the linguist's examples, by half and by kind of text."""
    _, entries = gold.load(path)
    found: Counter[str] = Counter()
    wrong: list[str] = []
    for entry in entries:
        lines = gold_read.read_lines(entry, documents)
        if lines is None or len(lines) != len(entry.behnevis):
            continue
        half = gold_causes.half(entry.id, entry.rule)
        kind = "verse" if entry.verse else "prose"
        for line, linguist in zip(lines, entry.behnevis, strict=True):
            system = gold_read.system_line(line)
            compared = gold.compare(linguist, system, entry.unsure, entry.arabic)
            tokens = [t for t, _ in _written(line) if gold.word(t)]
            ours = [o for t, o in _written(line) if gold.word(t)]
            if len(tokens) != len(compared.system):
                continue  # the written line and the compared one do not align
            for j, (token, linked) in enumerate(
                zip(compared.system, compared.links, strict=True)
            ):
                if not ours[j]:
                    continue
                right = any(
                    gold._ezafe(compared.gold[i][0])[1]  # noqa: SLF001
                    for i in linked
                )
                found[f"{half} {kind} {'right' if right else 'wrong'}"] += 1
                if not right:
                    wrong.append(
                        f"{token[0]} in «{system}» — the linguist: «{linguist}»"
                    )
            found[f"{half} missing"] += gold.ezafe_missing(compared)
    return {"counts": dict(found), "wrong": wrong}


def corpus(documents: dict[str, dict[str, Any]]) -> list[str]:
    """Every é the analysis wrote in the sample texts, with its line."""
    transcriber = serve.loaded()
    assert transcriber is not None
    out: list[str] = []
    for document_id, wanted, heading in SAMPLE:
        document = documents.get(document_id)
        if document is None:
            continue
        units, _, _ = lay_out(document, 0, max(wanted) + 1)
        units = [u for u in units if u["index"] in wanted]
        serve.annotate(units, transcriber, serve.metre_of(document_id))
        for unit in units:
            for line in unit.get("lines") or []:
                for token, ours in _written(line):
                    if ours:
                        out.append(
                            f"{heading.split('،')[0]}: {token} — {line['written']}"
                        )
    return out


def main(argv: list[str] | None = None) -> int:
    """Print both measures as JSON."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("files", type=Path, nargs="*")
    parser.add_argument("--gold", type=Path, default=gold.GOLD)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if serve.loaded() is None:
        raise SystemExit("no model: set MURFULU_BEHNEVIS_PATH and MURFULU_LEXICON_PATH")
    documents = {
        doc["document_id"]: doc
        for path in args.files
        for doc in json.loads(path.read_text(encoding="utf-8"))
    }
    data = {"examples": examples(args.gold, documents), "corpus": corpus(documents)}
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
