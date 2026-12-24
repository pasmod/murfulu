"""Put a Word file into the store as a document to write in.

    python tools/load_document.py FILE --slug NAME --title "…"     # dry run
    python tools/load_document.py FILE --slug NAME --title "…" --apply
    python tools/load_document.py - --slug NAME --apply < FILE     # from a pipe
    python tools/load_document.py FILE --check                     # no store needed

The document then stands at ``/questions/document/NAME``.

**Nothing is loaded that did not arrive whole.** The file is read twice, by
two ways that share no code, and every paragraph, table cell and answer box
must be in the document, in order and letter for letter
(:mod:`murfulu.documents.fidelity`). A picture, a footnote, a header with text
in it or anything else a document of ours has no place for stops the load too,
unless ``--without`` says that it may be left out.

**A document somebody has written in is not replaced** unless
``--replace-edited`` says so. Either way nothing is lost: what stood there
stays as a version, and an open window's next save is merged into the new text.

**Dry run by default**, because the database it is pointed at may be
production.
"""

from __future__ import annotations

import argparse
import io
import sys
import zipfile
from pathlib import Path

from sqlalchemy.orm import Session

from murfulu.db import documents as store
from murfulu.db.session import session_scope
from murfulu.db.site import account
from murfulu.documents import changes, fidelity, from_docx
from murfulu.documents.schema import MAX_BYTES, Node, size

#: A Word file larger than this when unpacked is not one of ours.
MAX_UNPACKED = 100_000_000


class LoadError(ValueError):
    """The file, or what was asked, does not allow a load."""


def convert(raw: bytes, *, without: bool = False) -> tuple[from_docx.Read, list[str]]:
    """Read the file and prove that it arrived whole. Returns the proof."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as parts:
            if sum(one.file_size for one in parts.infolist()) > MAX_UNPACKED:
                raise LoadError("the file is far too large when unpacked")
        made = from_docx.read(raw)
    except LoadError:
        raise
    except (zipfile.BadZipFile, KeyError, ValueError) as unreadable:
        raise LoadError(f"not a Word file (.docx): {unreadable}") from None
    held = fidelity.compare(raw, made.document, without=without)
    lines = [
        "  ".join(f"{name}: {count}" for name, count in held.counts.items()),
        f"invisible direction marks left out: {held.controls}",
    ]
    if not held.whole:
        raise LoadError("\n".join(["the document is not the file:", *held.differences]))
    lines.append("every paragraph, cell and answer box is there, in order")
    if size(made.document) > MAX_BYTES:
        # Loaded, it could be read and never saved.
        raise LoadError("the text is larger than a document may be")
    left = [f"{made.lost.count(one)} × {one}" for one in sorted(set(made.lost))]
    left += [f"text beside the body, in {one}" for one in held.beside]
    if left:
        lost = "; ".join(left)
        if not without:
            raise LoadError(
                f"the file holds what a document cannot: {lost}\n"
                "--without loads it and leaves that out"
            )
        lines.append(f"left out as asked: {lost}")
    return made, lines


def load(
    session: Session,
    *,
    slug: str,
    content: Node,
    title: str,
    line: str | None,
    note: str | None = None,
    replace_edited: bool = False,
) -> list[str]:
    """Apply one file to the store in this session. The caller commits or not."""
    author = account(session)
    try:
        there = store.by_slug(session, slug)
    except store.UnknownDocumentError:
        if not title:
            raise LoadError("a new document needs --title") from None
        store.create(
            session,
            author=author,
            slug=slug,
            title_fa=title,
            line_fa=line,
            content=content,
            note=note,
        )
        return [f"new       /questions/document/{slug}  «{title}»"]

    said: list[str] = []
    if title and title != there.title_fa:
        said.append(f"title     «{there.title_fa}» becomes «{title}»")
        there.title_fa = title
    if line is not None and line != (there.line_fa or ""):
        said.append(f"line      «{there.line_fa or ''}» becomes «{line}»")
        there.line_fa = line or None
    if store.head(session, there).content == content:
        return [*said, f"same      /questions/document/{slug}  says this already"]
    written = changes.changes(
        store.original(session, there).content, store.head(session, there).content
    )
    if store.is_edited(session, there):
        said.append(f"edited    {len(written)} places written in since it was loaded")
    new = store.replace(
        session,
        there,
        author=author,
        content=content,
        note=note,
        even_if_edited=replace_edited,
    )
    said.append(
        f"replace   /questions/document/{slug}  version {new.id}; "
        f"version {new.base_id} stays in the list of versions"
    )
    return said


def _arguments() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("file", help="the .docx file, or - for standard input")
    parser.add_argument("--slug", help="the last part of its address, in Latin")
    parser.add_argument("--title", default="", help="its title; the file's if left out")
    parser.add_argument("--line", help="one Persian line under the title")
    parser.add_argument("--apply", action="store_true", help="write it")
    parser.add_argument(
        "--replace-edited",
        action="store_true",
        help="replace it although somebody has written in it",
    )
    parser.add_argument(
        "--without",
        action="store_true",
        help="load it although pictures, footnotes, headers and the like stay out",
    )
    parser.add_argument(
        "--check", action="store_true", help="only read and prove; no store needed"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Report what would change; write it only with ``--apply``."""
    given = _arguments().parse_args(argv)
    if not given.check and not given.slug:
        print("--slug is missing", file=sys.stderr)
        return 2
    from_pipe = given.file == "-"
    raw = sys.stdin.buffer.read() if from_pipe else Path(given.file).read_bytes()
    try:
        made, proof = convert(raw, without=given.without)
        print("\n".join(proof))
        if given.check:
            return 0
        with session_scope() as session:
            print(
                "\n".join(
                    load(
                        session,
                        slug=given.slug,
                        content=made.document,
                        title=given.title.strip() or made.title,
                        line=given.line,
                        note=None if from_pipe else Path(given.file).name,
                        replace_edited=given.replace_edited,
                    )
                )
            )
            if not given.apply:
                session.rollback()
    except (LoadError, store.DocumentLoadError) as refused:
        print(f"not loaded: {refused}", file=sys.stderr)
        if isinstance(refused, store.DocumentLoadError) and not given.replace_edited:
            print("--replace-edited replaces it all the same", file=sys.stderr)
        return 1
    print("written" if given.apply else "dry run: nothing written (--apply writes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
