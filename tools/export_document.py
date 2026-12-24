"""Take a document out of the store: as Word, as Markdown, or what was written.

    python tools/export_document.py                             # which there are
    python tools/export_document.py NAME --as changes           # what was written
    python tools/export_document.py NAME --as docx --out F.docx
    python tools/export_document.py NAME --as md --revision 41

``changes`` is the one to read after the linguist has written: every answer,
table cell and sentence that is not as it was in the file the document came
from, with the heading, row and column it stands in. ``--against N`` compares
with another version instead of the file.

Without ``--out`` it writes to standard output, a Word file included, so that
``deploy/server.sh document-export`` can pipe it. **Reads only.**
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy.orm import Session

from murfulu.db import documents as store
from murfulu.db.session import session_scope
from murfulu.documents import changes, to_docx, to_markdown

FORMS = ("changes", "docx", "md")


def listing(session: Session) -> str:
    """Every document, with its versions."""
    lines = []
    for one in store.documents(session):
        now = store.head(session, one)
        edited = "written in" if store.is_edited(session, one) else "as loaded"
        lines.append(
            f"{one.slug}  «{one.title_fa}»  version {now.id} of "
            f"{now.created_at:%Y-%m-%d %H:%M} UTC, {edited}, "
            f"{store.count_versions(session, one)} versions kept"
        )
    return "\n".join(lines) + "\n" if lines else "no documents\n"


def export(
    session: Session,
    slug: str,
    form: str,
    *,
    number: int | None = None,
    against: int | None = None,
) -> bytes:
    """One document in one form."""
    row = store.by_slug(session, slug)
    wanted = (
        store.revision(session, row, number) if number else store.head(session, row)
    )
    if form == "docx":
        return to_docx.write(wanted.content, row.title_fa)
    if form == "md":
        return to_markdown.write(wanted.content).encode()
    first = (
        store.revision(session, row, against)
        if against
        else store.original(session, row)
    )
    found = changes.changes(first.content, wanted.content)
    said = changes.report(found, row.title_fa)
    stand = (
        f"\nVersion {wanted.id}, saved {wanted.created_at:%Y-%m-%d %H:%M} UTC, "
        f"against version {first.id} of {first.created_at:%Y-%m-%d %H:%M} UTC.\n"
    )
    return (said + stand).encode()


def main(argv: list[str] | None = None) -> int:
    """Write the asked form to a file or to standard output."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("slug", nargs="?", help="the last part of its address")
    parser.add_argument("--as", dest="form", choices=FORMS, default="changes")
    parser.add_argument(
        "--revision", type=int, help="a version; the newest if left out"
    )
    parser.add_argument("--against", type=int, help="compare with this version")
    parser.add_argument("--out", type=Path)
    given = parser.parse_args(argv)
    try:
        with session_scope() as session:
            made = (
                export(
                    session,
                    given.slug,
                    given.form,
                    number=given.revision,
                    against=given.against,
                )
                if given.slug
                else listing(session).encode()
            )
    except store.UnknownDocumentError as unknown:
        print(f"no such document or version: {unknown}", file=sys.stderr)
        return 1
    if given.out:
        given.out.write_bytes(made)
        print(f"{given.out}: {len(made)} bytes", file=sys.stderr)
    else:
        sys.stdout.buffer.write(made)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
