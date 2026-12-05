"""Examples beside each meaning sentence, and in each decision on one.

The project lead, 2026-12-05, after eight rewritten samples («آره، همه را»):
every meaning sentence carries three to five examples, each with a one-line
explanation and its source, so the linguist judges a sentence with the words
it describes. He decides on both together, so a decision records the
examples it was made on and, for a correction, his own. See
:mod:`murfulu.db.models.meanings`.

Only adds nullable columns: the code before it never reads them, and a
sentence or decision from before it simply has none.

Revision: 0012
Revises: 0011
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _json() -> sa.types.TypeEngine:  # type: ignore[type-arg]
    return sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    """Add the examples to the sentences and to the decisions."""
    op.add_column("meaning_sentences", sa.Column("examples", _json(), nullable=True))
    op.add_column(
        "meaning_sentences", sa.Column("examples_note_fa", sa.Text(), nullable=True)
    )
    op.add_column(
        "meaning_sentences", sa.Column("accepted_examples", _json(), nullable=True)
    )
    op.add_column(
        "meaning_sentence_decisions",
        sa.Column("draft_examples", _json(), nullable=True),
    )
    op.add_column(
        "meaning_sentence_decisions", sa.Column("examples", _json(), nullable=True)
    )


def downgrade() -> None:
    """Drop them. Refused once a decision has recorded examples."""
    op.execute(
        "DO $$ BEGIN IF EXISTS (SELECT 1 FROM meaning_sentence_decisions "
        "WHERE draft_examples IS NOT NULL) THEN RAISE EXCEPTION 'the linguist "
        "has decided on sentences with examples; keep them'; END IF; END $$"
    )
    op.drop_column("meaning_sentence_decisions", "examples")
    op.drop_column("meaning_sentence_decisions", "draft_examples")
    op.drop_column("meaning_sentences", "accepted_examples")
    op.drop_column("meaning_sentences", "examples_note_fa")
    op.drop_column("meaning_sentences", "examples")
