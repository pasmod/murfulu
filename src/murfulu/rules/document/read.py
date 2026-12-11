"""Reading one version of the rules document, and its rows as rules.

:func:`read_document` copies the three tables cell for cell, the way
``tools/extract_affix_tables.py`` did for 2026-11-19, but takes any version:
the row count may change and a row may carry no number. :func:`rules_of` turns
the rows of a transcription, read or stored, into :class:`Rule`, keyed by the
linguist's number.
"""

from __future__ import annotations

import difflib
import hashlib
import re
import unicodedata
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

#: Left to right, as python-docx returns the cells of a rule table.
COLUMNS = ("examples", "produces", "attaches_to", "affix", "row")

#: What a rule says, in the order a report names its parts.
CONTENT = ("affix", "attaches_to", "produces", "examples")

#: The three header cells every rule table starts with. The fourth names the
#: table, the fifth (the number column) is blank.
HEADER = ("Nemune", "Barsāxte", "Afzudan be")

#: The fourth header cell → the table's name in ``affix_source_rows.json``.
TABLE_BY_HEADER = {"Pišvand": "prefixes", "Pasvand": "suffixes", "": "no_affix"}

#: Document order of the three tables.
TABLES = ("prefixes", "suffixes", "no_affix")

# -- reading a version --------------------------------------------------------


def _record(position: int, values: Sequence[str]) -> dict[str, Any]:
    if len(values) != len(COLUMNS):
        raise ValueError(
            f"row {position} has {len(values)} cells, expected {len(COLUMNS)}"
        )
    record: dict[str, Any] = dict(zip(COLUMNS, values, strict=True))
    record["row"] = record["row"] or None
    record["docx_row_position"] = position
    record["blank"] = not any(record[column] for column in COLUMNS if column != "row")
    return record


def transcribe(
    tables: Iterable[Sequence[Sequence[str]]], *, book: bool = False
) -> dict[str, list[Any]]:
    """Copy rule tables verbatim, given as rows of cell texts, header first.

    Each table is named by its header, never by its place in the document, so
    a re-saved or re-ordered document cannot shift the transcription. A table
    with any other header is an error: a changed structure has to be looked at,
    not skipped. In the Behnevis ``book`` (:func:`is_book`), a table with no
    header cell of a rule table is the grammar's and is passed over.
    """
    found: dict[str, list[Any]] = {}
    for rows in tables:
        header = tuple(rows[0]) if rows else ()
        if book and not set(header) & set(HEADER):
            # The Behnevis book (since «نسخه ۲») holds the grammar's tables
            # too; a table that shares no header cell with a rule table is
            # one of those. A table that shares some is still an error.
            continue
        name = (
            TABLE_BY_HEADER.get(header[3])
            if len(header) == len(COLUMNS) and header[:3] == HEADER and not header[4]
            else None
        )
        if name is None:
            raise ValueError(f"a table this reader does not know: header {header}")
        if name in found:
            raise ValueError(f"two tables with the header of {name}")
        found[name] = [
            _record(position, values)
            for position, values in enumerate(rows)
            if position > 0
        ]
    missing = [name for name in TABLES if name not in found]
    if missing:
        raise ValueError(f"tables not found: {missing}")
    return {name: found[name] for name in TABLES}


#: The heading of the word-formation chapter of the Behnevis book
#: («۴-دستورهای واژه‌سازی», since «نسخه ۲» of 2026-12-10).
_BOOK_CHAPTER = re.compile(r"^\s*[0-9۰-۹]+\s*-\s*دستورها[یﻱ]?ِ?\s*واژه")


def is_book(paragraphs: Iterable[str]) -> bool:
    """Whether a document is the Behnevis book with the rule tables inside.

    Since «نسخه ۲» the word-formation rules are the book's chapter 4 and come
    in no document of their own; the chapter's heading tells the book apart
    from the separate rules document of version 4 and before.
    """
    return any(_BOOK_CHAPTER.match(text) for text in paragraphs)


def read_document(path: Path) -> dict[str, Any]:
    """Transcribe one version of the rules document, cell for cell.

    Returns the shape of ``rules/affix_source_rows.json``: the document's name
    and sha256 and its three tables, the linguist's number kept as written
    (``None`` where he wrote none) and blank rows kept as blank. Reads the
    separate rules document and the Behnevis book alike (:func:`is_book`).
    """
    import docx  # only needed when a .docx is read

    document = docx.Document(str(path))
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    tables = transcribe(
        (
            [[cell.text.strip() for cell in row.cells] for row in table.rows]
            for table in document.tables
        ),
        book=is_book(paragraphs),
    )
    return {
        "source_document": path.name,
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "paragraphs": paragraphs,
        "tables": tables,
    }


def norm(text: str) -> str:
    """The cell as written, with Unicode and runs of white space made uniform."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def skeleton(text: str) -> str:
    """The cell with spacing, punctuation and letter case taken out.

    Two cells with the same skeleton differ only in how they are written, not
    in what they say: "Nābesudkārvāže," and "nābesudkārvāže".
    """
    return re.sub(r"[\s,;.،؛]+", "", unicodedata.normalize("NFC", text)).casefold()


def unstressed(text: str) -> str:
    """The text without the acute accent: *-í* → *-i*, *Soxané* → *Soxane*.

    Behnevis marks stress and the ezafe with an acute (é, í), and the version
    of 2026-12-02 added it to rules that kept their content. Only
    :func:`similarity` folds it; a changed accent is still a change.
    """
    decomposed = unicodedata.normalize("NFD", text).replace("\u0301", "")
    return unicodedata.normalize("NFC", decomposed)


def _bare(text: str) -> str:
    return skeleton(unstressed(text))


def _affix_core(affix: str) -> str:
    """The affix without its tag and hyphens: "-āne (Vābast)" → "āne"."""
    return _bare(re.sub(r"\([^)]*\)", "", affix).replace("-", "").replace("‒", ""))


def _example_words(examples: str) -> set[str]:
    return {
        _bare(word)
        for word in re.split(r"[\n,/،]+", unicodedata.normalize("NFC", examples))
        if _bare(word)
    }


@dataclass(frozen=True)
class Rule:
    """One row of one version: its number, its table, and what it says."""

    #: The fixed number; ``"46/2"`` for the second row a version numbers 46;
    #: ``None`` for a row with no number.
    key: str | None
    table: str
    #: The row's place in its table (header not counted).
    position: int
    affix: str
    attaches_to: str
    produces: str
    examples: str
    #: The number as the document writes it, where that differs from ``key``.
    written: str | None = None

    @property
    def number(self) -> str | None:
        """The number without the occurrence suffix."""
        return self.key.split("/")[0] if self.key else None

    def content(self) -> tuple[str, ...]:
        """What the rule says, spacing made uniform. Equal content = same rule."""
        return (self.table, *(norm(getattr(self, name)) for name in CONTENT))

    def fields(self) -> dict[str, str]:
        """The rule's table and cells by name."""
        return {"table": self.table, **{name: getattr(self, name) for name in CONTENT}}


def rules_of(dump: Mapping[str, Any], *, current: bool = True) -> list[Rule]:
    """Every content row of a transcription as a :class:`Rule`, in document order.

    ``current`` leaves out rows a later version dropped. A number written twice
    in one version keys its second row ``"<n>/2"``, its third ``"<n>/3"``.
    """
    seen: dict[str, int] = defaultdict(int)
    rules: list[Rule] = []
    for table in TABLES:
        for record in dump["tables"].get(table, []):
            if record["blank"] or (current and record.get("dropped_in")):
                continue
            number = record["row"]
            key: str | None = None
            if number:
                seen[number] += 1
                key = number if seen[number] == 1 else f"{number}/{seen[number]}"
            rules.append(
                Rule(
                    key=key,
                    table=table,
                    position=record["docx_row_position"],
                    affix=record["affix"],
                    attaches_to=record["attaches_to"],
                    produces=record["produces"],
                    examples=record["examples"],
                    written=record.get("written_as"),
                )
            )
    return rules


def similarity(a: Rule, b: Rule) -> float:
    """How alike two rules are, from 0 to 1, for pairing when numbers cannot.

    The affix weighs most (half when it is written the same, a little less
    when only its tag differs), then the examples the two share, then the
    wording of base and result. The stress accent is not counted
    (:func:`unstressed`).
    """
    score = 0.0
    if _bare(a.affix) and _bare(a.affix) == _bare(b.affix):
        score += 0.5
    elif _affix_core(a.affix) and _affix_core(a.affix) == _affix_core(b.affix):
        score += 0.35
    words_a, words_b = _example_words(a.examples), _example_words(b.examples)
    if words_a | words_b:
        score += 0.35 * len(words_a & words_b) / len(words_a | words_b)
    rest_a = unstressed(f"{norm(a.attaches_to)} | {norm(a.produces)}")
    rest_b = unstressed(f"{norm(b.attaches_to)} | {norm(b.produces)}")
    score += 0.15 * difflib.SequenceMatcher(None, rest_a, rest_b).ratio()
    return score


def _tags(affix: str) -> set[str]:
    inside = " ".join(re.findall(r"\(([^)]*)\)", affix))
    return {_bare(word) for word in re.split(r"[\s,،]+", inside) if _bare(word)}


def shared_tags(a: Rule, b: Rule) -> float:
    """How many of the fewer tags the other affix names too, from 0 to 1.

    "-i (Ārezuyi)" and "-í (Pišingozarāni, Ārezuyi, Agari, …)" share theirs:
    the sign a rule was folded into another. A word inside another counts
    (*Gozarāni* in *Pišingozarāni*).
    """
    tags_a, tags_b = _tags(a.affix), _tags(b.affix)
    if not tags_a or not tags_b:
        return 0.0
    fewer, more = sorted((tags_a, tags_b), key=len)
    return sum(any(t in m for m in more) for t in fewer) / len(fewer)
