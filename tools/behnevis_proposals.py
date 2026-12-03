"""Count what each Behnevis proposal to the linguist would change, in code.

    python tools/behnevis_proposals.py RUN.json DOCUMENTS.json [--out OUT.json]

``RUN.json`` is a run of ``tools/measure_behnevis_gold.py``: the book's
example lines as the linguist writes them and as the system writes them.
``DOCUMENTS.json`` holds the corpus documents of the sample texts
(``tools/behnevis_sample.py``, which says how to export them); the model
reads them (``MURFULU_BEHNEVIS_PATH``, ``MURFULU_LEXICON_PATH``).

For each question about a writing rule in ``rules/questions_fa.yaml``
(L58–L65) it applies the proposed rule, and the main other option, to both
and counts the words that would change: in the linguist's examples, the
words the book would have to correct; in the four corpus texts, the words
the system would write differently from now. Each count is a general test
on the written words (and, for compound verbs, the Persian word after), the
same test the question states.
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

from murfulu.behnevis import gold, gold_causes, serve, writing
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


def _marker_pronoun(token: str, rules: writing.Rules) -> bool:
    plain = _plain(token)
    for marker in rules.markers.values():
        mark = writing.plain(marker)
        if plain.startswith(mark) and plain[len(mark) :] in rules.pronouns_always:
            return True
    return False


def pronoun_joining(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Rule 11: «be», «az», «barāyé» joined to a personal pronoun, or apart."""
    rules = writing.load()
    markers = {writing.plain(m) for m in rules.markers.values()}
    apart, joined, corpus_joined = Count(), Count(), Count()
    for _, _, token, following in _pairs(book):
        if (
            following is not None
            and _plain(token.written) in markers
            and _plain(following.written) in rules.pronouns_always
        ):
            apart.add(f"{token.written} {following.written}")
        elif _marker_pronoun(token.written, rules):
            joined.add(token.written)
    for _, _, token, _ in _pairs(corpus):
        if _marker_pronoun(token.written, rules):
            corpus_joined.add(token.written)
    return {
        "proposal": "joined, as rule 11 says",
        "proposal_book": apart,
        "proposal_corpus": Count(),
        "other": "apart, as rule 18's example",
        "other_book": joined,
        "other_corpus": corpus_joined,
    }


def _is_numeral(token: Token | None, causes: gold_causes.Causes) -> bool:
    return token is not None and _plain(token.written) in causes.numerals


def counted_noun(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """A noun straight after a numeral: capital (rule 3b) or small."""
    causes = gold_causes.load()
    small_book = Count(n=sum(line.causes.get("b_counted_noun", 0) for line in book))
    capital_book, capital_corpus = Count(), Count()
    for line in book:
        for before, token in zip(line.tokens, line.tokens[1:], strict=False):
            if (
                _is_numeral(before, causes)
                and token.written[:1].isupper()
                and not _is_numeral(token, causes)
            ):
                capital_book.add(f"{before.written} {token.written}")
    for line in corpus:
        for before, token in zip(line.tokens, line.tokens[1:], strict=False):
            if _is_numeral(before, causes) and token.written[:1].isupper():
                capital_corpus.add(f"{before.written} {token.written}")
    return {
        "proposal": "capital, as rule 3b writes every noun",
        "proposal_book": small_book,
        "proposal_corpus": Count(),
        "other": "small after a numeral",
        "other_book": capital_book,
        "other_corpus": capital_corpus,
    }


def compound_verb_noun(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """The noun of a compound verb (before kardan, dāštan …): capital or small."""
    causes = gold_causes.load()
    small_book = Count(n=sum(line.causes.get("b_light_verb_noun", 0) for line in book))
    capital_book, capital_corpus = Count(), Count()
    for lines, found in ((book, capital_book), (corpus, capital_corpus)):
        for _, _, token, following in _pairs(lines):
            if (
                token.written[:1].isupper()
                and not token.first
                and not token.after_stop
                and gold_causes.light_verb(token.next_spelling, causes)
                and following is not None
            ):
                found.add(f"{token.written} {following.written}")
    return {
        "proposal": "capital, as rule 3b writes every noun",
        "proposal_book": small_book,
        "proposal_corpus": Count(),
        "other": "small before a light verb",
        "other_book": capital_book,
        "other_corpus": capital_corpus,
    }


def verse_capitals(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Verse: a capital at each couplet's start, or only after a full stop."""
    against_book, corpus_now, corpus_strict = Count(), Count(), Count()
    for line in book:
        for token in line.tokens:
            if line.verse and token.couplet_start and token.written[:1].islower():
                against_book.add(token.written)
    previous_stop = False
    for line in corpus:
        for token in line.tokens:
            if (
                line.verse
                and token.couplet_start
                and not token.text_start
                and not previous_stop
                and (token.latin or "")[:1].islower()
            ):
                # The couplet's place alone decides its capital here.
                if token.written[:1].isupper():
                    corpus_strict.add(token.written)
                else:
                    corpus_now.add(token.written)
        previous_stop = bool(line.tokens) and bool(
            _STOP.search(line.tokens[-1].written)
        )
    # A third option: every half-verse (line) starts with a capital.
    line_book, line_corpus = Count(), Count()
    for lines, found in ((book, line_book), (corpus, line_corpus)):
        for line in lines:
            first = line.tokens[0] if line.tokens else None
            if (
                line.verse
                and first is not None
                and not first.couplet_start
                and first.written[:1].islower()
            ):
                found.add(first.written)
    return {
        "third": "a capital at each half-verse's start",
        "third_book": line_book,
        "third_corpus": line_corpus,
        "proposal": "a capital at each couplet's start; after . ! ? as the text has",
        "proposal_book": against_book,
        "proposal_corpus": corpus_now,
        "other": "only after a full stop the source has (none in classical texts)",
        # Every couplet start of the book's poems follows the linguist's own
        # full stop, so the book cannot tell the two apart.
        "other_book": Count(),
        "other_corpus": corpus_strict,
    }


_FINAL = re.compile(r"(?P<vowel>[aāeiouĀEIOU])(?P<y>y?)(?P<end>[éí])(rā)?$")


def _glide_now(word: str) -> bool:
    """Whether a word ends as rule 17's example writes it: y after ā, o, u only."""
    found = _FINAL.search(word)
    if not found:
        return True
    wanted = found["vowel"].lower() in "āou"
    return bool(found["y"]) == wanted


def _glide_spelled(word: str, spelling: str | None) -> bool | None:
    """Whether a word ends as the Persian spelling says (None: cannot tell).

    The ezafe after a vowel is always spoken and written with y (خانهٔ,
    خانه‌ی: Xāneyé); the -í follows the script, as rule 2 says: یی is *yi*
    (کیلویی: Kiluyí), ای after ه is the glottal stop, not written
    (هفته‌ای: Hafteí).
    """
    found = _FINAL.search(word)
    if not found:
        return True
    if found["end"] == "é":
        return bool(found["y"])
    if not spelling:
        return None
    if spelling.endswith("یی"):
        return bool(found["y"])
    if spelling.endswith("ای"):
        return not found["y"]
    return None


def glide(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Between two vowels at a word's end: as the Persian spells it, or as now."""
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
            if not _glide_now(word):
                against_now.add(word)
    return {
        "proposal": "as the Persian spells it: y for the ezafe and for یی, "
        "none for ای (Xāneyé, Kiluyí, Hafteí)",
        "proposal_book": spelled_book,
        "proposal_corpus": spelled_corpus,
        "other": "y after ā, o, u only; none after e (Xāneé, Hafteí), as "
        "rule 17's example",
        "other_book": now_book,
        "other_corpus": now_corpus,
    }


def _listed(token: str, rules: writing.Rules) -> bool:
    plain = _plain(token).replace("ei", "ey")
    return plain in rules.stressed_i


def stressed_list(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Rule 18's list (basí, xeylí): everywhere, or -i before the word it qualifies."""
    rules = writing.load()
    against_book, before_word_book, corpus_change = Count(), Count(), Count()
    for _, _, token, following in _pairs(book):
        if _listed(token.written, rules):
            if not gold.word(token.written).endswith("í"):
                against_book.add(token.written)
            elif following is not None and not re.search(r"[^\wˈ]$", token.written):
                before_word_book.add(f"{token.written} {following.written}")
    for _, _, token, following in _pairs(corpus):
        if (
            _listed(token.written, rules)
            and following is not None
            and not re.search(r"[^\wˈ]$", token.written)
        ):
            corpus_change.add(f"{token.written} {following.written}")
    return {
        "proposal": "the list everywhere: basí, xeylí",
        "proposal_book": against_book,
        "proposal_corpus": Count(),
        "other": "-i where it qualifies the next word (basi Gardeš, xeili parišān)",
        "other_book": before_word_book,
        "other_corpus": corpus_change,
    }


def vocative(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Rule 12: the vocative «ey» joined to the word (Eydust) or apart (ey Del)."""
    apart_book, joined_book, apart_corpus = Count(), Count(), Count()
    for lines, found in ((book, apart_book), (corpus, apart_corpus)):
        for _, _, token, following in _pairs(lines):
            if (
                _plain(token.written) == "ey"
                and token.spelling in (None, "ای")
                and following is not None
            ):
                found.add(f"{token.written} {following.written}")
    for _, _, token, _ in _pairs(book):
        word = gold.word(token.written)
        if re.match(r"^[Ee]y[A-ZĀČŠŽX]", word):
            joined_book.add(word)
    return {
        "proposal": "apart, as the poems of rule 24 write it",
        "proposal_book": joined_book,
        "proposal_corpus": Count(),
        "other": "joined, as rule 12 writes Eydust",
        "other_book": apart_book,
        "other_corpus": apart_corpus,
    }


def conjunctions(book: list[Line], corpus: list[Line]) -> dict[str, Any]:
    """Rule 23: a phrase of the list joined always, or apart in its own sense."""
    rules = writing.load()
    apart_book, joined_book, joined_corpus = Count(), Count(), Count()
    for line in book:
        words = [_plain(t.written) for t in line.tokens]
        for i in range(len(words)):
            if words[i] in rules.conjunctions and len(words[i]) > 3:
                joined_book.add(line.tokens[i].written)
            for size in (2, 3, 4):
                run = line.tokens[i : i + size]
                if (
                    len(run) == size
                    and not any(
                        _STOP.search(t.written) or t.written.endswith(",")
                        for t in run[:-1]
                    )
                    and "".join(words[i : i + size]) in rules.conjunctions
                ):
                    apart_book.add(" ".join(t.written for t in run))
    for _, _, token, _ in _pairs(corpus):
        if _plain(token.written) in rules.conjunctions and " " not in token.written:
            joined_corpus.add(token.written)
    return {
        "proposal": "joined always, as the list writes it, without punctuation between",
        "proposal_book": apart_book,
        "proposal_corpus": Count(),
        "other": "apart where each word keeps its own sense (a person decides)",
        "other_book": joined_book,
        "other_corpus": joined_corpus,
    }


#: Question reference → the function that counts its proposal.
PROPOSALS: dict[str, Callable[[list[Line], list[Line]], dict[str, Any]]] = {
    "L58": pronoun_joining,
    "L59": counted_noun,
    "L60": compound_verb_noun,
    "L61": verse_capitals,
    "L62": glide,
    "L63": stressed_list,
    "L64": vocative,
    "L65": conjunctions,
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
