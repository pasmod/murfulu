"""Meaning sentences: our drafts, his decisions, and what a reader may see.

What counts as a decision lives here and nowhere else; the route and the
loader are thin. See :mod:`murfulu.db.models.meanings` for why the tables are
shaped as they are (the linguist's answers to L10 and L10b, 2026-12-05).
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from murfulu.db.config import DatabaseNotConfiguredError
from murfulu.db.models import User
from murfulu.db.models.meanings import (
    ACTIONS,
    BASE,
    BASE_MEANING,
    DOES,
    VERB,
    MeaningSentence,
    MeaningSentenceDecision,
)
from murfulu.engine.meaning import Accepted

#: A placeholder in a sentence: anything in braces.
_PLACEHOLDER = re.compile(r"\{[^{}]*\}")

#: The placeholders a sentence may use. Anything else in braces would reach a
#: reader as raw text, so it is refused on the way in.
KNOWN = frozenset({BASE, BASE_MEANING, VERB, DOES})

#: How many examples a sentence may carry. The project lead's brief asks for
#: three to five, and our drafts stop at five so the list stays readable on a
#: phone, except that every word of his own table is shown: his table names
#: up to seven for one rule. The ceiling leaves him room for one more.
MAX_EXAMPLES = 8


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
            f"only {', '.join(sorted(KNOWN))} are filled in"
        )
    return cleaned


def _said(value: object, what: str) -> str:
    """A line of Persian or Latin, its spaces tidied, never empty or braced."""
    cleaned = " ".join(str(value or "").split())
    if not cleaned:
        raise MeaningRefusedError(f"{what} is empty")
    if "{" in cleaned or "}" in cleaned:
        raise MeaningRefusedError(f"{what} has a brace; an example is not a template")
    return cleaned


def _counts(value: object, what: str) -> dict[str, int] | None:
    """Corpus counts as stored: how often, in how many texts, by how many authors."""
    if value is None:
        return None
    if not isinstance(value, dict):
        raise MeaningRefusedError(f"{what} is not a set of counts")
    try:
        counts = {key: int(value[key]) for key in ("count", "texts", "authors")}
    except (KeyError, TypeError, ValueError):
        raise MeaningRefusedError(
            f"{what} needs count, texts and authors as whole numbers"
        ) from None
    if counts["count"] <= 0:
        return None
    return counts


def checked_examples(items: object, what: str) -> list[dict[str, Any]]:
    """Our examples for one sentence, checked and tidied. Refuses rather than guesses.

    Each is a word (``fa``, ``latin``), a one-line explanation (``gloss_fa``)
    and where it comes from: ``table`` (his table of 2 December), ``corpus``
    (its counts), ``dehkhoda`` (whether the dictionary has the spelling),
    ``also`` (other spellings of the same word, counted) and
    ``count_note_fa`` (what the count also covers). ``fits`` is false where
    the sentence does not fit the word, which is said rather than hidden.

    **Never an invented word presented as existing**: an example is in his
    table or the corpus attests it, or it is refused.
    """
    if items is None:
        return []
    if not isinstance(items, list):
        raise MeaningRefusedError(f"the examples for {what} are not a list")
    if len(items) > MAX_EXAMPLES:
        raise MeaningRefusedError(
            f"{what} has {len(items)} examples; at most {MAX_EXAMPLES}"
        )
    found: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for at, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise MeaningRefusedError(f"example {at} of {what} is not a mapping")
        name = f"example {at} of {what}"
        one: dict[str, Any] = {
            "fa": _said(item.get("fa"), f"the word of {name}"),
            "latin": _said(item.get("latin"), f"the Latin of {name}"),
            "gloss_fa": _said(item.get("gloss_fa"), f"the explanation of {name}"),
            "table": bool(item.get("table", False)),
            "corpus": _counts(item.get("corpus"), f"the corpus counts of {name}"),
            "dehkhoda": item.get("dehkhoda"),
            "fits": bool(item.get("fits", True)),
        }
        if one["dehkhoda"] is not None:
            one["dehkhoda"] = bool(one["dehkhoda"])
        also = []
        for other in item.get("also") or []:
            if not isinstance(other, dict):
                raise MeaningRefusedError(
                    f"another spelling of {name} is not a mapping"
                )
            spelled = _said(other.get("fa"), f"another spelling of {name}")
            also.append(
                {
                    "fa": spelled,
                    "corpus": _counts(other.get("corpus"), f"the counts of {spelled}"),
                }
            )
        if also:
            one["also"] = also
        if item.get("count_note_fa"):
            one["count_note_fa"] = _said(
                item["count_note_fa"], f"the count note of {name}"
            )
        if not one["table"] and one["corpus"] is None:
            raise MeaningRefusedError(
                f"{name}, {one['fa']}, is neither in his table nor seen in the "
                "corpus; an invented word is never shown as one that exists"
            )
        key = (one["fa"], one["latin"])
        if key in seen:
            raise MeaningRefusedError(f"{what} lists {one['fa']} twice")
        seen.add(key)
        found.append(one)
    return found


def _his_examples(
    ours: list[dict[str, Any]], given: object, what: str
) -> list[dict[str, Any]]:
    """His correction of our examples: our words, his explanations, fewer if he drops.

    He may reword an explanation or drop an example; he cannot add a word,
    since a word needs its source and counts, nor change one. Everything but
    the explanation is copied from ours.
    """
    if not isinstance(given, list):
        raise MeaningRefusedError(f"the examples of {what} are not a list")
    by_word = {(one["fa"], one["latin"]): one for one in ours}
    kept: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for item in given:
        if not isinstance(item, dict):
            raise MeaningRefusedError(f"an example of {what} is not a mapping")
        key = (str(item.get("fa") or ""), str(item.get("latin") or ""))
        if key not in by_word:
            raise MeaningRefusedError(
                f"{key[0] or 'an empty word'} is not one of the examples of {what}; "
                "an example can be reworded or dropped, not added"
            )
        if key in seen:
            raise MeaningRefusedError(f"{key[0]} is given twice")
        seen.add(key)
        kept.append(
            {
                **by_word[key],
                "gloss_fa": _said(item.get("gloss_fa"), f"the explanation of {key[0]}"),
            }
        )
    return kept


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


def base_kinds(value: object, what: str) -> list[str] | None:
    """The kinds of base a sentence is for, as a list; None for every kind."""
    if value is None or value == []:
        return None
    if not isinstance(value, list) or not all(
        isinstance(one, str) and one.strip() for one in value
    ):
        raise MeaningRefusedError(f"{what}: base_kinds must be a list of word classes")
    kinds = [one.strip() for one in value]
    if len(set(kinds)) != len(kinds):
        raise MeaningRefusedError(f"{what}: base_kinds names a kind twice")
    return kinds


def add(
    session: Session,
    *,
    rule_id: str,
    sense: str,
    draft_fa: str,
    note_en: str | None = None,
    position: int = 0,
    examples: list[dict[str, Any]] | None = None,
    examples_note_fa: str | None = None,
    kinds: list[str] | None = None,
) -> MeaningSentence:
    """A new draft, waiting for him, with its examples and the bases it is for."""
    what = f"{rule_id} {sense}"
    row = MeaningSentence(
        rule_id=rule_id,
        sense=sense,
        position=position,
        draft_fa=_checked(draft_fa, f"the draft for {what}"),
        note_en=note_en,
        state="draft",
        examples=checked_examples(examples, what),
        examples_note_fa=" ".join((examples_note_fa or "").split()) or None,
        base_kinds=base_kinds(kinds, what),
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
    examples: list[dict[str, Any]] | None = None,
    examples_note_fa: str | None = None,
    kinds: list[str] | None = None,
) -> bool:
    """Put a new draft and examples in place of undecided ones; True if any changed.

    **A decided sentence is left alone**: he accepted, corrected or set aside
    that wording and those examples, and changing them under him would change
    what he decided on. A withdrawn draft that is in the file again comes back
    as a draft.
    """
    what = f"{row.rule_id} {row.sense}"
    if row.state in ("accepted", "rejected"):
        raise MeaningRefusedError(
            f"{what} is {row.state}; a decided sentence is not reworded"
        )
    draft = _checked(draft_fa, f"the draft for {what}")
    listed = checked_examples(examples, what)
    note = " ".join((examples_note_fa or "").split()) or None
    for_kinds = base_kinds(kinds, what)
    before = (row.draft_fa, row.examples or [], row.examples_note_fa, row.base_kinds)
    changed = (
        row.draft_fa,
        row.note_en,
        row.position,
        row.state,
        row.examples or [],
        row.examples_note_fa,
        row.base_kinds,
    ) != (draft, note_en, position, "draft", listed, note, for_kinds)
    if not changed:
        return False
    if before != (draft, listed, note, for_kinds):
        context = dict(row.context or {})
        context["reworded"] = [
            *context.get("reworded", []),
            {
                "draft_fa": row.draft_fa,
                "examples": row.examples or [],
                "examples_note_fa": row.examples_note_fa,
                "base_kinds": row.base_kinds,
                "until": datetime.now(UTC).isoformat(),
            },
        ]
        row.context = context
    row.draft_fa, row.note_en = draft, note_en
    row.position, row.state = position, "draft"
    row.examples, row.examples_note_fa = listed, note
    row.base_kinds = for_kinds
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
    seen_examples: list[dict[str, Any]] | None = None,
    seen_examples_note_fa: str | None = None,
    examples: list[dict[str, Any]] | None = None,
    seen_base_kinds: list[str] | None = None,
) -> MeaningSentenceDecision:
    """Record his decision and set what a reader sees.

    ``accept`` shows the draft and its examples as they stand; ``correct``
    shows his wording and his examples (ours, reworded or fewer; *examples*
    None keeps ours); ``reject`` shows nothing. A later decision replaces an
    earlier one — he can change his mind — and the earlier one stays on
    record, with the draft and the examples it was made on.

    *seen_draft_fa* is the draft as the screen showed it, and *seen_examples*
    and *seen_examples_note_fa* its examples; if either is not what stands
    now, :class:`DraftChangedError`, because he would be deciding on a
    wording or on examples he never read. A screen that names the draft but
    not the examples is refused the same way when there are examples.
    *seen_base_kinds* are the bases the screen said the sentence is for, and
    are held to the same rule: accepting kam- «for a noun» must not accept
    it for a present stem (the review of 2026-12-05).
    """
    if action not in ACTIONS:
        raise MeaningRefusedError(f"action must be one of {', '.join(ACTIONS)}")
    if sentence.state == "withdrawn":
        raise MeaningRefusedError("this draft was taken back; nothing to decide")
    if seen_draft_fa is not None and seen_draft_fa != sentence.draft_fa:
        raise DraftChangedError(
            "the draft was reworded after it was shown; read it again first"
        )
    ours = list(sentence.examples or [])
    if seen_draft_fa is not None and ours and seen_examples is None:
        raise DraftChangedError(
            "this sentence has examples the screen did not show; read it again first"
        )
    if seen_examples is not None and (
        list(seen_examples) != ours
        or (seen_examples_note_fa or None) != sentence.examples_note_fa
    ):
        raise DraftChangedError(
            "the examples changed after they were shown; read them again first"
        )
    kinds = list(sentence.base_kinds or [])
    if seen_draft_fa is not None and kinds and seen_base_kinds is None:
        raise DraftChangedError(
            "this sentence names the bases it is for and the screen did not show "
            "them; read it again first"
        )
    if seen_base_kinds is not None and list(seen_base_kinds) != kinds:
        raise DraftChangedError(
            "the bases this sentence is for changed after they were shown; "
            "read it again first"
        )
    corrected = None
    his: list[dict[str, Any]] | None = None
    if action == "correct":
        corrected = _checked(text_fa or "", "the correction")
        if examples is not None:
            his = _his_examples(ours, examples, f"{sentence.rule_id} {sentence.sense}")
    note = " ".join((note_fa or "").split()) or None
    made = MeaningSentenceDecision(
        sentence_id=sentence.id,
        author_id=author.id,
        action=action,
        text_fa=corrected,
        note_fa=note,
        draft_fa=sentence.draft_fa,
        draft_examples=ours,
        examples=his,
    )
    session.add(made)
    if action == "reject":
        sentence.state, sentence.text_fa = "rejected", None
        sentence.accepted_examples = None
    else:
        sentence.state = "accepted"
        sentence.text_fa = corrected or sentence.draft_fa
        sentence.accepted_examples = his if his is not None else ours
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


def accepted_by_rule(session: Session) -> dict[str, tuple[Accepted, ...]]:
    """What a reader may see: each rule's accepted sentences, in order.

    Each comes with the kinds of base it is for (S62), empty for every kind.
    """
    found: dict[str, list[Accepted]] = {}
    for row in sentences(session, state="accepted"):
        if row.text_fa:
            found.setdefault(row.rule_id, []).append(
                Accepted(row.text_fa, tuple(row.base_kinds or ()))
            )
    return {rule: tuple(said) for rule, said in found.items()}


def load_accepted() -> dict[str, tuple[Accepted, ...]]:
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
