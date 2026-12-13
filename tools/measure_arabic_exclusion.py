r"""What leaving Arabic words alone takes out of word formation, measured.

    python tools/measure_arabic_exclusion.py --lexicon data/lexicon-20261111.sqlite \\
        --out build/arabic-exclusion-20261111.json

The linguist ruled on 2026-12-12 that word formation does not deal with Arabic
words at all. ``rules/arabic_words.yaml`` sets the marks that make a reading
Arabic, and ``murfulu.lexicon.bank`` asks them for every word-formation path.
This counts what that changes, before (no marks: only the linguist's group
وام‌واژه was out) and after:

* **readings**: out as loanwords, out as Arabic by which mark, in word
  formation before and after;
* **one step over every reading**: the forms built before and after, and how
  many readings change — only the marked ones may;
* **the corpus build's own pool at its depth** (``precompute.input_readings``):
  the forms the marked readings built, which a rebuild no longer stores;
* **compounds**: the verbs on offer as partners, the readings that may stand
  in front, and the pairings the marked readings made;
* **taking apart**: the readings whose word the route now declines, and over a
  sample of words built from marked readings, how many are still rebuilt;
* **the meaning sentences' examples** that are marked;
* **the examples the task named** (علم, حکمت, موضوع and two mixed words);
* **a sample of the readings taken out**, to be read by hand.

Read-only; needs the real lexicon. Prints a summary and writes JSON.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from unittest import mock

import yaml

from murfulu import analysis, compounding
from murfulu.generation import bases_of, from_reading
from murfulu.lexicon import arabic, bank
from murfulu.lexicon.entries import Reading
from murfulu.lexicon.store import Lexicon
from murfulu.rules.pack import RulePack, load
from murfulu.scoring.precompute import input_readings

ROOT = Path(__file__).resolve().parents[1]

#: The examples the task named, two mixed words, and two words of the bank.
EXAMPLES = ("علم", "حکمت", "موضوع", "علمی", "حکمت‌آمیز", "حق‌دار", "جهالت", "کتاب")

SEED = 20261213


@contextmanager
def _before() -> Iterator[None]:
    """The state before the ruling: no reading marked Arabic."""
    with mock.patch.object(arabic, "loaded", lambda: arabic.ArabicWords()):
        yield


def _forms(pack: RulePack, reading: Reading, depth: int) -> set[tuple[str, str]]:
    """The forms as the engine groups them: one per Latin form and word class."""
    return {
        (form.latin, form.word_class)
        for form in from_reading(pack, reading, depth=depth).forms
    }


def _head(text: str | None, size: int = 70) -> str:
    return " ".join((text or "").split())[:size]


def _readings(lexicon: Lexicon, marks: arabic.ArabicWords) -> dict[str, Any]:
    readings = list(lexicon.all_readings())
    kinds: Counter[str] = Counter()
    both = 0
    marked: list[Reading] = []
    for one in readings:
        if bank.exclusion(one) != bank.ARABIC:
            continue
        marked.append(one)
        found = marks.mark(one)
        assert found is not None
        kinds[found.kind] += 1
        tagged = marks.tag is not None and marks.tag.match(one.definition_fa or "")
        both += bool(found.kind == arabic.LETTERS and tagged)
    letters: Counter[str] = Counter(
        letter for one in marked for letter in set(one.spelling_fa) & marks.letters
    )
    in_after = sum(1 for one in readings if bases_of(one))
    with _before():
        in_before = sum(1 for one in readings if bases_of(one))
    return {
        "all": len(readings),
        "loanwords_out": sum(
            1 for one in readings if bank.exclusion(one) == bank.LOANWORD
        ),
        "arabic_out": len(marked),
        "arabic_out_by_mark": dict(kinds),
        "letters_and_tag_both": both,
        "arabic_out_by_letter": dict(letters.most_common()),
        "in_word_formation_before": in_before,
        "in_word_formation_after": in_after,
        "_marked": marked,
        "_all": readings,
    }


def _one_step(pack: RulePack, readings: list[Reading]) -> dict[str, Any]:
    before = after = changed = 0
    changed_unmarked = 0
    for reading in readings:
        a_forms = _forms(pack, reading, 1)
        with _before():
            b_forms = _forms(pack, reading, 1)
        before += len(b_forms)
        after += len(a_forms)
        if a_forms != b_forms:
            changed += 1
            changed_unmarked += bank.exclusion(reading) != bank.ARABIC
    return {
        "before": before,
        "after": after,
        "readings_changed": changed,
        "readings_changed_not_marked": changed_unmarked,
    }


def _pool(pack: RulePack, lexicon: Lexicon, depth: int) -> dict[str, Any]:
    pool = list(input_readings(lexicon))
    hit = [one for one in pool if bank.exclusion(one) == bank.ARABIC]
    lost: Counter[str] = Counter()
    after = 0
    for reading in hit:
        after += len(_forms(pack, reading, depth))
        with _before():
            lost[reading.lexicon_category or ""] += len(_forms(pack, reading, depth))
    return {
        "depth": depth,
        "pool_readings": len(pool),
        "marked_in_pool": len(hit),
        "forms_before": sum(lost.values()),
        "forms_after": after,
        "forms_before_by_category": dict(lost.most_common()),
    }


def _compounds(
    pack: RulePack, lexicon: Lexicon, marked: list[Reading]
) -> dict[str, Any]:
    partners_after = compounding.partners_from(lexicon)
    with _before():
        partners_before = compounding.partners_from(lexicon)
    readings = list(lexicon.all_readings())
    fronts_after = sum(1 for one in readings if compounding._as_words(one))
    with _before():
        fronts_before = sum(1 for one in readings if compounding._as_words(one))
    pairings_before = pairings_after = 0
    for reading in marked:
        pairings_after += len(
            compounding.from_reading(pack, reading, partners_after).pairings
        )
        with _before():
            pairings_before += len(
                compounding.from_reading(pack, reading, partners_before).pairings
            )
    return {
        "verb_partners_before": len(partners_before),
        "verb_partners_after": len(partners_after),
        "front_readings_before": fronts_before,
        "front_readings_after": fronts_after,
        "pairings_of_marked_before": pairings_before,
        "pairings_of_marked_after": pairings_after,
    }


def _taking_apart(
    pack: RulePack, lexicon: Lexicon, marked: list[Reading], sample: int, depth: int
) -> dict[str, Any]:
    # The asked word itself: the route declines a Latin form only when every
    # reading the bank holds for it is out, and a Persian spelling's readings
    # one by one (api/generate.py, _latin_left_alone and _behnevis_forms).
    declined: set[str] = set()
    for reading in marked:
        for latin in reading.all_latin:
            held = lexicon.by_latin(latin)
            if held and all(bank.exclusion(one) is not None for one in held):
                declined.add(latin)
    # Words built from a marked reading: the analyses resting on it drop.
    built: set[str] = set()
    with _before():
        for reading in marked:
            built |= {latin for latin, _ in _forms(pack, reading, 1)}
    chosen = sorted(built)
    random.Random(SEED).shuffle(chosen)
    chosen = chosen[:sample]
    rebuilt_before = rebuilt_after = 0
    accounts_before = accounts_after = 0
    still: list[str] = []
    for form in chosen:
        after = analysis.explain(lexicon, pack, form, depth=depth)
        with _before():
            before = analysis.explain(lexicon, pack, form, depth=depth)
        rebuilt_before += bool(before.analyses)
        rebuilt_after += bool(after.analyses)
        accounts_before += len(before.analyses)
        accounts_after += len(after.analyses)
        if after.analyses:
            still.append(
                f"{form} ← {after.analyses[0].base.spelling_fa} "
                f"{after.analyses[0].base.latin}"
            )
    return {
        "marked_latin_declined": len(declined),
        "built_from_marked": len(built),
        "sample": len(chosen),
        "depth": depth,
        "rebuilt_before": rebuilt_before,
        "rebuilt_after": rebuilt_after,
        "accounts_before": accounts_before,
        "accounts_after": accounts_after,
        "still_rebuilt": still[:20],
    }


def _meaning_examples(lexicon: Lexicon) -> dict[str, Any]:
    document = yaml.safe_load(
        (ROOT / "rules" / "meaning_sentences_fa.yaml").read_text(encoding="utf-8")
    )
    marks = arabic.loaded()
    total = 0
    found: list[dict[str, Any]] = []
    for sentence in document.get("sentences") or []:
        for example in sentence.get("examples") or []:
            total += 1
            spelling = str(example.get("fa", ""))
            readings = lexicon.by_spelling(spelling)
            reasons = {bank.exclusion(one) for one in readings} - {None}
            letters = "".join(sorted(set(spelling) & marks.letters))
            if reasons or letters:
                found.append(
                    {
                        "rule": sentence.get("rule"),
                        "fa": spelling,
                        "latin": example.get("latin"),
                        "table": bool(example.get("table")),
                        "in_bank": bool(readings),
                        "out_as": sorted(reasons),
                        "letters": letters,
                    }
                )
    return {"examples": total, "marked": len(found), "list": found}


def _brief_examples(pack: RulePack, lexicon: Lexicon) -> list[dict[str, Any]]:
    rows = []
    for spelling in EXAMPLES:
        readings = lexicon.by_spelling(spelling)
        row: dict[str, Any] = {"fa": spelling, "in_bank": bool(readings)}
        row["readings"] = []
        for one in readings:
            mark = arabic.mark(one)
            with _before():
                before = len(_forms(pack, one, 1))
            row["readings"].append(
                {
                    "latin": one.latin,
                    "groups": list(one.bank_groups),
                    "out_as": bank.exclusion(one),
                    "mark": mark.as_dict() if mark else None,
                    "one_step_before": before,
                    "one_step_after": len(_forms(pack, one, 1)),
                }
            )
        rows.append(row)
    return rows


def _read_by_hand(marked: list[Reading], size: int) -> list[str]:
    chosen = list(marked)
    random.Random(SEED).shuffle(chosen)
    rows = []
    for one in chosen[:size]:
        mark = arabic.mark(one)
        rows.append(
            f"{one.spelling_fa}  {one.latin}  {'/'.join(one.bank_groups)}  "
            f"[{mark.found if mark else ''}]  {_head(one.definition_fa)}"
        )
    return rows


def measure(lexicon: Lexicon, depth: int, sample: int) -> dict[str, Any]:
    """Every figure in the module docstring, for this lexicon."""
    pack = load()
    marks = arabic.loaded()
    readings = _readings(lexicon, marks)
    marked: list[Reading] = readings.pop("_marked")
    every: list[Reading] = readings.pop("_all")
    return {
        "lexicon": lexicon.snapshot_id,
        "rule_pack": pack.version,
        "arabic_words": marks.version,
        "readings": readings,
        "one_step_all_readings": _one_step(pack, every),
        "build_pool": _pool(pack, lexicon, depth),
        "compounds": _compounds(pack, lexicon, marked),
        "taking_apart": _taking_apart(pack, lexicon, marked, sample, depth),
        "meaning_examples": _meaning_examples(lexicon),
        "brief_examples": _brief_examples(pack, lexicon),
        "read_by_hand": _read_by_hand(marked, 20),
    }


def main(argv: list[str] | None = None) -> int:
    """Measure, print the summary, write the JSON."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--lexicon", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--depth", type=int, default=2)
    parser.add_argument("--sample", type=int, default=200)
    args = parser.parse_args(argv)

    started = time.monotonic()
    with Lexicon.open(args.lexicon) as lexicon:
        result = measure(lexicon, args.depth, args.sample)
    result["seconds"] = round(time.monotonic() - started)

    r = result["readings"]
    one = result["one_step_all_readings"]
    pool = result["build_pool"]
    comp = result["compounds"]
    apart = result["taking_apart"]
    meant = result["meaning_examples"]
    print(f"lexicon {result['lexicon']}  rules {result['rule_pack']}")
    print(
        f"readings {r['all']:,}: loanwords out {r['loanwords_out']:,}, "
        f"Arabic out {r['arabic_out']:,} {r['arabic_out_by_mark']} "
        f"(letters and tag both {r['letters_and_tag_both']})"
    )
    print(f"  by letter {r['arabic_out_by_letter']}")
    print(
        f"  in word formation {r['in_word_formation_before']:,} → "
        f"{r['in_word_formation_after']:,}"
    )
    print(
        f"one step, every reading: {one['before']:,} → {one['after']:,} forms; "
        f"{one['readings_changed']:,} readings change, "
        f"{one['readings_changed_not_marked']} of them unmarked"
    )
    print(
        f"build pool at depth {pool['depth']}: {pool['marked_in_pool']:,} of "
        f"{pool['pool_readings']:,} readings marked; their forms "
        f"{pool['forms_before']:,} → {pool['forms_after']:,} "
        f"{pool['forms_before_by_category']}"
    )
    print(
        f"compounds: verb partners {comp['verb_partners_before']:,} → "
        f"{comp['verb_partners_after']:,}; front readings "
        f"{comp['front_readings_before']:,} → {comp['front_readings_after']:,}; "
        f"pairings of the marked {comp['pairings_of_marked_before']:,} → "
        f"{comp['pairings_of_marked_after']:,}"
    )
    print(
        f"taking apart: {apart['marked_latin_declined']:,} marked Latin forms "
        f"declined; of {apart['sample']} words built from marked readings "
        f"(of {apart['built_from_marked']:,}), rebuilt {apart['rebuilt_before']} → "
        f"{apart['rebuilt_after']}, accounts {apart['accounts_before']} → "
        f"{apart['accounts_after']}"
    )
    for line in apart["still_rebuilt"]:
        print(f"  still rebuilt: {line}")
    print(f"meaning examples marked: {meant['marked']} of {meant['examples']}")
    for row in meant["list"]:
        print(
            f"  {row['rule']:6} {row['fa']:12} {row['latin'] or '':14} "
            f"{'table ' if row['table'] else ''}{row['out_as']} {row['letters']}"
        )
    for row in result["brief_examples"]:
        if not row["in_bank"]:
            print(f"  {row['fa']}: not in the bank")
        for one in row["readings"]:
            print(
                f"  {row['fa']} {one['latin']} {one['groups']} out as {one['out_as']}"
                f" {one['mark']}: one step {one['one_step_before']} → "
                f"{one['one_step_after']}"
            )
    print("read by hand:")
    for line in result["read_by_hand"]:
        print(f"  {line}")
    print(f"{result['seconds']} s")

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(
            json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
