"""Bring the counts behind the Behnevis questions up to date, in one command.

    python tools/behnevis_questions.py DOCUMENTS.json            # check
    python tools/behnevis_questions.py DOCUMENTS.json --write    # record

The Behnevis questions to the linguist (L58–L65 in ``rules/questions_fa.yaml``)
each quote counts: how many words of the linguist's examples and of the four
corpus texts each option would change (``tools/behnevis_proposals.py``), and
behind them the words of the gold check that differ for that reason
(``tools/measure_behnevis_gold.py``, ``murfulu.behnevis.gold_causes``). Every
fix to the system can move them. This runs both on the system as it stands and
sets the result against the record, ``rules/behnevis_question_counts.yaml``:

- **check** (the default) prints every count and example that moved, every
  question whose gold cause has gone (its difference may have been ours and is
  now fixed: drop the question or the example), and every count the
  question's Persian no longer states; it exits 1 when any of these is found.
- **--write** records the fresh counts and examples. The Persian of a question
  is written by a person, so a moved count is then reworded by hand, and the
  check passes again once the text states the new number.

L66 (Arabic sentences) is counted by hand and is not covered.

``DOCUMENTS.json``, ``MURFULU_BEHNEVIS_PATH`` and ``MURFULU_LEXICON_PATH`` as for
``tools/measure_behnevis_gold.py``. Documented in ``docs/RULE_PACK.md``.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from murfulu.behnevis import gold, serve

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import behnevis_proposals as proposals  # noqa: E402
import measure_behnevis_gold as gold_check  # noqa: E402

ROOT = HERE.parent
QUESTIONS = ROOT / "rules" / "questions_fa.yaml"
RECORD = ROOT / "rules" / "behnevis_question_counts.yaml"

#: Each question's gold causes: the differences of the gold check it is about.
#: An empty list: the question was raised by the corpus, not by the examples.
CAUSES: dict[str, list[str]] = {
    "L58": ["c_pronoun_apart"],
    "L59": ["b_counted_noun"],
    "L60": ["b_light_verb_noun"],
    "L61": ["b_verse_capital"],
    "L62": ["b_glide"],
    "L63": ["c_stressed_list"],
    "L64": [],
    "L65": ["c_conjunction_apart"],
}

#: Numbers as the questions write them in words; larger ones in digits.
_WORDS = [
    "هیچ", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه", "ده",
    "یازده", "دوازده", "سیزده", "چهارده", "پانزده", "شانزده", "هفده", "هجده",
    "نوزده", "بیست",
]  # fmt: skip
_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fresh(
    documents: dict[str, dict[str, Any]], path: Path = gold.GOLD
) -> dict[str, Any]:
    """The counts of every question, measured on the system as it stands."""
    run = gold_check.run(documents, path)
    counts = proposals.count_all(
        proposals.book_lines(run), proposals.corpus_lines(documents)
    )
    by_cause: Counter[tuple[str, str]] = Counter()
    for line in run["lines"]:
        for _, cause in line.get("causes", []):
            by_cause[(cause, line.get("half", "dev"))] += 1
    out: dict[str, Any] = {}
    for reference, found in counts.items():
        out[reference] = {
            "options": found,
            "gold": {
                cause: {
                    "development": by_cause[(cause, "dev")],
                    "held_out": by_cause[(cause, "held")],
                }
                for cause in CAUSES.get(reference, [])
            },
        }
    return out


def changes(recorded: dict[str, Any], now: dict[str, Any]) -> list[str]:
    """What moved between the record and now, one line each."""
    out: list[str] = []
    for reference in sorted(set(recorded) | set(now)):
        before, after = recorded.get(reference), now.get(reference)
        if before is None or after is None:
            out.append(
                f"{reference}: {'new' if before is None else 'no longer counted'}"
            )
            continue
        for name in sorted(set(before["options"]) | set(after["options"])):
            old, new = before["options"].get(name), after["options"].get(name)
            if old != new:
                out.append(f"{reference} {name}: {_short(old)} -> {_short(new)}")
        for cause, halves in after["gold"].items():
            if halves != before["gold"].get(cause):
                out.append(
                    f"{reference} gold {cause}: {before['gold'].get(cause)} -> {halves}"
                )
    return out


def _short(value: Any) -> str:
    if isinstance(value, dict):
        return f"{value.get('n')} {value.get('examples')}"
    return str(value)


def gone(now: dict[str, Any]) -> list[str]:
    """Questions whose differences in the gold check are all gone."""
    return [
        f"{reference}: no word of the gold check differs for {', '.join(entry['gold'])}"
        " any more; drop the question or its example if the difference was ours"
        for reference, entry in now.items()
        if entry["gold"]
        and not any(sum(halves.values()) for halves in entry["gold"].values())
    ]


def stated(n: int, text: str) -> bool:
    """Whether a Persian text states the number ``n``, in words or digits."""
    forms = [str(n).translate(_DIGITS)]
    if n < len(_WORDS):
        forms.append(_WORDS[n])
    return any(
        re.search(rf"(?<![\w‌]){re.escape(form)}(?![\w‌])", text) for form in forms
    )


def unstated(questions: list[dict[str, Any]], now: dict[str, Any]) -> list[str]:
    """Counts of the examples that a question's Persian does not state."""
    out: list[str] = []
    for question in questions:
        entry = now.get(question.get("reference", ""))
        if entry is None:
            continue
        text = "\n".join(
            [question.get("question_fa", "")]
            + [choice.get("text_fa", "") for choice in question.get("choices", [])]
        )
        for name, value in entry["options"].items():
            if name.endswith("_book") and not stated(int(value["n"]), text):
                reference = question["reference"]
                out.append(
                    f"{reference}: the Persian does not state {name} = {value['n']}"
                )
    return out


def main(argv: list[str] | None = None) -> int:
    """Check, or record with ``--write``."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("documents", type=Path, nargs="+")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    if serve.loaded() is None:
        raise SystemExit("no model: set MURFULU_BEHNEVIS_PATH and MURFULU_LEXICON_PATH")
    documents = {
        doc["document_id"]: doc
        for path in args.documents
        for doc in json.loads(path.read_text(encoding="utf-8"))
    }
    now = fresh(documents)
    recorded = (
        yaml.safe_load(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}
    )
    questions = yaml.safe_load(QUESTIONS.read_text(encoding="utf-8"))["questions"]
    moved = changes(recorded or {}, now)
    found = {
        "moved since the record": moved,
        "questions whose difference is gone": gone(now),
        "counts the Persian does not state": unstated(questions, now),
    }
    for heading, lines in found.items():
        print(f"{heading}: {len(lines) or 'none'}")
        for line in lines:
            print(f"  {line}")
    if args.write:
        header = (
            "# Written by tools/behnevis_questions.py --write: the counts and\n"
            "# examples behind the Behnevis questions L58–L65, on the system as it\n"
            "# stood.\n"
            "# Do not edit by hand; run the tool again.\n"
        )
        RECORD.write_text(
            header
            + yaml.safe_dump(now, allow_unicode=True, sort_keys=False, width=100),
            encoding="utf-8",
        )
        print(f"recorded in {RECORD.relative_to(ROOT)}")
        moved = []
    return (
        1
        if moved
        or found["questions whose difference is gone"]
        or found["counts the Persian does not state"]
        else 0
    )


if __name__ == "__main__":
    raise SystemExit(main())
