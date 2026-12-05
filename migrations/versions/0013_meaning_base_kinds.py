"""Which bases a meaning sentence speaks of.

The project lead, 2026-12-05, on how a rule with several meanings shows them
(OPEN_QUESTIONS S62, «هر دو راه با هم»): where the senses differ by the kind
of base — kam- of a noun, کم‌زور, and of a present stem, کم‌خوان — each
sentence names the kinds it is for and only the fitting one is shown; where
the program cannot tell, all are shown as alternatives. See
:mod:`murfulu.db.models.meanings`.

Only adds a nullable column: the code before it never reads it, and a
sentence without it is for every base its rule takes.

Revision: 0013
Revises: 0012
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _json() -> sa.types.TypeEngine:  # type: ignore[type-arg]
    return sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    """Add the kinds of base to the sentences."""
    op.add_column("meaning_sentences", sa.Column("base_kinds", _json(), nullable=True))


def downgrade() -> None:
    """Drop them; a sentence then speaks of every base again."""
    op.drop_column("meaning_sentences", "base_kinds")
