"""The system's side of the measure against the linguist's examples.

:mod:`.gold` compares two lines; this reads the Persian of an example and
writes it as the system does (:mod:`.serve`). Kept apart so that
``tools/measure_behnevis_gold.py`` can measure an older state of the
system: these functions read the system only through ``serve.annotate`` and
what it leaves on a line.
"""

from __future__ import annotations

from typing import Any

from murfulu.behnevis import gold
from murfulu.search.texts import lay_out


def system_line(line: dict[str, Any]) -> str:
    """A read line as the system writes it, in any state of the system.

    Its ``written`` (the writing rules), or before them each word's reading.
    """
    if line.get("written") is not None:
        return str(line["written"])
    return " ".join(bare(line))


def bare(line: dict[str, Any]) -> list[str]:
    """One token per word of a read line: its reading, or its Persian."""
    return [
        "".join(
            (
                (
                    ((w.get("auto") or {}).get("latin") if w.get("s") else None)
                    or w["fa"]
                )
                + w.get("after", "")
            ).split()
        )
        or "-"
        for w in line.get("words") or []
    ]


def read_lines(
    entry: gold.Entry, documents: dict[str, dict[str, Any]]
) -> list[dict[str, Any]] | None:
    """The entry's Persian lines, read and written by the loaded model.

    None when the poem's document was not given (:mod:`.serve` reads).
    """
    from murfulu.behnevis import serve

    transcriber = serve.loaded()
    if transcriber is None:
        raise RuntimeError(
            "no model: set MURFULU_BEHNEVIS_PATH and MURFULU_LEXICON_PATH"
        )
    if entry.fa is not None:
        lines = [{"text": text} for text in entry.fa]
        units, _, _ = lay_out({"units": [{"kind": "prose", "lines": lines}]}, 0, 1)
        metre = None
    else:
        found = documents.get(entry.document or "")
        if found is None:
            return None
        units, _, _ = lay_out(found, 0, max(entry.units) + 1)
        units = [u for u in units if u["index"] in entry.units]
        metre = serve.metre_of(entry.document or "")
    serve.annotate(units, transcriber, metre)
    return [line for unit in units for line in unit.get("lines") or []]
