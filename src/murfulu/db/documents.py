"""Documents: loading one, saving it while two people write, and its versions.

The rules of saving live here and nowhere else; the route and the tools are
thin. Three things they rest on:

**Every save says what it was written on.** If that is still the newest
version, the save becomes the newest. If not, somebody else saved in between:
the two are merged (:mod:`murfulu.documents.merge`), and what the window sent
is kept whole beside the result, as an ``aside``. Nothing is overwritten.

**A window's own saves are its own history.** A window that lost the answer to
a save sends the next one on an outdated base, and merging it against itself
would double the writer's sentences. So a save is measured against the last
thing *the same window* sent, if that is newer than the base it names; and a
save that arrives twice, or after a later one, changes nothing.

**A base that is gone is not guessed.** Old autosaves are thinned out, and a
window may come back after days with a text written on one of them. Measured
against a neighbouring version, a sentence somebody had put back would look
like one the writer had deleted. So such a save is merged on what the two texts
have in common, and all that either of them says stays.

**One save at a time.** The document's row is locked for the length of the
transaction, so two saves cannot both find themselves to be the newest.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, defer

from murfulu.db.models import Document, DocumentRevision, User
from murfulu.documents.merge import merge, shared
from murfulu.documents.schema import MAX_BYTES, DocumentRefusedError, size

_SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")

#: How long every autosave is kept, how long one in ten minutes is, and after
#: that one in an hour, for good. All of them for a long weekend: a laptop shut
#: on Friday with something unsaved finds on Monday the very version it was
#: written on.
ALL_FOR = timedelta(days=3)
FINE_FOR = timedelta(days=7)


class UnknownDocumentError(LookupError):
    """No document at that address, or no such version of it."""


class DocumentLoadError(ValueError):
    """A document cannot be loaded as asked. The message says why."""


@dataclass(frozen=True)
class Saved:
    """What a save came to."""

    #: ``saved``, ``unchanged`` (it says what is stored already) or ``merged``.
    outcome: str
    #: The document as it stands now — not always what was sent.
    head: DocumentRevision
    #: In how many places both versions had to be kept.
    kept_twice: int = 0


def documents(session: Session) -> list[Document]:
    """Every document, the newest first."""
    return list(session.scalars(select(Document).order_by(Document.id.desc())))


def by_slug(session: Session, slug: str) -> Document:
    """The document at one address."""
    found = session.scalars(select(Document).where(Document.slug == slug)).first()
    if found is None:
        raise UnknownDocumentError(slug)
    return found


def _standing(document: Document) -> Any:
    return select(DocumentRevision).where(
        DocumentRevision.document_id == document.id, DocumentRevision.kind != "aside"
    )


def _first(session: Session, query: Any) -> DocumentRevision:
    found: DocumentRevision | None = session.scalars(
        query.order_by(DocumentRevision.id.desc()).limit(1)
    ).first()
    if found is None:
        raise UnknownDocumentError("the document has no such version")
    return found


def head(session: Session, document: Document) -> DocumentRevision:
    """The document as it stands."""
    return _first(session, _standing(document))


def original(session: Session, document: Document) -> DocumentRevision:
    """The document as it was last loaded from a file."""
    return _first(session, _standing(document).where(DocumentRevision.kind == "import"))


def revision(session: Session, document: Document, number: int) -> DocumentRevision:
    """One version of this document, and of no other."""
    found = session.get(DocumentRevision, number)
    if found is None or found.document_id != document.id:
        raise UnknownDocumentError(f"no version {number}")
    return found


def versions(session: Session, document: Document) -> list[DocumentRevision]:
    """Every version worth showing, newest first, without its text.

    What a window sent is shown only where the merge had to keep both: there
    it is the one record of the text exactly as that person wrote it. Of
    autosaves that follow each other within a minute only the last is shown,
    and beyond the last hour within ten minutes. One that a restored or a
    loaded version took the place of is always shown.
    """
    query = (
        select(DocumentRevision)
        .where(
            DocumentRevision.document_id == document.id,
            (DocumentRevision.kind != "aside") | (DocumentRevision.kept_twice > 0),
        )
        .order_by(DocumentRevision.id.desc())
        .options(defer(DocumentRevision.content))
    )
    moment = datetime.now(UTC)
    shown: list[DocumentRevision] = []
    #: The span the next newer version stands for, if that is an autosave too.
    after: tuple[int, int] | None = None
    for one in session.scalars(query):
        made = _aware(one.created_at)
        wide = 60 if moment - made < timedelta(hours=1) else 600
        plain = one.kind in ("save", "merge") and not one.kept_twice
        span = (wide, int(made.timestamp()) // wide) if plain else None
        if span is None or span != after:
            shown.append(one)
        after = span
    return shown


def _aware(moment: datetime) -> datetime:
    """SQLite gives times back without their zone; they are all UTC."""
    return moment if moment.tzinfo else moment.replace(tzinfo=UTC)


def is_edited(session: Session, document: Document) -> bool:
    """Whether the document says anything else than the file it came from."""
    return bool(head(session, document).content != original(session, document).content)


def create(
    session: Session,
    *,
    author: User,
    slug: str,
    title_fa: str,
    line_fa: str | None,
    content: dict[str, Any],
    note: str | None = None,
) -> Document:
    """A new document, with the text it was loaded with as its first version."""
    if not _SLUG.fullmatch(slug) or len(slug) > 80:
        raise DocumentLoadError(
            f"{slug!r} cannot be an address: small Latin letters, digits and "
            "hyphens, at most 80"
        )
    if not title_fa.strip():
        raise DocumentLoadError("a document needs a title")
    made = Document(slug=slug, title_fa=title_fa.strip(), line_fa=line_fa)
    session.add(made)
    session.flush()
    _add(session, made, author, "import", content, note=note)
    return made


def replace(
    session: Session,
    document: Document,
    *,
    author: User,
    content: dict[str, Any],
    note: str | None = None,
    even_if_edited: bool = False,
) -> DocumentRevision:
    """Load a new file into a document. What was there stays as a version."""
    _lock(session, document)
    if is_edited(session, document) and not even_if_edited:
        raise DocumentLoadError(
            f"{document.slug} has been written in since it was loaded"
        )
    base = head(session, document).id
    return _add(session, document, author, "import", content, base_id=base, note=note)


def _lock(session: Session, document: Document) -> None:
    session.execute(
        select(Document.id).where(Document.id == document.id).with_for_update()
    )


def _add(
    session: Session,
    document: Document,
    author: User,
    kind: str,
    content: dict[str, Any],
    **more: Any,
) -> DocumentRevision:
    made = DocumentRevision(
        document_id=document.id,
        kind=kind,
        content=content,
        author_id=author.id,
        **more,
    )
    session.add(made)
    session.flush()
    return made


def save(
    session: Session,
    document: Document,
    *,
    author: User,
    content: dict[str, Any],
    base_id: int,
    window: str,
    step: int,
) -> Saved:
    """Store what a window sent. *content* has passed ``schema.clean``."""
    _lock(session, document)
    newest = head(session, document)
    own = session.scalars(
        select(DocumentRevision)
        .where(
            DocumentRevision.document_id == document.id,
            DocumentRevision.window == window,
        )
        .order_by(DocumentRevision.id.desc())
        .limit(1)
    ).first()
    if own is not None and (own.window_step or 0) >= step:
        return Saved("unchanged", newest)

    sent = {"window": window, "window_step": step}
    base = own if own is not None and own.id > base_id else None
    base = base or _written_on(session, document, base_id)
    sent["base_id"] = base.id if base else base_id
    if newest.content == content:
        # Nothing new, but this window has now said it: an earlier save of its
        # own, still on its way, must not come after this one.
        _add(session, document, author, "aside", content, **sent)
        thin(session, document)
        return Saved("unchanged", newest)

    before = base.content if base else shared(content, newest.content)
    if before == newest.content:
        made = _add(session, document, author, "save", content, **sent)
        thin(session, document)
        return Saved("saved", made)

    both = merge(before, content, newest.content)
    if size(both.document) > MAX_BYTES:
        # Stored, it could never be saved again. The window keeps its text.
        raise DocumentRefusedError(
            "too long together with what another window has written"
        )
    twice = {"kept_twice": both.both}
    _add(session, document, author, "aside", content, **sent, **twice)
    if both.document != newest.content:
        newest = _add(
            session,
            document,
            author,
            "merge",
            both.document,
            base_id=newest.id,
            **twice,
        )
    thin(session, document)
    return Saved("merged", newest, both.both)


def _written_on(
    session: Session, document: Document, base_id: int
) -> DocumentRevision | None:
    """The version a save was written on, if it is still there."""
    return session.scalars(
        select(DocumentRevision).where(
            DocumentRevision.document_id == document.id, DocumentRevision.id == base_id
        )
    ).first()


def restore(
    session: Session, document: Document, *, author: User, number: int
) -> DocumentRevision:
    """Make an earlier version the newest again, as a version of its own."""
    _lock(session, document)
    wanted = revision(session, document, number)
    newest = head(session, document)
    if wanted.content == newest.content:
        return newest
    return _add(
        session,
        document,
        author,
        "restore",
        wanted.content,
        base_id=newest.id,
        note=str(wanted.id),
    )


def thin(session: Session, document: Document, *, now: datetime | None = None) -> int:
    """Take out the autosaves between the ones worth going back to.

    Kept whatever their age: what was loaded or restored and what that took
    the place of, the newest, each window's last (a late save is measured
    against it), and every version where two people's sentences were kept side
    by side.
    """
    moment = now or datetime.now(UTC)
    rows = session.execute(
        select(
            DocumentRevision.id,
            DocumentRevision.kind,
            DocumentRevision.window,
            DocumentRevision.kept_twice,
            DocumentRevision.created_at,
        )
        .where(DocumentRevision.document_id == document.id)
        .order_by(DocumentRevision.id.desc())
    ).all()
    gone: list[int] = []
    windows: set[str] = set()
    spans: set[tuple[int, int]] = set()
    newest = next((row.id for row in rows if row.kind != "aside"), None)
    #: The next newer version of the document itself.
    after = ""
    for row in rows:
        last_of_window = row.window is not None and row.window not in windows
        if row.window is not None:
            windows.add(row.window)
        made = _aware(row.created_at)
        age = moment - made
        wide = 600 if age < FINE_FOR else 3600
        span = (wide, int(made.timestamp()) // wide)
        first_of_span = row.kind != "aside" and span not in spans
        displaced = row.kind != "aside" and after in ("import", "restore")
        if row.kind != "aside":
            spans.add(span)
            after = row.kind
        if not (
            row.id == newest
            or row.kind in ("import", "restore")
            or displaced
            or row.kept_twice
            or last_of_window
            or first_of_span
            or age < ALL_FOR
        ):
            gone.append(row.id)
    if gone:
        session.execute(delete(DocumentRevision).where(DocumentRevision.id.in_(gone)))
    return len(gone)


def count_versions(session: Session, document: Document) -> int:
    """How many versions are stored, those set aside included."""
    return int(
        session.scalar(
            select(func.count()).where(DocumentRevision.document_id == document.id)
        )
        or 0
    )
