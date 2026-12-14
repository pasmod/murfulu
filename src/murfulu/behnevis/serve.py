"""The automatic Behnevis on the reading screen: one reading per word, and a level.

The project lead's direction A (2026-11-14): under each word the screen shows
the model's reading, coloured by how sure the model is — **sure**, **mid** or
**unsure** — and a press lets the reader pick another of the word's readings
or type one. What the reader picks is collected as a proposal for karbon
(the feedback store, owned by karbon); it never changes the bank or the model.

The model file is configured like every other data file
(``MURFULU_BEHNEVIS_PATH``); without it the screen shows what it showed before,
every reading of the bank alike.

**The poem's metre** (the project lead's decision of 2026-11-21, DECISIONS):
where a verse text's metre is known, each verse half's words are weighed
against it before they are shown (:mod:`murfulu.behnevis.metre`). The labels
are a file beside the model, ``behnevis-metre-<version>.json`` beside
``behnevis-<version>.json`` (``tools/extract_metre_lines.py``), so a release
of another version takes its own. ``MURFULU_BEHNEVIS_METRE=off`` turns the
step off without removing anything; without the file it is off too.

**The automatic suggestions** for the list of unsure spellings (2026-11-22,
:mod:`murfulu.behnevis.suggest`) are a file beside the model too,
``behnevis-suggest-<version>.json``; ``MURFULU_BEHNEVIS_SUGGEST=off`` hides
them without removing it, and without the file the list shows none.
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import replace
from functools import lru_cache, partial
from pathlib import Path
from typing import Any

from murfulu.behnevis import ezafe, joined, suggest, unsure, writing
from murfulu.behnevis.inflect import Inflector
from murfulu.behnevis.metre import Metre, patterns
from murfulu.behnevis.sentence import Place, laid
from murfulu.behnevis.transcribe import (
    DECIDED,
    Transcriber,
    Word,
    bank_from,
    classes_from,
    key,
    load_function_readings,
)
from murfulu.behnevis.verbs import CAP, Verbs, settle
from murfulu.behnevis.vowels import vocalise_written
from murfulu.corpus.inflection import Analyser, held_from
from murfulu.lexicon.store import Lexicon

_log = logging.getLogger(__name__)

#: Where the model lives. Never a literal in the code.
PATH_VARIABLE = "MURFULU_BEHNEVIS_PATH"
#: ``off`` turns the metre step off; anything else, or nothing, leaves it on
#: wherever the labels file is there.
METRE_VARIABLE = "MURFULU_BEHNEVIS_METRE"
#: ``off`` hides the automatic suggestions beside the list of unsure spellings.
SUGGEST_VARIABLE = "MURFULU_BEHNEVIS_SUGGEST"

#: The levels' lower edges. At 0.9 and above a reading is *sure*; from 0.7
#: *mid*; below, *unsure*. Measured on held-out data (data/behnevis-eval-v17.md):
#: at 0.9 the choice among several readings is 94 % right and a guessed
#: unknown word 91 %; at 0.7, 90 % and 84 %. The project lead may move them
#: (OPEN_QUESTIONS S47).
SURE, MID = 0.9, 0.7

#: How many readings a word's panel offers to pick from.
OFFERED = 5


def level(confidence: float) -> str:
    """The level a confidence falls in."""
    if confidence >= SURE:
        return "sure"
    if confidence >= MID:
        return "mid"
    return "unsure"


def path() -> Path | None:
    """The configured model file, if there is one and it exists."""
    configured = os.environ.get(PATH_VARIABLE)
    if not configured:
        return None
    found = Path(configured).expanduser()
    return found if found.is_file() else None


@lru_cache(maxsize=2)
def _load(model: str, changed: float, snapshot_id: str) -> Transcriber:
    # `changed` and `snapshot_id` are the cache key: a model file rebuilt in
    # place (`deploy/server.sh data`) or a new lexicon is read again without
    # restarting the api.
    del changed, snapshot_id
    with Lexicon.open() as lexicon:
        readings = list(lexicon.all_readings())
        bank = bank_from(
            (r.spelling_fa, latin) for r in readings for latin in r.all_latin if latin
        )
        inflection = Analyser(held_from(lexicon))
    transcriber = Transcriber.load(Path(model), bank, inflection)
    transcriber.classes = classes_from(
        (r.spelling_fa, latin, r.bank_groups)
        for r in readings
        for latin in r.all_latin
        if latin
    )
    transcriber.inflector = Inflector.from_readings(readings, inflection)
    transcriber.verbs = Verbs.from_inflector(transcriber.inflector)
    return transcriber


def loaded() -> Transcriber | None:
    """The model with the bank it reads, or None when none is configured."""
    model = path()
    if model is None:
        return None
    try:
        with Lexicon.open() as lexicon:
            snapshot_id = lexicon.snapshot_id
    except Exception:  # no lexicon: the screen goes without, as before
        return None
    return _load(str(model), model.stat().st_mtime, snapshot_id)


@lru_cache(maxsize=2)
def _bank(snapshot_id: str) -> dict[str, tuple[str, ...]]:
    del snapshot_id  # the cache key: a new lexicon is read again
    with Lexicon.open() as lexicon:
        return bank_from(
            (r.spelling_fa, latin)
            for r in lexicon.all_readings()
            for latin in r.all_latin
            if latin
        )


def held() -> tuple[dict[str, tuple[str, ...]], dict[str, tuple[str, ...]]] | None:
    """The bank's readings and the function-word list's, or None without a lexicon.

    The model's own where one is configured, so the list for karbon draws the
    line where the reading screen does; else read from the lexicon.
    """
    transcriber = loaded()
    if transcriber is not None:
        return transcriber.bank, transcriber.functions
    try:
        with Lexicon.open() as lexicon:
            snapshot_id = lexicon.snapshot_id
    except Exception:  # no lexicon
        return None
    return _bank(snapshot_id), load_function_readings()


def unsure_path() -> Path | None:
    """The list of unsure spellings beside the model, if it was measured.

    ``tools/measure_unsure_spellings.py`` writes it (``behnevis-unsure-v22.json``
    beside ``behnevis-v22.json``); the decision screen lists it.
    """
    model = path()
    if model is None:
        return None
    found = unsure.path_beside(model)
    return found if found.is_file() and found != model else None


@lru_cache(maxsize=2)
def _unsure(table: str, changed: float) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    del changed  # the cache key: a list measured again is read again
    return unsure.read(Path(table))


def unsure_list() -> tuple[dict[str, Any], list[dict[str, Any]]] | None:
    """The measured list and what it was measured on, or None without one."""
    table = unsure_path()
    if table is None:
        return None
    return _unsure(str(table), table.stat().st_mtime)


def suggest_path() -> Path | None:
    """The automatic suggestions beside the model, unless they are switched off."""
    if os.environ.get(SUGGEST_VARIABLE, "").strip().lower() == "off":
        return None
    model = path()
    if model is None:
        return None
    found = suggest.path_beside(model)
    return found if found.is_file() and found != model else None


@lru_cache(maxsize=2)
def _suggestions(table: str, changed: float) -> suggest.Suggestions:
    del changed  # the cache key: a file replaced in place is read again
    return suggest.read(Path(table))


def suggestions() -> suggest.Suggestions | None:
    """The automatic suggestions for the listed spellings, or None without them.

    Served only for the corpus version the list was measured on. A file that
    cannot be read is logged and treated as absent: the suggestions are an
    addition, and the list must not fail for them.
    """
    table = suggest_path()
    if table is None:
        return None
    try:
        found = _suggestions(str(table), table.stat().st_mtime)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        _log.warning("suggestions unreadable, none shown: %s", table, exc_info=True)
        return None
    listed = unsure_list()
    version = listed[0].get("corpus_version") if listed else None
    if version is not None and found.meta.get("corpus_version") != version:
        _log.warning(
            "suggestions are for %s, the list for %s: none shown",
            found.meta.get("corpus_version"),
            version,
        )
        return None
    return found


def counts_path() -> Path | None:
    """The corpus counts beside the model (``behnevis-counts-v22.json``), if there.

    ``tools/build_behnevis.py`` writes them with the model: how often the
    corpus writes each spelling. The old joined spellings (:mod:`.joined`)
    read them; without the file no word is split.
    """
    model = path()
    if model is None:
        return None
    found = model.with_name(model.name.replace("behnevis-", "behnevis-counts-", 1))
    return found if found.is_file() and found != model else None


#: Spellings written fewer times than this are not kept: :mod:`.joined`
#: reads a spelling that is not there as written up to :data:`.joined.UNSEEN`
#: times, so the cut decides nothing (93,079 keyed spellings of v22's
#: 409,955 are kept).
_COUNTED = joined.UNSEEN + 1


@lru_cache(maxsize=2)
def _counts(table: str, changed: float) -> dict[str, int]:
    del changed  # the cache key: a file replaced in place is read again
    raw = json.loads(Path(table).read_text(encoding="utf-8"))
    found: dict[str, int] = {}
    for spelling, count in raw.items():
        keyed = key(spelling)
        found[keyed] = found.get(keyed, 0) + int(count)
    # Cut after the spellings are keyed: سینه 3 and سینۀ 3 are one word, 6.
    return {spelling: n for spelling, n in found.items() if n >= _COUNTED}


def counts() -> dict[str, int] | None:
    """How often the corpus writes each spelling, keyed as the model keys them.

    None when the file is not there or cannot be read: the counts are an
    addition, and the reading screen must not fail for them.
    """
    table = counts_path()
    if table is None:
        return None
    try:
        return _counts(str(table), table.stat().st_mtime)
    except (OSError, ValueError, TypeError, AttributeError):
        _log.warning("corpus counts unreadable, none used: %s", table, exc_info=True)
        return None


def metre_path() -> Path | None:
    """The metre labels beside the model, if the step is on and the file is there."""
    if os.environ.get(METRE_VARIABLE, "").strip().lower() == "off":
        return None
    model = path()
    if model is None:
        return None
    found = model.with_name(model.name.replace("behnevis-", "behnevis-metre-", 1))
    return found if found.is_file() and found != model else None


@lru_cache(maxsize=2)
def _metres(table: str, changed: float) -> dict[str, str]:
    del changed  # the cache key: a file replaced in place is read again
    raw = json.loads(Path(table).read_text(encoding="utf-8"))
    labels = raw["labels"]
    if not all(isinstance(label, str) for label in labels):
        raise ValueError("a metre label is not text")
    return {str(document): labels[i] for document, i in raw["documents"].items()}


def metre_of(document_id: str) -> str | None:
    """The metre label of a text, or None when the step is off or it has none.

    A labels file that cannot be read is logged and treated as absent: the
    metre is an addition, and the reading screen must not fail for it.
    """
    table = metre_path()
    if table is None:
        return None
    try:
        return _metres(str(table), table.stat().st_mtime).get(document_id)
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        _log.warning("metre labels unreadable, metre off: %s", table, exc_info=True)
        return None


def annotate(
    units: list[dict[str, Any]], transcriber: Transcriber, metre: str | None = None
) -> None:
    """Give each counted word of a window its reading, confidence and level.

    Sets ``auto`` on the word's dict, read line by line so each word has its
    neighbours. A note's lines carry no words and are passed over. With the
    text's ``metre`` label, each verse half's words are weighed against it.

    The book's writing rules then set how the line is written
    (:mod:`.writing`): each word's ``auto["written"]`` (empty where it is
    joined into a neighbour) and ``auto["rules"]``, and the line's
    ``written`` and ``written_parts``. The reading screen shows the written
    line under each line and the rules in the word's panel (2026-12-03).
    """
    allowed = patterns(metre) if metre else frozenset()
    weigher = Metre(functions=frozenset(transcriber.functions)) if allowed else None
    held = counts()

    def in_corpus(spelling: str) -> bool:
        """Whether the corpus counts hold a spelling; without them, none."""
        return held is not None and spelling in held

    def opens(spelling: str) -> bool:
        """Whether a word opens a clause after «و»: a function word.

        On the function-word list or the verb rules' lists, or every reading
        the bank holds of it is a function word's class (آنگاه، هرگز، سپس:
        :data:`.ezafe.FUNCTION`), not a noun's.
        """
        if spelling in transcriber.functions:
            return True
        rules = transcriber.verbs.rules if transcriber.verbs is not None else None
        if rules is not None and (
            spelling in rules.prepositions
            or spelling in rules.determiners
            or spelling in rules.clause_words
            or spelling in rules.pronouns
        ):
            return True
        classes = transcriber.classes.get(spelling, {})
        return bool(classes) and all(
            groups and set(groups) <= ezafe.FUNCTION for groups in classes.values()
        )

    before: bool | None = None  # whether the unit before was verse
    for unit in units:
        # Verse or prose decides how و is read; a unit of unknown kind says nothing.
        verse = {"couplet": True, "half": True, "prose": False}.get(
            unit.get("kind") or ""
        )
        poem_start = unit.get("index") == 0 or before is False
        if verse is not None and any(
            line.get("words") for line in unit.get("lines") or []
        ):
            before = verse
        for number, line in enumerate(unit.get("lines") or []):
            words = [w for w in line.get("words") or [] if w.get("s")]
            keys = [key(w["s"]) for w in words]
            # The line as the sentence rules read it (:mod:`.sentence`).
            # Punctuation written as a word of its own is folded into the
            # word before it.
            line_laid = laid(
                (w["fa"], key(w["s"]) if w.get("s") else None, w.get("after") or "")
                for w in line.get("words") or []
            )
            reads: list[Word] = [
                transcriber.word(
                    word["fa"],
                    keys[i],
                    keys[i - 1] if i else None,
                    keys[i + 1] if i + 1 < len(words) else None,
                    verse=verse,
                    first=i == 0,
                    place=Place.of(line_laid, i, verse),
                )
                for i, word in enumerate(words)
            ]
            if weigher is not None and verse:
                reads = _weighed(weigher, reads, allowed)
            if transcriber.verbs is not None:
                # A verb form the bank holds only as a noun: its place decides.
                reads = settle(
                    words,
                    keys,
                    reads,
                    transcriber.verbs,
                    verse=bool(verse),
                    prose=verse is False,
                    rejected=transcriber.rejected,
                    written=in_corpus,
                    opens=opens,
                )
            splits = _joined(
                words, keys, reads, transcriber, verse=verse, laid=line_laid
            )
            for i, (word, read) in enumerate(zip(words, reads, strict=True)):
                if i in splits:
                    word["auto"] = splits[i]
                    continue
                if read.latin is None:
                    continue
                word["auto"] = {
                    "latin": read.latin,
                    "confidence": round(read.confidence, 3),
                    "level": level(read.confidence),
                    "source": read.source,
                    # An alternative built from the stems carries no estimate.
                    "candidates": [
                        [latin, None if p is None else round(p, 3)]
                        for latin, p in read.candidates[:OFFERED]
                    ],
                    # The readings the bank or the function-word list holds: a
                    # pick of one teaches the model; any other is for karbon.
                    "known": [
                        latin
                        for latin in dict.fromkeys(
                            (
                                *transcriber.functions.get(keys[i], ()),
                                *transcriber.bank.get(keys[i], ()),
                            )
                        )
                    ],
                    # The readings the bank itself holds — karbon's, the
                    # recorded ones: the screen marks any other reading it
                    # shows as not in the bank (2026-11-22).
                    "bank": list(transcriber.bank.get(keys[i], ())),
                }
                # The word with this reading's short vowels, for display only,
                # and only where it adds a mark (DECISIONS 2026-11-21).
                marked = vocalise_written(word["fa"], read.latin)
                if marked != word["fa"]:
                    word["auto"]["fa_marked"] = marked
            if words:
                # Prose: a capital where each paragraph starts (rule 3b). Verse:
                # only where the poem starts, as rule 24 says in so many words
                # («رفتن به سطر تازه یا آغاز بیت تازه به‌تنهایی زمینه
                # بزرگ‌نویسی نیست»); after that only after a full stop the
                # text has. A poem starts with the text, or with a verse unit
                # after prose (a poem inside the Golestan). L61 asked for a
                # capital on every couplet and was withdrawn on 2026-12-06,
                # settled by the rule's own words (DECISIONS 2026-12-06).
                starts = number == 0 and (not verse or poem_start)
                writing.annotate_line(
                    line,
                    {
                        id(w): splits[i]["latin"] if i in splits else r.latin
                        for i, (w, r) in enumerate(zip(words, reads, strict=True))
                    },
                    verse=bool(verse),
                    start=starts,
                    **knowing(transcriber),
                )


def _joined(
    words: list[dict[str, Any]],
    keys: list[str],
    reads: list[Word],
    transcriber: Transcriber,
    *,
    verse: bool | None,
    laid: list[tuple[str, str, str]] | None = None,
) -> dict[int, dict[str, Any]]:
    """The words of a line that are old joined spellings, read as two words.

    بفعل is «به» + فعل, آنست آن + «است» (:mod:`.joined`). The rest is read as
    any word is, with «به» or «است» beside it as its neighbour; the reading
    shown is the two together (*be Feˈl*), and ``split`` tells the writing
    rules to write them as two. The whole word's own reading is the last
    alternative, so a reader can undo the split. How sure it is: the rest's
    number, at most :data:`.verbs.CAP`, since the split is a rule of thumb.
    """
    found: dict[int, dict[str, Any]] = {}
    held = counts()
    for i, word in enumerate(words):
        cut = joined.split(
            word["fa"],
            keys[i],
            bank=transcriber.bank,
            functions=transcriber.functions,
            finite=lambda spelling: transcriber.verbs is not None
            and transcriber.verbs.finite(spelling),
            participle=lambda spelling: transcriber.verbs is not None
            and transcriber.verbs.participle(spelling),
            counts=held,
            key=key,
        )
        if cut is None:
            continue
        rest = key(cut.rest)
        before: str | None
        after: str | None
        if cut.before:
            before = key(joined.BE[0])
            after = keys[i + 1] if i + 1 < len(words) else None
        else:
            before, after = keys[i - 1] if i else None, key(joined.AST[0])
        place = (
            None
            if laid is None
            else Place.of(laid, i, verse).split(
                cut.rest, rest, before=before if cut.before else None
            )
        )
        read = transcriber.word(
            cut.rest,
            rest,
            before,
            after,
            verse=verse,
            first=i == 0 and not cut.before,
            place=place,
        )
        if read.latin is None:
            continue
        whole = partial(_both, cut)
        confidence = round(min(read.confidence, CAP), 3)
        offered = [
            [whole(latin), None if p is None else round(min(p, CAP), 3)]
            for latin, p in read.candidates[: OFFERED - 1]
        ]
        if reads[i].latin is not None:
            offered.append([reads[i].latin, None])  # the word read whole
        found[i] = {
            "latin": whole(read.latin),
            "confidence": confidence,
            "level": level(confidence),
            "source": read.source,
            "candidates": offered,
            "known": list(transcriber.bank.get(keys[i], ())),
            "bank": list(transcriber.bank.get(keys[i], ())),
            "split": {
                "part": cut.part,
                "fa": cut.rest,
                "spelling": rest,
                "latin": read.latin,
            },
        }
        marked = vocalise_written(cut.rest, read.latin)
        if marked != cut.rest:
            whole_fa = word["fa"]
            found[i]["fa_marked"] = (
                whole_fa[: len(whole_fa) - len(cut.rest)] + marked
                if cut.before
                else marked + whole_fa[len(cut.rest) :]
            )
    return found


def _both(cut: joined.Split, latin: str) -> str:
    """The rest's reading with «به» before it or «است» after it: *be Feˈl*."""
    return f"{cut.part} {latin}" if cut.before else f"{latin} {cut.part}"


def knowing(transcriber: Transcriber) -> dict[str, Any]:
    """What the writing rules ask of the model (:func:`.writing.write`).

    One place for the reading screen, the sample and the comparison with a
    second reading, so the three write a line alike: from 2026-12-11, after
    the comparison wrote «رفته است» as *Rafte ast* where the screen wrote
    *Rafteast*.
    """
    verbs = transcriber.verbs
    return {
        "known": lambda spelling: spelling in transcriber.bank,
        "verb": lambda spelling: verbs is not None and verbs.finite(spelling),
        "classes": transcriber.word_classes,
        "participle": lambda spelling: verbs is not None and verbs.participle(spelling),
        "classless": lambda spelling: bool(spelling)
        and spelling not in transcriber.bank
        and spelling not in transcriber.functions
        and not (verbs is not None and verbs.finite(spelling)),
        "oftener": _oftener,
    }


def _oftener(word: str, than: str) -> bool:
    """Whether the corpus writes one spelling oftener than another.

    From the counts beside the model; without them, no.
    """
    held = counts()
    return held is not None and held.get(word, 0) > held.get(than, 0)


def _weighed(metre: Metre, reads: list[Word], allowed: frozenset[str]) -> list[Word]:
    """The line's words weighed by the metre, the screen's numbers kept as they mean.

    A reading the model offered without a number (one built from the stems)
    still shows none: the panel says it carries no estimate. The word's own
    confidence, which sets its level, is the metre's — except where a person
    decided the reading (:mod:`.decided`): the line is fitted with that
    reading alone, and it stands as decided.
    """
    fitted = [
        replace(word, candidates=((word.latin, word.confidence),))
        if word.source == DECIDED and word.latin is not None
        else word
        for word in reads
    ]
    out: list[Word] = []
    for before, after in zip(reads, metre.weigh(fitted, allowed), strict=True):
        if before.source == DECIDED:
            out.append(before)
            continue
        unnumbered = {latin for latin, p in before.candidates if p is None}
        word = after.word
        out.append(
            Word(
                word.written,
                word.spelling,
                word.latin,
                word.confidence,
                word.source,
                tuple(
                    (latin, None if latin in unnumbered else p)
                    for latin, p in word.candidates
                ),
            )
        )
    return out
