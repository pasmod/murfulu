"""Importing a new version: only its new and changed rules, and their ids.

:func:`merge` takes the new and changed rules of a version into the stored
transcription and leaves every other row as it was; a dropped rule's row stays,
marked with the version that dropped it. :func:`update_row_map` then writes
the consequences into ``rules/affix_rows.yaml``: the next id of its family for
a new rule (:func:`family`), ``dropped`` on a dropped one.
"""

from __future__ import annotations

import copy
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from murfulu.rules.document.diff import DocumentDiff, numeric
from murfulu.rules.document.persian import fa_date, fa_digits
from murfulu.rules.document.read import COLUMNS, TABLES, Rule
from murfulu.rules.source_text import parse_input


class ImportRefusedError(ValueError):
    """The new version cannot be imported until a person decides something."""


def _next_free(dump: Mapping[str, Any], new: Sequence[Rule]) -> int:
    """One above every number ever used, in the stored rows or the new version."""
    used = [
        numeric(record["row"])
        for records in dump["tables"].values()
        for record in records
        if record["row"]
    ]
    used += [numeric(r.number) for r in new if r.number]
    used += [
        numeric(record.get("written_as"))
        for records in dump["tables"].values()
        for record in records
        if record.get("written_as")
    ]
    return max(used, default=0) + 1


def _find(dump: Mapping[str, Any], rule: Rule) -> dict[str, Any]:
    """The stored record a rule of the stored transcription was read from."""
    for record in dump["tables"][rule.table]:
        if (
            not record["blank"]
            and record["docx_row_position"] == rule.position
            and record["row"] == rule.number
        ):
            found: dict[str, Any] = record
            return found
    raise KeyError(f"no stored row {rule.key} in {rule.table}")


@dataclass
class Imported:
    """The merged transcription and what the row map has to learn from it."""

    dump: dict[str, Any]
    #: New rows, by the fixed number they were given: (table, number, position).
    added: list[tuple[str, str, int]] = field(default_factory=list)
    #: Rows the new version drops: (table, number, position).
    dropped: list[tuple[str, str, int]] = field(default_factory=list)
    #: Rows that moved to another table: (old table, new table, number, position).
    moved: list[tuple[str, str, str, int]] = field(default_factory=list)
    #: Renumberings accepted on request: (table, old number, new number, position).
    renumbered: list[tuple[str, str, str, int]] = field(default_factory=list)


def merge(
    dump: Mapping[str, Any],
    new_dump: Mapping[str, Any],
    diff: DocumentDiff,
    *,
    version: int | str,
    received: str,
    keep_numbers: bool = False,
    accept: Mapping[str, str] | None = None,
) -> Imported:
    """Import the new and changed rules of a version into the stored rows.

    A row whose rule did not change is left exactly as it is. A changed rule's
    cells are replaced and the row says which version they come from
    (``document``); its place (``docx_row_position``) stays the slot it was
    first transcribed in, so a row map entry that names it stays valid. A new
    rule is appended to its table. A dropped rule's row stays, marked
    ``dropped_in``.

    Refuses while :attr:`DocumentDiff.blocking` is not empty, unless
    ``keep_numbers`` holds the fixed numbers (a renumbered rule keeps its old
    number and the document's is recorded as ``written_as``; a rule written
    under a reused number, or under none, gets the next free number) or
    ``accept`` names a renumbering, old key → new key, as the same rule now
    under its new number. A diff matched by content (``DocumentDiff.realigned``)
    holds the fixed numbers throughout: the document's number is recorded as
    ``written_as`` wherever it differs, and a new rule takes the next free one.
    """
    accept = dict(accept or {})
    realigned = diff.realigned
    if not diff.old_numbered:
        raise ImportRefusedError(
            "the stored version has no rule numbers; import it whole, not as a diff"
        )
    blocking = [
        c
        for c in diff.blocking
        if not (
            c.kind == "renumbered"
            and c.old is not None
            and c.new is not None
            and accept.get(c.old.key or "") == c.new.key
        )
    ]
    if blocking and not keep_numbers:
        lines = [
            f"  {c.kind}: "
            + (f"{c.old.key} → " if c.old else "")
            + (c.new.key or "(no number)" if c.new else "")
            for c in blocking
        ]
        raise ImportRefusedError(
            "the new version renumbers or reuses rule numbers:\n"
            + "\n".join(lines)
            + "\nhold the fixed numbers (keep_numbers) or accept each "
            "renumbering by name"
        )

    merged: dict[str, Any] = copy.deepcopy(dict(dump))
    result = Imported(merged)
    fresh = _next_free(merged, [c.new for c in diff.changes if c.new])

    def _content(rule: Rule) -> dict[str, Any]:
        return {name: getattr(rule, name) for name in COLUMNS if name != "row"}

    def _append(rule: Rule, number: str, written: str | None) -> None:
        record: dict[str, Any] = {
            **_content(rule),
            "row": number,
            "docx_row_position": rule.position,
            "blank": False,
            "document": received,
        }
        if written is not None and written != number:
            record["written_as"] = written
        merged["tables"][rule.table].append(record)
        result.added.append((rule.table, number, rule.position))

    for change in diff.changes:
        old, new = change.old, change.new
        if realigned and old and new and old.key != new.key:
            _find(merged, old)["written_as"] = new.number
        if change.kind == "unchanged":
            continue
        if change.kind == "changed":
            assert old is not None and new is not None
            record = _find(merged, old)
            record.update(_content(new))
            record["document"] = received
            if new.table != old.table:
                merged["tables"][old.table].remove(record)
                merged["tables"][new.table].append(record)
                result.moved.append(
                    (old.table, new.table, record["row"], record["docx_row_position"])
                )
        elif change.kind == "new" and not realigned:
            assert new is not None and new.number is not None
            _append(new, new.number, None)
        elif change.kind == "dropped":
            assert old is not None
            record = _find(merged, old)
            record["dropped_in"] = received
            result.dropped.append(
                (old.table, record["row"], record["docx_row_position"])
            )
        elif change.kind == "renumbered":
            assert old is not None and new is not None and new.number is not None
            record = _find(merged, old)
            if accept.get(old.key or "") == new.key:
                result.renumbered.append(
                    (old.table, record["row"], new.number, record["docx_row_position"])
                )
                record["row"] = new.number
                record["renumbered_from"] = old.number
                record["document"] = received
            else:
                record["written_as"] = new.number
        else:  # new when realigned, reused, unnumbered: the next free number
            assert new is not None
            _append(new, str(fresh), new.number)
            fresh += 1

    versions = list(merged.get("versions") or [])
    if not versions:
        versions.append(
            {
                "version": merged.get("version"),
                "received": merged.get("received"),
                "source_document": merged.get("source_document"),
                "source_sha256": merged.get("source_sha256"),
            }
        )
    versions.append(
        {
            "version": version,
            "received": received,
            "source_document": new_dump["source_document"],
            "source_sha256": new_dump["source_sha256"],
        }
    )
    merged["versions"] = versions
    merged["version"] = version
    merged["received"] = received
    merged["source_document"] = new_dump["source_document"]
    merged["source_sha256"] = new_dump["source_sha256"]
    return result


# -- which family a new rule's id belongs to ----------------------------------

#: The word classes that make a rule a V rule: a verb stem, an infinitive, a
#: participle, an inflected verb. Every other class is nominal.
VERB_CLASSES = frozenset(
    {
        "karbon_yek",
        "karbon_do",
        "nabesudkarvaze",
        "karandekarbahr",
        "karidekarbahr",
        "jonidekarbahr",
        "ayakarbahr",
        "karvaze",
    }
)


def family(attaches_to: str) -> str | None:
    """``"N"`` or ``"V"`` for a new rule's id, from what it attaches to.

    The rule of 2026-11-19 (RULE_PACK.md): N for a nominal base, V for a verb
    stem, an infinitive, a participle or an inflected verb. Where a rule names
    both, it is N, as rows 8 and 127 of 2026-11-19 were. ``None`` where the
    cell names no class this project knows: a person decides.
    """
    parsed = parse_input(attaches_to)
    classes = set(parsed.types) | {slot.type for slot in parsed.slots}
    if not classes:
        return None
    return "V" if classes <= VERB_CLASSES else "N"


# -- teaching the row map what an import changed ------------------------------

_ENTRY = re.compile(r'^(\s+)- \{row: "([^"]+)"(?:, position: (\d+))?(.*)\}\s*$')
_SECTION = re.compile(r"^  (prefixes|suffixes|no_affix):\s*$")
_ISSUED = re.compile(r"\bid: ([VN])-(\d{3})\b")


def _sections(lines: list[str]) -> dict[str, tuple[int, int]]:
    """Each table's section of ``affix_rows.yaml``: (header line, last entry line)."""
    found: dict[str, tuple[int, int]] = {}
    current: str | None = None
    for index, line in enumerate(lines):
        header = _SECTION.match(line)
        if header:
            current = header.group(1)
            found[current] = (index, index)
        elif current and _ENTRY.match(line):
            found[current] = (found[current][0], index)
        elif line and not line.startswith(" ") and not line.startswith("#"):
            current = None
    missing = [t for t in TABLES if t not in found]
    if missing:
        raise ValueError(f"row map sections not found: {missing}")
    return found


def _entry_line(lines: list[str], table: str, number: str, position: int) -> int:
    start, end = _sections(lines)[table]
    hits = []
    for index in range(start + 1, end + 1):
        entry = _ENTRY.match(lines[index])
        if (
            entry
            and entry.group(2) == number
            and (entry.group(3) is None or int(entry.group(3)) == position)
        ):
            hits.append(index)
    if len(hits) != 1:
        raise ValueError(f"{table} row {number}: {len(hits)} map entries match")
    return hits[0]


def next_ids(row_map_text: str, issued: Iterable[str]) -> dict[str, int]:
    """The next free number in the V and N families.

    ``issued`` is every id the register holds (``rules/rule_ids.json``); the
    map is read too, so an id given out by an import the register has not yet
    caught up with is never given out twice.
    """
    highest = {"V": 0, "N": 0}
    for rule_id in issued:
        match = re.fullmatch(r"([VN])-(\d{3})", rule_id)
        if match:
            highest[match.group(1)] = max(highest[match.group(1)], int(match.group(2)))
    for match in _ISSUED.finditer(row_map_text):
        highest[match.group(1)] = max(highest[match.group(1)], int(match.group(2)))
    return {prefix: number + 1 for prefix, number in highest.items()}


def update_row_map(
    row_map_text: str,
    imported: Imported,
    *,
    received: str,
    issued: Iterable[str],
    families: Mapping[str, str] | None = None,
) -> tuple[str, list[tuple[str, str]]]:
    """Write an import's consequences into ``rules/affix_rows.yaml``, as text.

    A new rule gets the next id of its family (:func:`family`, or ``families``
    by number where that cannot tell), appended to its table's section with the
    version that brought it. A dropped rule's entry keeps its id and says
    ``dropped``. A rule that moved table moves its entry; an accepted
    renumbering rewrites the entry's number. Comments and every other line stay
    as they are. Returns the new text and the ids given out, (number, id).
    """
    families = dict(families or {})
    lines = row_map_text.split("\n")
    given: list[tuple[str, str]] = []
    upcoming = next_ids(row_map_text, issued)

    for table, number, position in imported.dropped:
        index = _entry_line(lines, table, number, position)
        line = lines[index].rstrip()
        lines[index] = f'{line[:-1]}, dropped: "{received}"}}'

    for old_table, new_table, number, position in imported.moved:
        index = _entry_line(lines, old_table, number, position)
        entry = lines.pop(index)
        insert_at = _sections(lines)[new_table][1] + 1
        lines.insert(insert_at, entry)

    for table, old_number, new_number, position in imported.renumbered:
        index = _entry_line(lines, table, old_number, position)
        lines[index] = re.sub(
            r'\{row: "[^"]+"(?:, position: \d+)?',
            f'{{row: "{new_number}"',
            lines[index],
        )

    records = {
        (table, record["row"], record["docx_row_position"]): record
        for table, rows in imported.dump["tables"].items()
        for record in rows
    }
    for table, number, position in sorted(
        imported.added, key=lambda a: (TABLES.index(a[0]), numeric(a[1]))
    ):
        record = records[(table, number, position)]
        prefix = families.get(number) or family(record["attaches_to"])
        if prefix not in ("V", "N"):
            raise ValueError(
                f"row {number} ({record['affix']} on {record['attaches_to']!r}): "
                "its family cannot be told from its base; give it as V or N"
            )
        rule_id = f"{prefix}-{upcoming[prefix]:03d}"
        upcoming[prefix] += 1
        given.append((number, rule_id))
        insert_at = _sections(lines)[table][1] + 1
        lines.insert(
            insert_at,
            f'    - {{row: "{number}", id: {rule_id}, new: true, '
            f'document: "{received}"}}',
        )
    return "\n".join(lines), given


def dropped_reason(row: str, dated: str) -> dict[str, str]:
    """Why a rule is retired when a later version of the document drops it."""
    return {
        "reason": (
            f"Dropped by the linguist: row {row} is not in the rules document "
            f"of {dated}."
        ),
        "reason_fa": (
            f"در نسخهٔ {fa_date(dated)} دستورهای واژه‌سازی کنار رفت؛ "
            f"در نسخهٔ پیش از آن ردیف {fa_digits(row)} بود."
        ),
    }
