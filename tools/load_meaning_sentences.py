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

What it does, in whichever database ``MURFULU_DATABASE_URL`` names:

* **adds** each draft the store does not hold;
* **rewords** a draft nobody has decided on, keeping the earlier wording;
* **leaves alone** a sentence he has decided on, and says so;
* **withdraws** a waiting draft that is no longer in the file. Never deletes.

**Dry run by default**, because the database may be production.
"""

from __future__ import annotations

import argparse
import sys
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


def read(path: Path = SENTENCES, pack: RulePack | None = None) -> dict[str, Any]:
    """The file, checked against the rule pack. Raises on anything wrong."""
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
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
        row = store.find(session, rule_id, sense)
        if row is None:
            store.add(
                session,
                rule_id=rule_id,
                sense=sense,
                draft_fa=draft,
                note_en=note,
                position=position,
            )
            plan.added += 1
            plan.say(f"add       {rule_id} {sense}")
            continue
        if row.state in ("accepted", "rejected"):
            plan.kept += 1
            plan.say(f"keep      {rule_id} {sense}  {row.state}; left alone")
            continue
        if store.reword(session, row, draft_fa=draft, note_en=note, position=position):
            plan.reworded += 1
            plan.say(f"reword    {rule_id} {sense}")
        else:
            plan.unchanged += 1
    for row in store.sentences(session, state="draft"):
        if (row.rule_id, row.sense) not in in_file and store.withdraw(session, row):
            plan.withdrawn += 1
            plan.say(f"withdraw  {row.rule_id} {row.sense}  not in the file")
    return plan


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
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Read the drafts, then proofread them or load them (dry run unless --apply)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="write to the store")
    parser.add_argument("--markdown", type=Path, help="write the drafts here")
    parser.add_argument("--file", type=Path, default=SENTENCES)
    args = parser.parse_args(argv)
    data = read(args.file)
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
