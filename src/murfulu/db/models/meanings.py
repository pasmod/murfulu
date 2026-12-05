"""Meaning sentences: one per meaning of a rule, drafted by us, decided by him.

**His answers of 2026-12-05.** L10: every rule has its own template sentence,
and a rule with several meanings may have more than one — not one sentence per
shared semantic tag, which gave a salt cellar, a rose garden, a tavern and a
university the same «جایی که …». L10b: we write a draft for each rule, he
accepts it, corrects it or sets it aside, and **only the sentences he has
accepted are shown to a reader**.

Two tables, the same split as questions and rulings. A **sentence** is ours
until he decides: its draft is written in ``rules/meaning_sentences_fa.yaml``,
proofread in git, and loaded by ``tools/load_meaning_sentences.py``, which may
reword it only while nobody has decided on it. A **decision** is his, and is
work no job can recreate, so decisions are only ever added: a later decision
replaces an earlier one by standing after it, and the earlier one stays.

A sentence names its base with the placeholder ``{پایه}`` — the base word in
Persian, as he reads it — and may use ``{معنای پایه}``, the opening of the
base's definition in Dehkhoda (his answer to L10c), ``{کارواژه}``, the verb
the rule's stem belongs to (گفتن for گو), and ``{می‌کند}``, that verb in the
present (می‌گوید). Persian placeholders, because he is the one who corrects
the sentences.

**Each sentence carries its examples** (the project lead, 2026-12-05, after
eight samples: «آره، همه را»): three to five words the rule builds, each with
a one-line explanation and where it comes from — his table of 2 December, or
the corpus with its counts. He decides on the sentence and its examples
together: accepting accepts both, correcting may reword the sentence and each
explanation or drop an example, and a decision on examples that changed after
he read them is refused, as one on a reworded draft is.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from murfulu.db.base import Base, Json, created_at_column, one_of

#: Where a sentence stands. ``draft`` waits for him; ``accepted`` is shown to
#: readers (as drafted or as he corrected it); ``rejected`` is set aside by
#: him; ``withdrawn`` is a draft we took back before he decided on it — kept,
#: like a withdrawn question, never deleted.
SENTENCE_STATES = ("draft", "accepted", "rejected", "withdrawn")

#: What he can do with a sentence (L10b's three verbs). ``correct`` carries
#: his own wording and accepts it.
ACTIONS = ("accept", "correct", "reject")

#: The base word, and the opening of its Dehkhoda definition (L10c).
BASE = "{پایه}"
BASE_MEANING = "{معنای پایه}"
#: The verb the rule's stem belongs to, as an infinitive (گفتن for the stem
#: گو), and that verb in the present, third person (می‌گوید). With these a
#: sentence on a stem says what a dictionary says — «کسی که می‌رود» — rather
#: than quoting the bare stem («کار «رو» را انجام می‌دهد»).
VERB = "{کارواژه}"
DOES = "{می‌کند}"


class MeaningSentence(Base):
    """One sentence for one meaning of one rule."""

    __tablename__ = "meaning_sentences"
    __table_args__ = (
        CheckConstraint(one_of("state", SENTENCE_STATES), name="state"),
        CheckConstraint("length(trim(draft_fa)) > 0", name="a_draft_says_something"),
        # One sentence per meaning of a rule.
        UniqueConstraint("rule_id", "sense"),
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    #: The rule's permanent id (V-0xx, N-0xx). The screen shows his number for
    #: it, which can change between his versions; the id does not.
    rule_id: Mapped[str] = mapped_column(String(16), nullable=False, index=True)
    #: Which meaning of the rule, a short ASCII key stable across rewordings —
    #: ``place``, ``vessel``. Most rules have one, named ``main``.
    sense: Mapped[str] = mapped_column(String(32), nullable=False)
    #: Order among the rule's sentences, as the file lists them.
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    #: **Our draft**, in Persian, with ``{پایه}`` for the base word.
    draft_fa: Mapped[str] = mapped_column(Text, nullable=False)
    #: What meaning the draft is for, in English, for the repository.
    note_en: Mapped[str | None] = mapped_column(Text)
    state: Mapped[str] = mapped_column(String(16), nullable=False, default="draft")
    #: **The sentence a reader sees**, once accepted: the draft as he accepted
    #: it, or his correction. Null until then, so nothing unaccepted can be
    #: shown by mistake.
    text_fa: Mapped[str | None] = mapped_column(Text)
    #: Earlier drafts (``reworded``), kept so a decision can be read against
    #: the wording it was made on.
    context: Mapped[Any] = mapped_column(Json, nullable=True)
    #: **Our examples** for the draft, as a list: each a word (``fa``,
    #: ``latin``), a one-line explanation (``gloss_fa``), and where it comes
    #: from — ``table`` (his table of 2 December) and ``corpus`` (counts, or
    #: null where the corpus does not have the spelling) — with ``dehkhoda``
    #: and ``fits`` (false where the sentence does not fit the word). Written
    #: in the file and loaded with the draft; never an invented word.
    examples: Mapped[Any] = mapped_column(Json, nullable=True)
    #: What we say about the examples as a whole, above all why there are
    #: fewer than three the corpus attests.
    examples_note_fa: Mapped[str | None] = mapped_column(Text)
    #: **The examples a reader may be shown**, once accepted: ours as he
    #: accepted them, or his correction of them. Null until then.
    accepted_examples: Mapped[Any] = mapped_column(Json, nullable=True)
    #: **Which bases the sentence speaks of**, as word-class names (``nam``,
    #: ``karbon_do``), where a rule's senses differ by the base: kam- of a
    #: noun and kam- of a present stem (OPEN_QUESTIONS S62, the project lead,
    #: 2026-12-05). Null for every base the rule takes. Ours, written in the
    #: file and shown on «معناها» beside the draft, so he decides on it with
    #: the sentence; left alone once he has.
    base_kinds: Mapped[Any] = mapped_column(Json, nullable=True)
    created_at: Mapped[datetime] = created_at_column()


class MeaningSentenceDecision(Base):
    """One decision of his on one sentence. Only ever added."""

    __tablename__ = "meaning_sentence_decisions"
    __table_args__ = (
        CheckConstraint(one_of("action", ACTIONS), name="action"),
        CheckConstraint(
            "action <> 'correct' OR length(trim(coalesce(text_fa, ''))) > 0",
            name="a_correction_says_something",
        ),
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    sentence_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        ForeignKey("meaning_sentences.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )
    #: The account that decided. RESTRICT: an account is disabled, never
    #: deleted, so a decision keeps its author.
    author_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    action: Mapped[str] = mapped_column(String(16), nullable=False)
    #: His wording, for ``correct``; null otherwise.
    text_fa: Mapped[str | None] = mapped_column(Text)
    #: Why, if he says — above all when he sets a draft aside.
    note_fa: Mapped[str | None] = mapped_column(Text)
    #: The draft exactly as it stood when he decided, since a draft can be
    #: reworded afterwards only by a new draft he decides on again.
    draft_fa: Mapped[str] = mapped_column(Text, nullable=False)
    #: The examples exactly as they stood when he decided. Null on a decision
    #: made before sentences carried examples.
    draft_examples: Mapped[Any] = mapped_column(Json, nullable=True)
    #: His examples, for ``correct``: ours with his explanations, less any he
    #: dropped. Null otherwise.
    examples: Mapped[Any] = mapped_column(Json, nullable=True)
    created_at: Mapped[datetime] = created_at_column()
