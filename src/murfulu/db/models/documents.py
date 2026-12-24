"""Documents the linguist writes in, and every version of them.

**A document is its revisions.** Nothing is edited in place: each save adds a
row, and the newest row that is not set aside is the document as it stands.
That is the same rule as rulings follow, for the same reason — what he writes
exists nowhere else — and it is what makes a version list, a restore and a
merge of two windows possible at all.

What sets it apart from the other authored tables: **autosaves are thinned**
(:func:`murfulu.db.documents.thin`). A row every few seconds of typing is not
a history anybody can read, so the ones in between go after a while. What was
loaded or restored, and every place where two people wrote at once, is never
among them.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from murfulu.db.base import Base, Json, created_at_column, one_of

#: How a revision came to be. ``import``: loaded from a file; ``save``: written
#: in the editor; ``merge``: two windows brought together; ``aside``: what one
#: window sent when that happened, kept whole and never the document itself;
#: ``restore``: an earlier revision made the newest again.
KINDS = ("import", "save", "merge", "aside", "restore")


class Document(Base):
    """One document: where it is found, and what it is called."""

    __tablename__ = "documents"
    __table_args__ = (
        CheckConstraint("length(trim(slug)) > 0", name="a_document_has_an_address"),
        CheckConstraint("length(trim(title_fa)) > 0", name="a_document_is_named"),
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    #: The last part of its address, ``/questions/document/<slug>``. Latin, so
    #: a copied link stays readable; it never changes once it has been shared.
    slug: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    title_fa: Mapped[str] = mapped_column(Text, nullable=False)
    #: One line under the title on the questions screen: what is asked of him.
    line_fa: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()


class DocumentRevision(Base):
    """One version of a document, whole."""

    __tablename__ = "document_revisions"
    __table_args__ = (
        CheckConstraint(one_of("kind", KINDS), name="kind"),
        Index("ix_document_revisions_document_id_id", "document_id", "id"),
    )

    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        primary_key=True,
        autoincrement=True,
    )
    document_id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"),
        ForeignKey("documents.id", ondelete="RESTRICT"),
        nullable=False,
    )
    kind: Mapped[str] = mapped_column(String(16), nullable=False)
    #: The document, as :func:`murfulu.documents.schema.clean` left it.
    content: Mapped[Any] = mapped_column(Json, nullable=False)
    #: The revision this one was written on. A number and not a foreign key,
    #: because that revision may be thinned out long after this one stands.
    base_id: Mapped[int | None] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite")
    )
    #: Which window wrote it — a random name the browser makes up — and that
    #: window's own count of its versions. Together they tell a save sent
    #: twice, or late, from a new one.
    window: Mapped[str | None] = mapped_column(String(64))
    window_step: Mapped[int | None] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite")
    )
    #: In how many places a merge had to keep both versions. Set on the
    #: ``merge`` and on its ``aside``; above zero, neither is ever thinned out.
    kept_twice: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    #: The account, like every authored record. RESTRICT: accounts are disabled,
    #: never deleted.
    author_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    #: Where an ``import`` came from (the file's checksum), or which revision a
    #: ``restore`` brought back.
    note: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = created_at_column()
