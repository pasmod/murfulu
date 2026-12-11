"""Count what each Behnevis proposal to the linguist would change, in code.

    python tools/behnevis_proposals.py RUN.json DOCUMENTS.json [--out OUT.json]

``RUN.json`` is a run of ``tools/measure_behnevis_gold.py``: the book's
example lines as the linguist writes them and as the system writes them.
``DOCUMENTS.json`` holds the corpus documents of the sample texts
(``tools/behnevis_sample.py``, which says how to export them); the model
reads them (``MURFULU_BEHNEVIS_PATH``, ``MURFULU_LEXICON_PATH``).

For each open question about a writing rule in ``rules/questions_fa.yaml``
(L62, narrowed on 2026-12-11 to the -í after a vowel: «نسخه ۲» settled the
ezafe) it applies the proposed rule, and the main other option, to both
and counts the words that would change: in the linguist's examples, the
words the book would have to correct; in the four corpus texts, the words
the system would write differently from now. Each count is a general test
on the written words (and, for compound verbs, the Persian word after), the
same test the question states.

L58, L59 and L60 were counted here until the linguist answered them on
2026-12-05, each with our proposal; their counting went with the answer (git
keeps it), and the book's examples are corrected by his rulings in
``rules/behnevis_gold.yaml``. L61, L63, L64 and L65 were counted here
until 2026-12-06, when they were withdrawn as settled by his own rules 24,
18, 12, 21 and 23 (DECISIONS 2026-12-06); their counting went the same way.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from murfulu.behnevis import gold, serve, writing
from murfulu.behnevis.transcribe import key
from murfulu.search.texts import lay_out

HERE = Path(__file__).resolve().parent


@dataclass
class Token:
    """One written word: as written, its Persian key, the key of the next."""

    written: str
    spelling: str | None = None
    next_spelling: str | None = None
    #: Whether a full stop, !, ? or ; ends the word before it in the line.
    after_stop: bool = False
    first: bool = False
    #: The first word of a couplet (a verse unit), in verse.
    couplet_start: bool = False
    #: The reading before the writing rules (the corpus only).
    latin: str | None = None
    #: The first word of the text.
    text_start: bool = False


@dataclass
class Line:
    """A line of tokens, and whether it is verse."""

    tokens: list[Token]
    verse: bool
    where: str
    #: The book's lines: the system's cause for each differing word.
    causes: dict[str, int] = field(default_factory=dict)


@dataclass
class Count:
    """Words that would change, with the first few as examples."""

    n: int = 0
    examples: list[str] = field(default_factory=list)

    def add(self, example: str) -> None:
        """One more word."""
        self.n += 1
        if len(self.examples) < 6:
            self.examples.append(example)


_STOP = re.compile(r"[.!?;؟؛]$")


def _plain(token: str) -> str:
    return writing.plain(gold.word(token))


def book_lines(run: dict[str, Any]) -> list[Line]:
    """The linguist's example lines, with the Persian beside each word."""
    out: list[Line] = []
    position: dict[str, int] = {}
    for line in run["lines"]:
        raw = line["linguist"].split()
        places = [k for k, token in enumerate(raw) if gold.word(token)]
        aligned = line.get("aligned") or [[[], None]] * len(places)
        number = position.get(line["id"], 0)
        position[line["id"]] = number + 1
        tokens = []
        for i, k in enumerate(places):
            spellings, after = aligned[i]
            tokens.append(
                Token(
                    raw[k],
                    spellings[0] if spellings else None,
                    after,
                    after_stop=bool(k and _STOP.search(raw[k - 1])),
                    first=k == 0,
                    couplet_start=line["verse"] and k == 0 and number % 2 == 0,
                )
            )
        causes: dict[str, int] = {}
        for _, cause in line.get("causes", []):
            causes[cause] = causes.get(cause, 0) + 1
        out.append(Line(tokens, line["verse"], line["id"], causes))
    return out


def corpus_lines(documents: dict[str, dict[str, Any]]) -> list[Line]:
    """The sample texts as the system writes them now, word by word."""
    spec = importlib.util.spec_from_file_location(
        "behnevis_sample", HERE / "behnevis_sample.py"
    )
    assert spec is not None and spec.loader is not None
    sample = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sample)
    transcriber = serve.loaded()
    if transcriber is None:
        raise SystemExit("no model: set MURFULU_BEHNEVIS_PATH and MURFULU_LEXICON_PATH")
    out: list[Line] = []
    for document_id, wanted, heading in sample.SAMPLE:
        text_begins = len(out)  # each text's first line starts a poem
        units, _, _ = lay_out(documents[document_id], 0, max(wanted) + 1)
        units = [unit for unit in units if unit["index"] in wanted]
        serve.annotate(units, transcriber, serve.metre_of(document_id))
        for unit in units:
            verse = unit.get("kind") in ("couplet", "half")
            for number, line in enumerate(unit.get("lines") or []):
                words = [w for w in line.get("words") or [] if "auto" in w]
                tokens: list[Token] = []
                stop = False
                for j, word in enumerate(words):
                    written = word["auto"].get("written", word["auto"]["latin"])
                    if written:
                        tokens.append(
                            Token(
                                written + word.get("after", ""),
                                key(word["s"]) if word.get("s") else None,
                                key(words[j + 1]["s"])
                                if j + 1 < len(words) and words[j + 1].get("s")
                                else None,
                                after_stop=stop,
                                first=not tokens,
                                couplet_start=verse and number == 0 and not tokens,
                                latin=word["auto"]["latin"],
                                text_start=len(out) == text_begins
                                and number == 0
                                and not tokens,
                            )
                        )
                    after = word.get("after", "")
                    stop = bool(_STOP.search(after)) if after else stop and not written
                out.append(Line(tokens, verse, heading))
    return out


def _pairs(lines: Sequence[Line]) -> Iterator[tuple[Line, int, Token, Token | None]]:
    for line in lines:
        for i, token in enumerate(line.tokens):
            following = line.tokens[i + 1] if i + 1 < len(line.tokens) else None
            yield line, i, token, following


_FINAL = re.compile(r"(?P<vowel>[aāeiouĀEIOU])(?P<y>y?)(?P<end>í)(rā)?$")


def _glide_like_ezafe(word: str) -> bool:
    """Whether a word's -í is written as «نسخه ۲» writes the ezafe.

    y after every vowel but i (Xāneyé, Yārāyé; Yārié): the other option of
    L62 since «نسخه ۲» settled the ezafe (2026-12-10).
    """
    found = _FINAL.search(word)
    if not found:
        return True
    wanted = found["vowel"].lower() != "i"
    return bool(found["y"]) == wanted


def _glide_spelled(word: str, spelling: str | None) -> bool | None:
    """Whether a word's -í is written as the Persian spelling says.

    None: cannot tell. As rule 2 says, یی is *yi* (کیلویی: Kiluyí), and ای
    after ه is the glottal stop, not written (هفته‌ای: Hafteí).
    """
    found = _FINAL.search(word)
    if not found:
        return True
    if not spelling:
        return None
    if spelling.endswith("یی"):
        return bool(found["y"])
    if spelling.endswith("ای"):
        return not found["y"]
    return None


def glide(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """The -í after a vowel: as the Persian spells it, or as the ezafe."""
    spelled_book, now_book, spelled_corpus = Count(), Count(), Count()
    now_corpus = Count()
    for lines, against_spelled, against_now in (
        (book, spelled_book, now_book),
        (corpus, spelled_corpus, now_corpus),
    ):
        for _, _, token, _ in _pairs(lines):
            word = gold.word(token.written)
            if _glide_spelled(word, token.spelling) is False:
                against_spelled.add(word)
            if not _glide_like_ezafe(word):
                against_now.add(word)
    return {
        "proposal": "-í as the Persian spells it: y for یی, none for ای after "
        "ه (Kiluyí, Hafteí)",
        "proposal_book": spelled_book,
        "proposal_corpus": spelled_corpus,
        "other": "-í like the ezafe of «نسخه ۲»: y after every vowel but i "
        "(Hafteyí, Kiluyí)",
        "other_book": now_book,
        "other_corpus": now_corpus,
    }


#: Question reference → the function that counts its proposal.
PROPOSALS: dict[str, Callable[[list[Line], list[Line]], dict[str, Any]]] = {
    "L62": glide,
}


def count_all(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Every proposal's counts, as JSON-ready data."""
    out: dict[str, Any] = {}
    for reference, counter in PROPOSALS.items():
        found = counter(book, corpus)
        out[reference] = {
            name: (vars(value) if isinstance(value, Count) else value)
            for name, value in found.items()
        }
    return out


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("run", type=Path)
    parser.add_argument("documents", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    run = json.loads(args.run.read_text(encoding="utf-8"))
    documents = {
        doc["document_id"]: doc
        for doc in json.loads(args.documents.read_text(encoding="utf-8"))
    }
    data = count_all(book_lines(run), corpus_lines(documents))
    text = json.dumps(data, ensure_ascii=False, indent=1)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
