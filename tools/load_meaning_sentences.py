"""Put our meaning-sentence drafts into the store, for the linguist to decide on.

    python tools/load_meaning_sentences.py                    # dry run
    python tools/load_meaning_sentences.py --apply            # write it
    python tools/load_meaning_sentences.py --markdown out.md  # proofread

**The drafts live in ``rules/meaning_sentences_fa.yaml``; his decisions live
in the store.** His answer to L10b (2026-12-05): we draft a sentence for each
meaning of each rule, he accepts, corrects or sets it aside, and only accepted
sentences are shown. A draft is ours until he decides, so it is written and
proofread in git and loaded from there, exactly like the questions
(``tools/load_questions.py``).

**Each draft carries its examples** (the project lead, 2026-12-05): the
words and their explanations are written in the same file, and what the
corpus and Dehkhoda say about each word is measured by
``tools/count_meaning_examples.py`` into ``rules/meaning_examples_corpus.yaml``
and joined here. An example whose word was not counted, or that is neither in
his table nor seen in the corpus, stops the load before anything is written.

What it does, in whichever database ``MURFULU_DATABASE_URL`` names:

* **adds** each draft the store does not hold;
* **rewords** a draft nobody has decided on, keeping the earlier wording and
  examples;
* **leaves alone** a sentence he has decided on, its examples included, and
  says so;
* **withdraws** a waiting draft that is no longer in the file. Never deletes.

**Dry run by default**, because the database may be production.
"""

from __future__ import annotations

import argparse
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy.orm import Session

from murfulu.db import meanings as store
from murfulu.db.session import session_scope
from murfulu.rules.pack import Rule, RulePack, loaded

ROOT = Path(__file__).resolve().parent.parent
SENTENCES = ROOT / "rules" / "meaning_sentences_fa.yaml"
COUNTS = ROOT / "rules" / "meaning_examples_corpus.yaml"

#: Below this many examples the corpus attests, a sentence must say why.
ATTESTED_ENOUGH = 3


@dataclass
class Plan:
    """What a load would do, one line per sentence."""

    lines: list[str] = field(default_factory=list)
    added: int = 0
    reworded: int = 0
    unchanged: int = 0
    kept: int = 0
    withdrawn: int = 0

    def say(self, line: str) -> None:
        """Note one line of the plan."""
        self.lines.append(line)


def _with_counts(
    examples: list[dict[str, Any]], words: dict[str, Any], what: str
) -> list[dict[str, Any]]:
    """Our examples with what the corpus and Dehkhoda say about each word."""

    def measured(spelling: str) -> dict[str, Any]:
        if spelling not in words:
            raise ValueError(
                f"{what}: {spelling} has not been counted; run "
                "tools/count_meaning_examples.py"
            )
        return dict(words[spelling])

    joined = []
    for example in examples:
        word = measured(str(example["fa"]))
        corpus = {key: word[key] for key in ("count", "texts", "authors")}
        joined.append(
            {
                **{k: v for k, v in example.items() if k != "also"},
                "corpus": corpus if corpus["count"] else None,
                "dehkhoda": bool(word["dehkhoda"]),
                "also": [
                    {
                        "fa": str(other),
                        "corpus": {
                            key: measured(str(other))[key]
                            for key in ("count", "texts", "authors")
                        },
                    }
                    for other in example.get("also") or []
                ],
            }
        )
    return joined


def _folded(latin: str) -> str:
    """A Latin spelling with no case, no marks and nothing but its letters."""
    bare = unicodedata.normalize("NFKD", latin.lower())
    return "".join(c for c in bare if c.isalpha() and not unicodedata.combining(c))


def _apart(one: str, other: str) -> int:
    """How many letters must change to turn *one* into *other* (Levenshtein)."""
    row = list(range(len(other) + 1))
    for at, letter in enumerate(one, 1):
        before, row[0] = row[0], at
        for to, theirs in enumerate(other, 1):
            before, row[to] = (
                row[to],
                min(row[to] + 1, row[to - 1] + 1, before + (letter != theirs)),
            )
    return row[-1]


def in_his_table(latin: str, rule: Rule) -> bool:
    """Whether an example marked ``table`` is one of his table's own words.

    The mark lets a word the corpus lacks be shown, so it is checked, not
    trusted. His table's Latin has slips the examples correct (*Gotfār* for
    *Goftār*, *eyktā* for *yektā*), so a word counts as his within two
    letters, case and marks aside; a word his table split in two (*Dustg*,
    *ani*) is joined first, and only there: a piece of three letters or
    fewer, never two whole words.
    """
    word = _folded(latin)
    his = [_folded(one) for one in rule.examples]
    his += [
        first + second
        for first, second in zip(his, his[1:], strict=False)
        if len(second) <= 3
    ]
    return any(_apart(word, one) <= 2 for one in his if one)


def read(
    path: Path = SENTENCES, pack: RulePack | None = None, counts: Path = COUNTS
) -> dict[str, Any]:
    """The file, checked against the pack, its examples counted. Raises if wrong."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    measured = (
        yaml.safe_load(counts.read_text(encoding="utf-8")) if counts.exists() else {}
    )
    words = (measured or {}).get("words") or {}
    pack = pack or loaded()
    rules = {rule.id: rule for rule in pack.rules}
    seen: set[tuple[str, str]] = set()
    for one in data.get("sentences") or []:
        key = (one["rule"], one["sense"])
        if key in seen:
            raise ValueError(f"{key[0]} {key[1]} is drafted twice")
        seen.add(key)
        rule = rules.get(one["rule"])
        if not isinstance(rule, Rule):
            raise ValueError(f"{one['rule']} is not a rule in the pack")
        if not rule.active:
            raise ValueError(f"{one['rule']} is retired; it builds nothing to mean")
        draft = str(one.get("draft_fa") or "").strip()
        if not draft:
            raise ValueError(f"{one['rule']} {one['sense']} has no draft")
        if stray := store.unknown_placeholders(draft):
            raise ValueError(f"{one['rule']} {one['sense']}: unknown {stray}")
        what = f"{one['rule']} {one['sense']}"
        # The bases a sentence is for must be bases its rule takes: a kind
        # the rule never runs on would hide the sentence from every word.
        try:
            kinds = store.base_kinds(one.get("base_kinds"), what)
        except store.MeaningRefusedError as refused:
            raise ValueError(str(refused)) from None
        if stray_kinds := [k for k in kinds or [] if k not in rule.input_types]:
            raise ValueError(
                f"{what}: base_kinds {stray_kinds} are not bases {rule.id} takes "
                f"({', '.join(rule.input_types)})"
            )
        if not one.get("examples"):
            raise ValueError(f"{what} has no examples")
        for example in one["examples"]:
            if example.get("table") and not in_his_table(example["latin"], rule):
                raise ValueError(
                    f"{what}: {example['fa']} ({example['latin']}) is marked as "
                    f"his table's, but his table has {', '.join(rule.examples)}"
                )
        try:
            one["examples"] = store.checked_examples(
                _with_counts(one.get("examples") or [], words, what), what
            )
        except store.MeaningRefusedError as refused:
            raise ValueError(str(refused)) from None
        attested = sum(1 for example in one["examples"] if example["corpus"])
        if attested < ATTESTED_ENOUGH and not one.get("examples_note_fa"):
            raise ValueError(
                f"{what} has {attested} examples the corpus attests; "
                "say why in examples_note_fa"
            )
    return data


def load(session: Session, data: dict[str, Any]) -> Plan:
    """Apply the file to the store in this session. The caller commits or not."""
    plan = Plan()
    # Every row held until the caller commits or rolls back: a decision made
    # meanwhile waits, then sees what was written, and a draft he accepts
    # while this runs can be neither reworded nor withdrawn under him.
    store.sentences(session, lock=True)
    in_file: set[tuple[str, str]] = set()
    positions: Counter[str] = Counter()
    for one in data.get("sentences") or []:
        rule_id, sense = one["rule"], one["sense"]
        in_file.add((rule_id, sense))
        position = positions[rule_id]
        positions[rule_id] += 1
        draft, note = one["draft_fa"].strip(), one.get("note_en")
        examples, examples_note = one.get("examples") or [], one.get("examples_note_fa")
        kinds = one.get("base_kinds")
        row = store.find(session, rule_id, sense)
        if row is None:
            store.add(
                session,
                rule_id=rule_id,
                sense=sense,
                draft_fa=draft,
                note_en=note,
                position=position,
                examples=examples,
                examples_note_fa=examples_note,
                kinds=kinds,
            )
            plan.added += 1
            plan.say(f"add       {rule_id} {sense}")
            continue
        if row.state in ("accepted", "rejected"):
            plan.kept += 1
            plan.say(f"keep      {rule_id} {sense}  {row.state}; left alone")
            continue
        if store.reword(
            session,
            row,
            draft_fa=draft,
            note_en=note,
            position=position,
            examples=examples,
            examples_note_fa=examples_note,
            kinds=kinds,
        ):
            plan.reworded += 1
            plan.say(f"reword    {rule_id} {sense}")
        else:
            plan.unchanged += 1
    for row in store.sentences(session, state="draft"):
        if (row.rule_id, row.sense) not in in_file and store.withdraw(session, row):
            plan.withdrawn += 1
            plan.say(f"withdraw  {row.rule_id} {row.sense}  not in the file")
    return plan


def tally(data: dict[str, Any]) -> str:
    """How many sentences and examples the file holds, and how thinly attested."""
    sentences = data.get("sentences") or []
    examples = [ex for one in sentences for ex in one.get("examples") or []]
    by_rule: Counter[str] = Counter()
    for one in sentences:
        listed = one.get("examples") or []
        by_rule[one["rule"]] += sum(1 for ex in listed if ex["corpus"])
    thin = sorted(rule for rule, seen in by_rule.items() if seen < ATTESTED_ENOUGH)
    return (
        f"file: {len(sentences)} sentences for {len(by_rule)} rules, "
        f"{len(examples)} examples ({sum(1 for ex in examples if ex['corpus'])} "
        f"seen in the corpus, {sum(1 for ex in examples if ex.get('table'))} from "
        f"his table, {sum(1 for ex in examples if not ex.get('fits', True))} marked "
        f"as not fitting); {len(thin)} rules with fewer than {ATTESTED_ENOUGH} "
        f"attested examples{': ' + ', '.join(thin) if thin else ''}"
    )


def markdown(data: dict[str, Any], pack: RulePack | None = None) -> str:
    """The drafts as one Persian page, by the linguist's rule numbers."""
    pack = pack or loaded()
    rules = {rule.id: rule for rule in pack.rules}
    lines = ["# پیش‌نویس جمله‌های معنا", ""]
    for one in data.get("sentences") or []:
        rule = rules[one["rule"]]
        number = rule.source.get("number", "")
        lines.append(
            f"- **{number}** ({rule.id}, {rule.affix or rule.label_fa}, "
            f"{one['sense']}) — {one['draft_fa'].strip()}"
        )
        for example in one.get("examples") or []:
            corpus = example.get("corpus")
            seen = (
                f"پیکره {corpus['count']}/{corpus['texts']}/{corpus['authors']}"
                if corpus
                else "در پیکره نیست"
            )
            mark = " (جمله نمی‌نشیند)" if not example.get("fits", True) else ""
            table = "جدول، " if example.get("table") else ""
            lines.append(
                f"  - {example['fa']} *{example['latin']}*{mark}: "
                f"{example['gloss_fa']} ({table}{seen})"
            )
        if one.get("examples_note_fa"):
            lines.append(f"  - _{one['examples_note_fa']}_")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Read the drafts, then proofread them or load them (dry run unless --apply)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write to the store")
    parser.add_argument("--markdown", type=Path, help="write the drafts here")
    parser.add_argument("--file", type=Path, default=SENTENCES)
    parser.add_argument("--counts", type=Path, default=COUNTS)
    args = parser.parse_args(argv)
    data = read(args.file, counts=args.counts)
    print(tally(data))
    if args.markdown:
        args.markdown.write_text(markdown(data), encoding="utf-8")
        print(f"markdown  {args.markdown}")
        return 0
    with session_scope() as session:
        plan = load(session, data)
        for line in plan.lines:
            print(line)
        print(
            f"{plan.added} added, {plan.reworded} reworded, {plan.unchanged} "
            f"unchanged, {plan.kept} kept (decided), {plan.withdrawn} withdrawn"
        )
        if args.apply:
            session.commit()
            print("applied")
        else:
            session.rollback()
            print("dry run: nothing written (--apply to write)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
