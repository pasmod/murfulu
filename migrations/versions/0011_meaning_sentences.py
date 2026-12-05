"""Meaning sentences per rule, and the linguist's decisions on them.

His answers of 2026-12-05 to L10 and L10b: a meaning sentence belongs to the
rule (several where the rule has several meanings), we draft them, he accepts,
corrects or sets each aside, and only accepted sentences reach a reader. See
:mod:`murfulu.db.models.meanings`.

Revision: 0011
Revises: 0010
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_STATES = "state IN ('accepted', 'draft', 'rejected', 'withdrawn')"
_ACTIONS = "action IN ('accept', 'correct', 'reject')"


def _id() -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(
        "id",
        sa.BigInteger().with_variant(sa.Integer, "sqlite"),
        autoincrement=True,
        nullable=False,
    )


def _created_at() -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    """Add the sentences and the decisions."""
    json = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")
    op.create_table(
        "meaning_sentences",
        _id(),
        sa.Column("rule_id", sa.String(length=16), nullable=False),
        sa.Column("sense", sa.String(length=32), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("draft_fa", sa.Text(), nullable=False),
        sa.Column("note_en", sa.Text(), nullable=True),
        sa.Column("state", sa.String(length=16), nullable=False),
        sa.Column("text_fa", sa.Text(), nullable=True),
        sa.Column("context", json, nullable=True),
        _created_at(),
        sa.CheckConstraint(_STATES, name=op.f("ck_meaning_sentences_state")),
        sa.CheckConstraint(
            "length(trim(draft_fa)) > 0",
            name=op.f("ck_meaning_sentences_a_draft_says_something"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_meaning_sentences")),
        sa.UniqueConstraint(
            "rule_id", "sense", name=op.f("uq_meaning_sentences_rule_id_sense")
        ),
    )
    op.create_index(
        op.f("ix_meaning_sentences_rule_id"), "meaning_sentences", ["rule_id"]
    )
    op.create_table(
        "meaning_sentence_decisions",
        _id(),
        sa.Column(
            "sentence_id",
            sa.BigInteger().with_variant(sa.Integer, "sqlite"),
            nullable=False,
        ),
        sa.Column("author_id", sa.Integer(), nullable=False),
        sa.Column("action", sa.String(length=16), nullable=False),
        sa.Column("text_fa", sa.Text(), nullable=True),
        sa.Column("note_fa", sa.Text(), nullable=True),
        sa.Column("draft_fa", sa.Text(), nullable=False),
        _created_at(),
        sa.CheckConstraint(_ACTIONS, name=op.f("ck_meaning_sentence_decisions_action")),
        sa.CheckConstraint(
            "action <> 'correct' OR length(trim(coalesce(text_fa, ''))) > 0",
            name=op.f("ck_meaning_sentence_decisions_a_correction_says_something"),
        ),
        sa.ForeignKeyConstraint(
            ["sentence_id"],
            ["meaning_sentences.id"],
            name=op.f("fk_meaning_sentence_decisions_sentence_id_meaning_sentences"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["author_id"],
            ["users.id"],
            name=op.f("fk_meaning_sentence_decisions_author_id_users"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_meaning_sentence_decisions")),
    )
    op.create_index(
        op.f("ix_meaning_sentence_decisions_sentence_id"),
        "meaning_sentence_decisions",
        ["sentence_id"],
    )


def downgrade() -> None:
    """Drop both. Refused while he has decided on any sentence."""
    op.execute(
        "DO $$ BEGIN IF EXISTS (SELECT 1 FROM meaning_sentence_decisions) THEN "
        "RAISE EXCEPTION 'the linguist has decided on meaning sentences; keep "
        "them'; END IF; END $$"
    )
    op.drop_index(
        op.f("ix_meaning_sentence_decisions_sentence_id"),
        table_name="meaning_sentence_decisions",
    )
    op.drop_table("meaning_sentence_decisions")
    op.drop_index(op.f("ix_meaning_sentences_rule_id"), table_name="meaning_sentences")
    op.drop_table("meaning_sentences")
