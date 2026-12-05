"""Meaning sentences: our drafts, his decisions, and what a reader may see.

What counts as a decision lives here and nowhere else; the route and the
loader are thin. See :mod:`murfulu.db.models.meanings` for why the tables are
shaped as they are (the linguist's answers to L10 and L10b, 2026-12-05).
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from murfulu.db.config import DatabaseNotConfiguredError
from murfulu.db.models import User
from murfulu.db.models.meanings import (
    ACTIONS,
    BASE,
    BASE_MEANING,
    MeaningSentence,
    MeaningSentenceDecision,
)

#: A placeholder in a sentence: anything in braces.
_PLACEHOLDER = re.compile(r"\{[^{}]*\}")

#: The placeholders a sentence may use. Anything else in braces would reach a
#: reader as raw text, so it is refused on the way in.
KNOWN = frozenset({BASE, BASE_MEANING})


class MeaningRefusedError(ValueError):
    """A decision or a draft that cannot be stored. The message says why."""


class UnknownSentenceError(LookupError):
    """No sentence with that id."""


class DraftChangedError(MeaningRefusedError):
    """The draft was reworded after the reviewer read it.

    A decision is on the wording he saw. If our loader replaced it in the
    meantime, accepting would accept a sentence he never read.
    """


def unknown_placeholders(text: str) -> list[str]:
    """What in *text* no reader could have filled in.

    An unknown placeholder, and a brace on its own: «{پایه» never closes and
    «{{پایه}}» leaves «{…}» around the base, and either would reach a reader
    as raw braces.
    """
    found = [one for one in _PLACEHOLDER.findall(text) if one not in KNOWN]
    rest = text
    for one in (*KNOWN, *found):
        rest = rest.replace(one, "")
    if "{" in rest or "}" in rest:
        found.append("a brace on its own")
    return found


def _checked(text: str, what: str) -> str:
    cleaned = " ".join((text or "").split())
    if not cleaned:
        raise MeaningRefusedError(f"{what} is empty")
    if stray := unknown_placeholders(cleaned):
        raise MeaningRefusedError(
            f"{what} has {', '.join(stray)}; "
            f"only {BASE} and {BASE_MEANING} are filled in"
        )
    return cleaned


def sentences(
    session: Session,
    *,
    state: str | None = None,
    rule_id: str | None = None,
    lock: bool = False,
) -> list[MeaningSentence]:
    """Every sentence, by rule and then in the file's order.

    *lock* holds the rows until the transaction ends (``FOR UPDATE``), so a
    decision made meanwhile waits and then sees what the loader wrote.
    """
    query = select(MeaningSentence)
    if lock:
        query = query.with_for_update()
    if state:
        query = query.where(MeaningSentence.state == state)
    if rule_id:
        query = query.where(MeaningSentence.rule_id == rule_id)
    query = query.order_by(MeaningSentence.rule_id, MeaningSentence.position)
    return list(session.scalars(query))


def by_id(session: Session, sentence_id: int, *, lock: bool = False) -> MeaningSentence:
    """One sentence, or :class:`UnknownSentenceError`.

    *lock* holds the row until the transaction ends, and reads it as it was
    last committed, so a decision is checked against the current draft.
    """
    query = select(MeaningSentence).where(MeaningSentence.id == sentence_id)
    if lock:
        query = query.with_for_update().execution_options(populate_existing=True)
    found = session.scalars(query).one_or_none()
    if found is None:
        raise UnknownSentenceError(f"no meaning sentence {sentence_id}")
    return found


def find(session: Session, rule_id: str, sense: str) -> MeaningSentence | None:
    """The sentence for this meaning of this rule, if there is one."""
    return session.scalars(
        select(MeaningSentence).where(
            MeaningSentence.rule_id == rule_id, MeaningSentence.sense == sense
        )
    ).one_or_none()


def add(
    session: Session,
    *,
    rule_id: str,
    sense: str,
    draft_fa: str,
    note_en: str | None = None,
    position: int = 0,
) -> MeaningSentence:
    """A new draft, waiting for him."""
    row = MeaningSentence(
        rule_id=rule_id,
        sense=sense,
        position=position,
        draft_fa=_checked(draft_fa, f"the draft for {rule_id} {sense}"),
        note_en=note_en,
        state="draft",
    )
    session.add(row)
    session.flush()
    return row


def reword(
    session: Session,
    row: MeaningSentence,
    *,
    draft_fa: str,
    note_en: str | None = None,
    position: int = 0,
) -> bool:
    """Put a new draft in place of an undecided one. True if anything changed.

    **A decided sentence is left alone**: he accepted, corrected or set aside
    that wording, and changing it under him would change what he decided on.
    A withdrawn draft that is in the file again comes back as a draft.
    """
    if row.state in ("accepted", "rejected"):
        raise MeaningRefusedError(
            f"{row.rule_id} {row.sense} is {row.state}; "
            "a decided sentence is not reworded"
        )
    draft = _checked(draft_fa, f"the draft for {row.rule_id} {row.sense}")
    changed = (row.draft_fa, row.note_en, row.position, row.state) != (
        draft,
        note_en,
        position,
        "draft",
    )
    if not changed:
        return False
    if row.draft_fa != draft:
        context = dict(row.context or {})
        context["reworded"] = [
            *context.get("reworded", []),
            {"draft_fa": row.draft_fa, "until": datetime.now(UTC).isoformat()},
        ]
        row.context = context
    row.draft_fa, row.note_en = draft, note_en
    row.position, row.state = position, "draft"
    session.flush()
    return True


def withdraw(session: Session, row: MeaningSentence) -> bool:
    """Take back a draft nobody has decided on. True if it was waiting."""
    if row.state != "draft":
        return False
    row.state = "withdrawn"
    session.flush()
    return True


def decide(
    session: Session,
    *,
    author: User,
    sentence: MeaningSentence,
    action: str,
    text_fa: str | None = None,
    note_fa: str | None = None,
    seen_draft_fa: str | None = None,
) -> MeaningSentenceDecision:
    """Record his decision and set what a reader sees.

    ``accept`` shows the draft as it stands; ``correct`` shows his wording;
    ``reject`` shows nothing. A later decision replaces an earlier one — he
    can change his mind — and the earlier one stays on record.

    *seen_draft_fa* is the draft as the screen showed it; if it is not the
    draft now, :class:`DraftChangedError`, because he would be deciding on a
    wording he never read.
    """
    if action not in ACTIONS:
        raise MeaningRefusedError(f"action must be one of {', '.join(ACTIONS)}")
    if sentence.state == "withdrawn":
        raise MeaningRefusedError("this draft was taken back; nothing to decide")
    if seen_draft_fa is not None and seen_draft_fa != sentence.draft_fa:
        raise DraftChangedError(
            "the draft was reworded after it was shown; read it again first"
        )
    corrected = None
    if action == "correct":
        corrected = _checked(text_fa or "", "the correction")
    note = " ".join((note_fa or "").split()) or None
    made = MeaningSentenceDecision(
        sentence_id=sentence.id,
        author_id=author.id,
        action=action,
        text_fa=corrected,
        note_fa=note,
        draft_fa=sentence.draft_fa,
    )
    session.add(made)
    if action == "reject":
        sentence.state, sentence.text_fa = "rejected", None
    else:
        sentence.state = "accepted"
        sentence.text_fa = corrected or sentence.draft_fa
    session.flush()
    return made


def decisions_on(
    session: Session, sentence: MeaningSentence
) -> Sequence[MeaningSentenceDecision]:
    """Every decision on this sentence, oldest first."""
    return list(
        session.scalars(
            select(MeaningSentenceDecision)
            .where(MeaningSentenceDecision.sentence_id == sentence.id)
            .order_by(MeaningSentenceDecision.id)
        )
    )


def accepted_by_rule(session: Session) -> dict[str, tuple[str, ...]]:
    """What a reader may see: each rule's accepted sentences, in order."""
    found: dict[str, list[str]] = {}
    for row in sentences(session, state="accepted"):
        if row.text_fa:
            found.setdefault(row.rule_id, []).append(row.text_fa)
    return {rule: tuple(texts) for rule, texts in found.items()}


def load_accepted() -> dict[str, tuple[str, ...]]:
    """The accepted sentences, read in a session of their own.

    **Empty when the store cannot be reached**: a word is still built without
    one, it only says nothing about its meaning — which is what a reader
    would see before anything was accepted, and never a wrong sentence.
    """
    from murfulu.db.session import session_scope

    try:
        with session_scope() as session:
            return accepted_by_rule(session)
    except (DatabaseNotConfiguredError, SQLAlchemyError):
        return {}
