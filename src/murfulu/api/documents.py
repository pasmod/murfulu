"""The documents the linguist writes in: reading one, saving it, its versions.

Thin, like every route: what a document may hold is
:mod:`murfulu.documents.schema`, and what a save does — above all when two
windows are open — is :mod:`murfulu.db.documents`.

**Everything here is behind the site's password**, like the rest of the API:
a document's address can be shared, and it opens nothing without the password.

**A save is answered only after it is committed.** The screen writes «ذخیره
شد» on the strength of this answer and then lets go of its own copy.
"""

from __future__ import annotations

import base64
import binascii
import zlib
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from murfulu.api.auth import Caller, Expert, Store
from murfulu.db import documents as store
from murfulu.db.models import Document, DocumentRevision
from murfulu.documents.schema import MAX_BYTES, DocumentRefusedError, clean, read

router = APIRouter(tags=["documents"])


class SaveIn(BaseModel):
    """One save: the whole text, and what it was written on.

    The text is packed — gzip, then base64 — because it is sent every few
    seconds, and because a browser that is closing a page sends at most 64 KB.
    """

    base: int = Field(description="the version this was written on", ge=1)
    window: str = Field(
        description="the window's own random name",
        pattern=r"^[A-Za-z0-9-]{8,64}$",
    )
    step: int = Field(
        description="the window's count of its own versions, rising", ge=1, lt=2**53
    )
    packed: str = Field(
        description="the document as JSON, gzipped, in base64",
        max_length=MAX_BYTES,
    )


class RestoreIn(BaseModel):
    """Which version to make the newest again."""

    revision: int = Field(ge=1)


def _document(session: Any, slug: str) -> Document:
    try:
        return store.by_slug(session, slug)
    except store.UnknownDocumentError:
        raise HTTPException(404, f"no document {slug!r}") from None


def _when(row: DocumentRevision) -> str:
    return row.created_at.isoformat()


def _summary(row: Document, now: DocumentRevision) -> dict[str, Any]:
    return {
        "slug": row.slug,
        "title_fa": row.title_fa,
        "line_fa": row.line_fa,
        "revision": now.id,
        "saved_at": _when(now),
        # False until somebody has written in it: then `saved_at` is only when
        # the file was loaded, and the screen says so.
        "written_in": now.kind != "import",
    }


def _unpacked(packed: str) -> bytes:
    """The JSON inside, never more of it than a document may have."""
    try:
        opener = zlib.decompressobj(wbits=zlib.MAX_WBITS | 16)
        raw = opener.decompress(base64.b64decode(packed, validate=True), MAX_BYTES + 1)
    except (binascii.Error, ValueError, zlib.error):
        raise DocumentRefusedError("not gzip in base64") from None
    if len(raw) <= MAX_BYTES and not opener.eof:
        raise DocumentRefusedError("the text arrived cut short")
    return raw


@router.get("/documents")
def documents(session: Store, who: Caller) -> dict[str, Any]:
    """Every document, newest first, without its text."""
    found = store.documents(session)
    return {
        "count": len(found),
        "documents": [_summary(one, store.head(session, one)) for one in found],
    }


@router.get("/documents/{slug}")
def document(slug: str, session: Store, who: Caller) -> dict[str, Any]:
    """One document as it stands, with its text."""
    row = _document(session, slug)
    # Asked once: a save may come in between two questions, and the text must be
    # the text of the version it is given out as.
    now = store.head(session, row)
    return _summary(row, now) | {"document": now.content}


@router.get("/documents/{slug}/head")
def head(slug: str, session: Store, who: Caller) -> dict[str, Any]:
    """Which version is the newest: what an open window asks now and then."""
    now = store.head(session, _document(session, slug))
    return {"revision": now.id, "saved_at": _when(now)}


@router.post("/documents/{slug}/revisions", status_code=201)
def save(slug: str, given: SaveIn, session: Store, who: Expert) -> dict[str, Any]:
    """Save what a window wrote; merge it when another window saved before it.

    ``document`` is the text as it now stands when that is not what was sent.
    """
    row = _document(session, slug)
    try:
        content = clean(read(_unpacked(given.packed)))
        made = store.save(
            session,
            row,
            author=who,
            content=content,
            base_id=given.base,
            window=given.window,
            step=given.step,
        )
    except DocumentRefusedError as refused:
        raise HTTPException(422, str(refused)) from None

    session.commit()
    now = made.head
    return {
        "outcome": made.outcome,
        "revision": now.id,
        "saved_at": _when(now),
        "kept_twice": made.kept_twice,
        "document": None if now.content == content else now.content,
    }


@router.get("/documents/{slug}/revisions")
def versions(slug: str, session: Store, who: Caller) -> dict[str, Any]:
    """Every version worth going back to, newest first, without the text."""
    row = _document(session, slug)
    now = store.head(session, row)
    return {
        "revision": now.id,
        "versions": [
            {
                "revision": one.id,
                "kind": one.kind,
                "saved_at": _when(one),
                "kept_twice": one.kept_twice,
            }
            for one in store.versions(session, row)
        ],
    }


@router.get("/documents/{slug}/revisions/{number}")
def version(slug: str, number: int, session: Store, who: Caller) -> dict[str, Any]:
    """One version, with its text."""
    row = _document(session, slug)
    try:
        found = store.revision(session, row, number)
    except store.UnknownDocumentError as absent:
        raise HTTPException(404, str(absent)) from None
    return {
        "revision": found.id,
        "kind": found.kind,
        "saved_at": _when(found),
        "document": found.content,
    }


@router.post("/documents/{slug}/restore", status_code=201)
def restore(slug: str, given: RestoreIn, session: Store, who: Expert) -> dict[str, Any]:
    """Make an earlier version the newest again. Nothing is taken away."""
    row = _document(session, slug)
    try:
        now = store.restore(session, row, author=who, number=given.revision)
    except store.UnknownDocumentError as absent:
        raise HTTPException(404, str(absent)) from None
    session.commit()
    return {"revision": now.id, "saved_at": _when(now), "document": now.content}
