"""Count every example word of the meaning sentences in the corpus and Dehkhoda.

    python tools/count_meaning_examples.py --es http://127.0.0.1:9200
    python tools/count_meaning_examples.py --jsonl word_types-v22.jsonl

**Why the counts are measured, not typed.** Each example says how often the
corpus has it, in how many texts and by how many authors, and whether
Dehkhoda has the spelling (the samples the project lead approved on
2026-12-05). A number copied by hand is a number nobody can check, so the
examples file holds only the words and their explanations, and this tool
writes what the corpus and the lexicon say about each word into
``rules/meaning_examples_corpus.yaml``, with the corpus version and lexicon
snapshot it counted against. The loader joins the two and refuses an example
whose word was not counted.

**What a count counts.** Corpus text has no vowels, so a count is of a
**spelling**, not of a reading: پرنده counts *parande* and *porande* alike.
An example says so in its ``count_note_fa`` where it matters. The corpus is
the ``word_types`` index of one corpus version, read from Elasticsearch
(``--es``) or from a dump of it, one ``[spelling, total, texts, authors]``
array per line (``--jsonl``). "Dehkhoda has it" means the lexicon snapshot
(karbon's copy of Dehkhoda) has a headword so spelled.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from collections.abc import Iterable
from datetime import date
from pathlib import Path
from typing import Any

import yaml

from murfulu.corpus.wordtypes import normalise
from murfulu.lexicon.store import Lexicon

ROOT = Path(__file__).resolve().parent.parent
SENTENCES = ROOT / "rules" / "meaning_sentences_fa.yaml"
COUNTS = ROOT / "rules" / "meaning_examples_corpus.yaml"

#: The most documents one search returns (Elasticsearch's own ceiling).
PAGE = 10_000

#: (total, texts, authors) of one spelling.
Counts = tuple[int, int, int]


def spellings(data: dict[str, Any]) -> list[str]:
    """Every word the examples name, and every other spelling they list."""
    found: dict[str, None] = {}
    for sentence in data.get("sentences") or []:
        for example in sentence.get("examples") or []:
            found[str(example["fa"])] = None
            for other in example.get("also") or []:
                found[str(other)] = None
    return list(found)


def from_jsonl(path: Path, wanted: Iterable[str]) -> dict[str, Counts]:
    """The counts of *wanted* from a dump of the ``word_types`` index."""
    keys = {normalise(one) for one in wanted}
    found: dict[str, Counts] = {}
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            spelling, total, texts, authors = json.loads(line)
            key = normalise(spelling)
            if key in keys:
                counts = (total or 0, texts or 0, authors or 0)
                if key not in found or found[key][0] < counts[0]:
                    found[key] = counts
    return found


def from_es(url: str, index: str, wanted: Iterable[str]) -> dict[str, Counts]:
    """The counts of *wanted* from the ``word_types`` index itself (GET only)."""
    keys = sorted({normalise(one) for one in wanted})
    found: dict[str, Counts] = {}
    # One document per reading, so a spelling may have many (به has five):
    # a page holds far more than a chunk can match, and a fuller answer than
    # one page stops the count rather than dropping a reading's numbers.
    for start in range(0, len(keys), 100):
        chunk = keys[start : start + 100]
        body = json.dumps(
            {
                "size": PAGE,
                "track_total_hits": True,
                "_source": ["spelling_fa", "total_count", "doc_count", "author_count"],
                "query": {"terms": {"spelling_fa": chunk}},
            }
        ).encode()
        request = urllib.request.Request(
            f"{url.rstrip('/')}/{index}/_search",
            data=body,
            headers={"Content-Type": "application/json"},
            method="GET",
        )
        with urllib.request.urlopen(request, timeout=60) as answer:  # noqa: S310
            answered = json.load(answer)["hits"]
        hits = answered["hits"]
        if answered["total"]["value"] > len(hits):
            raise RuntimeError(
                f"{answered['total']['value']} documents match {len(chunk)} "
                f"spellings, more than one page of {PAGE}; nothing was written"
            )
        for hit in hits:
            one = hit["_source"]
            key = normalise(one["spelling_fa"])
            counts = (
                one.get("total_count") or 0,
                one.get("doc_count") or 0,
                one.get("author_count") or 0,
            )
            if key not in found or found[key][0] < counts[0]:
                found[key] = counts
    return found


def in_dehkhoda(lexicon: Lexicon, spelling: str) -> bool:
    """Whether the lexicon has a headword so spelled."""
    return bool(
        lexicon.by_spelling(spelling)
        or lexicon.by_normalized_spelling(normalise(spelling))
    )


def measure(
    words: list[str], counts: dict[str, Counts], lexicon: Lexicon
) -> dict[str, dict[str, Any]]:
    """One entry per word: its counts (zero when unseen) and Dehkhoda."""
    measured: dict[str, dict[str, Any]] = {}
    for word in words:
        total, texts, authors = counts.get(normalise(word), (0, 0, 0))
        measured[word] = {
            "count": total,
            "texts": texts,
            "authors": authors,
            "dehkhoda": in_dehkhoda(lexicon, word),
        }
    return measured


def main(argv: list[str] | None = None) -> int:
    """Count the examples' words and write the counts file."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--es", help="Elasticsearch URL (read with GET only)")
    source.add_argument("--jsonl", type=Path, help="a dump of the word_types index")
    parser.add_argument("--index", default="word_types-v22")
    parser.add_argument("--corpus-version", default="v22")
    parser.add_argument("--file", type=Path, default=SENTENCES)
    parser.add_argument("--out", type=Path, default=COUNTS)
    args = parser.parse_args(argv)
    data = yaml.safe_load(args.file.read_text(encoding="utf-8")) or {}
    words = spellings(data)
    if args.es:
        counts = from_es(args.es, args.index, words)
    else:
        counts = from_jsonl(args.jsonl, words)
    with Lexicon.open() as lexicon:
        measured = measure(words, counts, lexicon)
        snapshot = lexicon.snapshot_id
    header = (
        "# Corpus counts and Dehkhoda for every example word of the meaning\n"
        "# sentences. Written by tools/count_meaning_examples.py; do not edit by\n"
        "# hand. A count is of a spelling, not a reading.\n\n"
    )
    body = {
        "corpus_version": args.corpus_version,
        "lexicon": snapshot,
        "counted": date.today().isoformat(),
        "words": measured,
    }
    args.out.write_text(
        header + yaml.safe_dump(body, allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8",
    )
    unseen = sum(1 for one in measured.values() if not one["count"])
    print(f"{len(measured)} words counted, {unseen} not in the corpus -> {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
