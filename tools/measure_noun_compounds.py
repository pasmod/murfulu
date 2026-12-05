r"""What rule 226, nām + nām (the linguist's answer to L28), adds — measured.

    python tools/measure_noun_compounds.py --lexicon data/lexicon-20261111.sqlite \\
        --out build/noun-compounds-20261111.json

The linguist ruled on 2026-12-05 that two nouns joined with nothing between
them are a rule of their own, his rule 226 (N-145). Over the dictionary it is
a product, every nām against every nām, so before it went live this counts:

* **the pool**: how many readings may stand on either side (a nām, or a
  kārnām, since ``karnam_counts_as_nam`` is on), and so how many words one
  step of the rule would build if it were run over the whole lexicon, and how
  many one ordinary noun would get;
* **the build screen** (``/generate``): the forms and the time for frequent
  nouns at two steps, with the rule switched off and on. The build screen
  runs only the affix rules, so the two must be equal; this proves it;
* **the dictionary's own compounds**: every reading whose Persian splits into
  two spellings that are both nām readings and that rule 226, filled with
  those two, builds with the same letters in both scripts (کارخانه from کار
  and خانه), not counting the zero-width non-joiner and capitals, which the
  dictionary writes unevenly (خانه‌باغ or خانهباغ, Xānebāq or XāneBāq). How
  many of them it writes exactly as the dictionary does is counted apart.
  That is how many headwords the rule explains, which is what a rule is for;
  it is not a count of what the corpus attests.

Read-only; needs the real lexicon. Prints a summary and writes JSON.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter
from dataclasses import replace
from pathlib import Path
from typing import Any

from murfulu.compounding import partners_from
from murfulu.engine.affix import CannotApplyError, Word
from murfulu.engine.compound import fill
from murfulu.generation import from_reading
from murfulu.lexicon.bank import is_excluded, word_classes_of
from murfulu.lexicon.categories import UnmappableCategoryError
from murfulu.lexicon.entries import Reading
from murfulu.lexicon.store import Lexicon
from murfulu.rules.pack import Rule, RulePack, loaded

RULE = "N-145"

#: Frequent nouns the build screen is timed on (DEPLOY §33 timed خانه and دل).
TIMED = ("خانه", "دل", "آب")

#: The classes a nām slot takes once kārnām counts as nām.
NAM = ("nam", "karnam")


def _classes(reading: Reading) -> tuple[str, ...]:
    try:
        return word_classes_of(reading)
    except UnmappableCategoryError:
        return ()


def _switched(pack: RulePack, active: bool) -> RulePack:
    rules = [
        replace(rule, active=active) if rule.id == RULE else rule for rule in pack.rules
    ]
    return replace(pack, rules=rules)


def _build(pack: RulePack, lexicon: Lexicon, word: str) -> tuple[int, float]:
    """Distinct forms at two steps over every reading, and the seconds taken."""
    start = time.perf_counter()
    forms: set[tuple[str, str]] = set()
    for reading in lexicon.by_spelling(word):
        forms |= {(f.fa, f.latin) for f in from_reading(pack, reading, depth=2).forms}
    return len(forms), time.perf_counter() - start


def _word(reading: Reading) -> Word:
    """A nām reading as a slot filler (a kārnām is accepted in a nām slot)."""
    word_class = next(one for one in _classes(reading) if one in NAM)
    return Word(latin=reading.latin, fa=reading.spelling_fa, word_class=word_class)


def _rebuilds(
    rule: Rule, reading: Reading, front: Reading, behind: Reading
) -> str | None:
    """``exact`` or ``letters`` if the rule, filled with these two, writes it.

    ``letters``: the same letters, but a zero-width non-joiner or a capital
    differs from the dictionary's spelling.
    """
    try:
        form = fill(rule, _word(front), _word(behind))
    except CannotApplyError:
        return None
    if form.fa == reading.spelling_fa and form.latin == reading.latin:
        return "exact"
    if (
        form.fa.replace("\u200c", "") == reading.spelling_fa.replace("\u200c", "")
        and form.latin.lower() == reading.latin.lower()
    ):
        return "letters"
    return None


def _explained(
    rule: Rule, readings: list[Reading], by_fa: dict[str, list[Reading]]
) -> list[dict[str, Any]]:
    """Every nām reading rule 226 rebuilds from two nām readings."""
    found = []
    for reading in readings:
        whole = reading.spelling_fa.replace("‌", "")
        matches = [
            (how, front, behind)
            for cut in range(1, len(whole))
            for front in by_fa.get(whole[:cut], [])
            for behind in by_fa.get(whole[cut:], [])
            if (how := _rebuilds(rule, reading, front, behind))
        ]
        if matches:
            how, front, behind = min(matches, key=lambda m: m[0] != "exact")
            found.append(
                {
                    "word": reading.spelling_fa,
                    "latin": reading.latin,
                    "front": front.spelling_fa,
                    "behind": behind.spelling_fa,
                    "exact": how == "exact",
                }
            )
    return found


def measure(lexicon: Lexicon) -> dict[str, Any]:
    """Every figure in the module docstring, for this lexicon."""
    on = loaded()
    rule = next(r for r in on.rules if r.id == RULE)
    if not rule.active:
        raise SystemExit(f"{RULE} is not active in the shipped pack")
    off = _switched(on, active=False)

    readings = [
        one
        for one in lexicon.all_readings()
        if not is_excluded(one) and set(_classes(one)) & set(NAM)
    ]
    by_fa: dict[str, list[Reading]] = {}
    for one in readings:
        by_fa.setdefault(one.spelling_fa.replace("‌", ""), []).append(one)
    spellings = len(by_fa)

    timed = {}
    for word in TIMED:
        before, seconds_before = _build(off, lexicon, word)
        after, seconds_after = _build(on, lexicon, word)
        timed[word] = {
            "forms_off": before,
            "forms_on": after,
            "seconds_off": round(seconds_before, 2),
            "seconds_on": round(seconds_after, 2),
        }

    explained = _explained(rule, readings, by_fa)
    behind = Counter(one["behind"] for one in explained)
    # A second part that is also a suffix (دان, گری) or a verb stem (پاش,
    # خور) may be another rule's word: نمکدان is -dān, آب‌پاش is nām + the
    # present stem. Counted apart, so the plain count is read as a ceiling.
    suffixes = {
        (r.affix_fa or "").replace("\u200c", "")
        for r in on.rules
        if r.active and r.kind == "suffix" and r.affix_fa
    }
    stems = {
        stem.fa
        for verb in partners_from(lexicon).verbs
        for stem in (verb.past_stem, verb.present_stem)
    }
    as_suffix = sum(1 for one in explained if one["behind"] in suffixes)
    as_stem = sum(
        1
        for one in explained
        if one["behind"] in stems and one["behind"] not in suffixes
    )
    return {
        "lexicon": lexicon.snapshot_id,
        "rule_pack": on.version,
        "pool": {
            "nam_readings": len(readings),
            "nam_spellings": spellings,
            "one_step_if_free": len(readings) ** 2,
            "per_noun_if_free": len(readings),
        },
        "build_screen_two_steps": timed,
        "dictionary_compounds": {
            "count": len(explained),
            "exact": sum(1 for one in explained if one["exact"]),
            "share_of_nam_readings": round(len(explained) / len(readings), 4),
            "second_part_also_a_suffix": as_suffix,
            "second_part_also_a_verb_stem": as_stem,
            "neither": len(explained) - as_suffix - as_stem,
            "commonest_second_part": behind.most_common(15),
            "sample": explained[:40],
        },
    }


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lexicon", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    with Lexicon.open(args.lexicon) as lexicon:
        result = measure(lexicon)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
    summary = {k: v for k, v in result.items() if k != "dictionary_compounds"}
    summary["dictionary_compounds"] = {
        k: v for k, v in result["dictionary_compounds"].items() if k != "sample"
    }
    json.dump(summary, sys.stdout, ensure_ascii=False, indent=1)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
