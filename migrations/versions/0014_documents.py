"""Documents the linguist writes in, with every version kept.

The project lead, 2026-12-24: a prepared Word file belongs in the questions
section as itself — opened full screen, written in like Word, saved as it is
typed. Two tables: the document (its address and its name) and its revisions,
of which the newest that is not set aside is the document as it stands. See
:mod:`murfulu.db.models.documents`.

Only adds tables: the code before it never reads them.

Revision: 0014
Revises: 0013
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_KINDS = "kind IN ('aside', 'import', 'merge', 'restore', 'save')"


def _big() -> sa.types.TypeEngine:  # type: ignore[type-arg]
    return sa.BigInteger().with_variant(sa.Integer, "sqlite")


def _created_at() -> sa.Column:  # type: ignore[type-arg]
    return sa.Column(
        "created_at",
        sa.DateTime(timezone=True),
        server_default=sa.text("now()"),
        nullable=False,
    )


def upgrade() -> None:
    """Add the documents and their revisions."""
    json = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")
    op.create_table(
        "documents",
        sa.Column("id", _big(), autoincrement=True, nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("title_fa", sa.Text(), nullable=False),
        sa.Column("line_fa", sa.Text(), nullable=True),
        _created_at(),
        sa.CheckConstraint(
            "length(trim(slug)) > 0",
            name=op.f("ck_documents_a_document_has_an_address"),
        ),
        sa.CheckConstraint(
            "length(trim(title_fa)) > 0",
            name=op.f("ck_documents_a_document_is_named"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_documents")),
        sa.UniqueConstraint("slug", name=op.f("uq_documents_slug")),
    )
    op.create_table(
        "document_revisions",
        sa.Column("id", _big(), autoincrement=True, nullable=False),
        sa.Column("document_id", _big(), nullable=False),
        sa.Column("kind", sa.String(length=16), nullable=False),
        sa.Column("content", json, nullable=False),
        sa.Column("base_id", _big(), nullable=True),
        sa.Column("window", sa.String(length=64), nullable=True),
        sa.Column("window_step", _big(), nullable=True),
        sa.Column("kept_twice", sa.Integer(), nullable=False),
        sa.Column("author_id", sa.Integer(), nullable=False),
        sa.Column("note", sa.Text(), nullable=True),
        _created_at(),
        sa.CheckConstraint(_KINDS, name=op.f("ck_document_revisions_kind")),
        sa.ForeignKeyConstraint(
            ["document_id"],
            ["documents.id"],
            name=op.f("fk_document_revisions_document_id_documents"),
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["author_id"],
            ["users.id"],
            name=op.f("fk_document_revisions_author_id_users"),
            ondelete="RESTRICT",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_document_revisions")),
    )
    op.create_index(
        op.f("ix_document_revisions_document_id_id"),
        "document_revisions",
        ["document_id", "id"],
    )


def downgrade() -> None:
    """Drop both. Refused while anything was written in a document."""
    op.execute(
        "DO $$ BEGIN IF EXISTS (SELECT 1 FROM document_revisions WHERE kind <> "
        "'import') THEN RAISE EXCEPTION 'somebody has written in a document; "
        "export it first'; END IF; END $$"
    )
    op.drop_index(
        op.f("ix_document_revisions_document_id_id"), table_name="document_revisions"
    )
    op.drop_table("document_revisions")
    op.drop_table("documents")
