"""Which corpus spellings the rule for old joined spellings splits.

The rule is :mod:`murfulu.behnevis.joined`.

    python tools/measure_joined_spellings.py [--top 150] [--out FILE.md]

Runs :func:`murfulu.behnevis.joined.split` over every spelling of the corpus
counts beside the model (``behnevis-counts-<version>.json``, written at least
five times) that starts with ب or ends with ست, and lists what it would split,
the most frequent first, with what the bank holds for the rest.
A person reads the list for false splits: this is how the rule is checked
outside the Daneshnameh sample it was found on. ``MURFULU_BEHNEVIS_PATH`` and
``MURFULU_LEXICON_PATH`` as for the api.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from murfulu.behnevis import joined, serve
from murfulu.behnevis.transcribe import key


def main() -> int:
    """Write the list, most frequent first; 1 without model or counts."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--top", type=int, default=150)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    transcriber = serve.loaded()
    counts = serve.counts()
    if transcriber is None or counts is None:
        print("no model or no corpus counts beside it")
        return 1
    verbs = transcriber.verbs

    def finite(spelling: str) -> bool:
        return verbs is not None and verbs.finite(spelling)

    def participle(spelling: str) -> bool:
        return verbs is not None and verbs.participle(spelling)

    found: dict[str, list[tuple[int, str, str]]] = {"be": [], "ast": []}
    looked = {"be": 0, "ast": 0}
    for spelling, count in counts.items():
        if not (spelling.startswith("ب") or spelling.endswith("ست")):
            continue
        looked["be"] += spelling.startswith("ب")
        looked["ast"] += spelling.endswith("ست")
        cut = joined.split(
            spelling,
            spelling,
            bank=transcriber.bank,
            functions=transcriber.functions,
            finite=finite,
            participle=participle,
            counts=counts,
            key=key,
        )
        if cut is not None:
            found[cut.part].append((count, spelling, cut.rest))
    lines = [
        "# Old joined spellings the rule splits, over the corpus counts",
        "",
        f"Corpus counts: {len(counts):,} spellings written at least five times.",
        "",
    ]
    for part, title in (
        ("be", "«به» joined to the next word"),
        ("ast", "«است» joined"),
    ):
        rows = sorted(found[part], reverse=True)
        lines += [
            f"## {title}: {len(rows):,} of {looked[part]:,} spellings, "
            f"{sum(c for c, _, _ in rows):,} running words",
            "",
            "| written | count | rest | rest alone | the rest's readings |",
            "|---|---:|---|---:|---|",
        ]
        for count, spelling, rest in rows[: args.top]:
            rest_key = key(rest)
            readings = transcriber.bank.get(rest_key, ()) or transcriber.functions.get(
                rest_key, ()
            )
            lines.append(
                f"| {spelling} | {count:,} | {rest} | {counts.get(rest_key, 0):,} | "
                f"{', '.join(readings) or '—'} |"
            )
        lines.append("")
    text = "\n".join(lines)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        print(f"written: {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
