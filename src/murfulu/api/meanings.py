"""The meaning sentences: our drafts for his review, and his decisions.

Thin, like every route: what counts as a decision lives in
:mod:`murfulu.db.meanings`. His answers of 2026-12-05 (L10, L10b): a sentence
belongs to a rule, we draft, he accepts, corrects or sets aside, and only what
he accepted reaches a reader. This is the place he does that.
"""

from __future__ import annotations

from time import monotonic
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from murfulu.api.auth import Caller, Expert, Store
from murfulu.db import meanings as store
from murfulu.db.models.meanings import (
    ACTIONS,
    BASE,
    BASE_MEANING,
    DOES,
    SENTENCE_STATES,
    VERB,
    MeaningSentence,
)
from murfulu.engine.meaning import Accepted
from murfulu.rules.pack import Rule, RulePack, loaded
from murfulu.rules.source_text import TYPE_FA

router = APIRouter(tags=["meanings"])

#: How long the accepted sentences are kept between reads of the store. A
#: decision made here clears it at once; this only bounds what another
#: process (a second worker) can lag behind.
_TTL_SECONDS = 60.0
_cache: tuple[float, dict[str, tuple[Accepted, ...]]] | None = None


def accepted() -> dict[str, tuple[Accepted, ...]]:
    """The sentences a reader may see, by rule. Empty if the store is down."""
    global _cache
    now = monotonic()
    if _cache is not None and now - _cache[0] < _TTL_SECONDS:
        return _cache[1]
    found = store.load_accepted()
    _cache = (now, found)
    return found


def forget() -> None:
    """Drop the cached sentences, so the next build reads the store again."""
    global _cache
    _cache = None


class DecisionIn(BaseModel):
    """One decision on one sentence."""

    action: str = Field(description=f"one of {', '.join(ACTIONS)}")
    draft_fa: str = Field(
        description="the draft as the screen showed it; refused (409) if it "
        "has been reworded since"
    )
    draft_examples: list[dict[str, Any]] | None = Field(
        default=None,
        description="the examples as the screen showed them; refused (409) if "
        "they have changed since, or if the sentence has examples and these "
        "are missing",
    )
    draft_examples_note_fa: str | None = Field(
        default=None, description="the note on the examples as the screen showed it"
    )
    draft_base_kinds: list[str] | None = Field(
        default=None,
        description="the bases the screen said the sentence is for ([] for every "
        "base); refused (409) if they have changed since, or if the sentence "
        "names bases and these are missing",
    )
    text_fa: str | None = Field(
        default=None,
        description=f"his wording, for 'correct'; may use {BASE}, {BASE_MEANING}, "
        f"{VERB} and {DOES}",
    )
    examples: list[dict[str, Any]] | None = Field(
        default=None,
        description="his examples, for 'correct': ours as {fa, latin, gloss_fa}, "
        "with his explanations, less any he dropped; none keeps ours",
    )
    note_fa: str | None = Field(default=None, description="why, if he says")


def _rule(pack: RulePack, rule_id: str) -> dict[str, Any] | None:
    try:
        rule = pack.by_id(rule_id)
    except KeyError:
        return None
    if not isinstance(rule, Rule):
        return None
    return {
        "id": rule.id,
        "number": str(rule.source.get("number") or ""),
        "kind": rule.kind,
        "affix": rule.affix,
        "label_fa": rule.label_fa,
        "explanation_fa": rule.explanation_fa,
        "examples": list(rule.examples),
        "input_types": list(rule.input_types),
        "output_types": list(rule.output_types),
        "active": rule.active,
    }


def _his_number(pack: RulePack, rule_id: str) -> int:
    """Where the rule stands in his version 4, so the list reads in his order."""
    found = _rule(pack, rule_id)
    number = found["number"] if found else ""
    return int(number) if number.isdigit() else 10**6


def _body(session: Any, pack: RulePack, row: MeaningSentence) -> dict[str, Any]:
    return {
        "id": row.id,
        "rule_id": row.rule_id,
        "sense": row.sense,
        "position": row.position,
        "draft_fa": row.draft_fa,
        "text_fa": row.text_fa,
        "state": row.state,
        "note_en": row.note_en,
        "examples": list(row.examples or []),
        "examples_note_fa": row.examples_note_fa,
        "accepted_examples": row.accepted_examples,
        # Which bases the sentence speaks of, where the rule's senses differ
        # by it (S62): the names and, for the card, their Persian.
        "base_kinds": list(row.base_kinds or []),
        "base_kinds_fa": [TYPE_FA.get(one, one) for one in row.base_kinds or []],
        "rule": _rule(pack, row.rule_id),
        "decisions": [
            {
                "action": one.action,
                "text_fa": one.text_fa,
                "note_fa": one.note_fa,
                "draft_fa": one.draft_fa,
                "draft_examples": one.draft_examples,
                "examples": one.examples,
                "created_at": one.created_at.isoformat() if one.created_at else None,
            }
            for one in store.decisions_on(session, row)
        ],
    }


@router.get("/meanings")
def sentences(
    session: Store,
    who: Caller,
    state: str | None = Query(
        None, description=f"narrow to one of {', '.join(SENTENCE_STATES)}"
    ),
) -> dict[str, Any]:
    """Every meaning sentence, in his rule order; a withdrawn draft only if asked.

    ``counts`` says how many wait, how many he accepted and how many he set
    aside, so the screen can say how far the review has come.
    """
    if state and state not in SENTENCE_STATES:
        raise HTTPException(400, f"state must be one of {', '.join(SENTENCE_STATES)}")
    pack = loaded()
    every = store.sentences(session)
    counts = {name: 0 for name in SENTENCE_STATES}
    for row in every:
        counts[row.state] += 1
    shown = sorted(
        (
            row
            for row in every
            if (row.state == state if state else row.state != "withdrawn")
        ),
        key=lambda row: (_his_number(pack, row.rule_id), row.rule_id, row.position),
    )
    return {
        "count": len(shown),
        "counts": counts,
        "placeholders": {
            "base": BASE,
            "base_meaning": BASE_MEANING,
            "verb": VERB,
            "does": DOES,
        },
        "deciding_as": who.username,
        "sentences": [_body(session, pack, row) for row in shown],
    }


@router.post("/meanings/{sentence_id}/decision", status_code=201)
def decide(
    sentence_id: int, given: DecisionIn, session: Store, who: Expert
) -> dict[str, Any]:
    """Accept, correct or set aside one sentence."""
    try:
        row = store.by_id(session, sentence_id, lock=True)
        store.decide(
            session,
            author=who,
            sentence=row,
            action=given.action,
            text_fa=given.text_fa,
            note_fa=given.note_fa,
            seen_draft_fa=given.draft_fa,
            seen_examples=given.draft_examples,
            seen_examples_note_fa=given.draft_examples_note_fa,
            examples=given.examples,
            seen_base_kinds=given.draft_base_kinds,
        )
    except store.UnknownSentenceError as absent:
        raise HTTPException(404, str(absent)) from None
    except store.DraftChangedError as changed:
        raise HTTPException(409, str(changed)) from None
    except store.MeaningRefusedError as refused:
        raise HTTPException(400, str(refused)) from None
    session.commit()
    forget()
    return _body(session, loaded(), row)
