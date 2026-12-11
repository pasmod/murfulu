"""The committed transcription of the linguist's corrected rules.

First transcribed from his document of 2026-11-19 (rows 1–229), then brought
up to his version 4 of 2026-12-02 by ``tools/diff_rule_document.py --import``:
changed rows carry the new text and the number he writes now (``written_as``),
dropped rows are kept and marked ``dropped_in``, and his one new row is
appended as fixed row 230. Version 5 (2026-12-10) is the word-formation
chapter of the Behnevis book «نسخه ۲»: its row 68 (fixed 231) holds noun +
noun where -vār (fixed 208) was, which is kept and marked dropped. These tests
run against
``rules/affix_source_rows.json``, never against the .docx, which is not in the
repository.
"""

import json
from pathlib import Path

import pytest

DUMP = json.loads(
    (
        Path(__file__).resolve().parents[1] / "rules" / "affix_source_rows.json"
    ).read_text(encoding="utf-8")
)

#: The three tables and the fixed numbers of the 2026-11-19 rows in each.
EXPECTED = {"prefixes": (1, 64), "suffixes": (65, 211), "no_affix": (212, 229)}

#: Rows a later version added, by fixed number: the table and the document.
ADDED = {"230": ("suffixes", "2026-12-02"), "231": ("suffixes", "2026-12-10")}


def _first(table: str) -> list[dict]:
    """The table's rows as the 2026-11-19 document had them, blanks left out."""
    return [
        r for r in DUMP["tables"][table] if not r["blank"] and r["row"] not in ADDED
    ]


@pytest.mark.parametrize(("table", "span"), EXPECTED.items())
def test_content_row_counts(table: str, span: tuple[int, int]):
    assert len(_first(table)) == span[1] - span[0] + 1


def test_the_source_document_is_identified():
    assert DUMP["source_document"] == "Behnevisié Fārsi-2. 10.12.2026.docx"
    assert len(DUMP["source_sha256"]) == 64
    assert DUMP["received"] == "2026-12-10"
    assert DUMP["version"] == 5
    assert [v["received"] for v in DUMP["versions"]] == [
        "2026-11-19",
        "2026-12-02",
        "2026-12-10",
    ]


@pytest.mark.parametrize("table", EXPECTED)
def test_document_row_positions_are_complete_and_ordered(table: str):
    """The 2026-11-19 rows keep the slot they had in that document."""
    positions = [
        r["docx_row_position"] for r in DUMP["tables"][table] if r["row"] not in ADDED
    ]
    assert positions == list(range(1, len(positions) + 1))


def test_an_added_row_is_marked_with_the_version_that_brought_it():
    """Row 230 is his row 151 of 2026-12-02, row 231 his row 68 of 2026-12-10."""
    written = {"230": "151", "231": "68"}
    for number, (table, document) in ADDED.items():
        record = next(r for r in DUMP["tables"][table] if r["row"] == number)
        assert record["document"] == document
        assert record["written_as"] == written[number]


def test_version_5_drops_vaar_and_keeps_it_marked():
    [vaar] = [
        r
        for records in DUMP["tables"].values()
        for r in records
        if r.get("dropped_in") == "2026-12-10"
    ]
    assert (vaar["row"], vaar["written_as"]) == ("208", "68")
    assert vaar["affix"].startswith("-vār")


def test_version_4_drops_six_rows_and_keeps_them_marked():
    dropped = sorted(
        int(r["row"])
        for records in DUMP["tables"].values()
        for r in records
        if r.get("dropped_in") == "2026-12-02"
    )
    assert dropped == [115, 148, 149, 150, 151, 152]


def test_the_running_number_is_kept_as_written():
    """1–229 across the three tables, with the one slip left in place.

    The prefix table's 48th row is numbered 46 a second time. The dump keeps
    the linguist's number; the row map tells the two 46s apart by position.
    """
    numbers = [r["row"] for table in EXPECTED for r in _first(table)]
    assert numbers.count("46") == 2
    assert "48" not in numbers
    expected = [str(n) for n in range(1, 230)]
    expected[47] = "46"
    assert numbers == expected


@pytest.mark.parametrize(("table", "span"), EXPECTED.items())
def test_each_table_holds_its_own_number_range(table: str, span: tuple[int, int]):
    numbers = [int(r["row"]) for r in _first(table)]
    assert min(numbers) == span[0]
    assert max(numbers) == span[1]


def test_no_cell_was_interpreted():
    """The dump is a transcription: no rule ids, no parsed fields.

    An import of a later version (``tools/diff_rule_document.py``) may add the
    version a row was taken from and what happened to its number, nothing else.
    """
    columns = {"examples", "produces", "attaches_to", "affix", "row"}
    required = columns | {"docx_row_position", "blank"}
    imported = {"document", "dropped_in", "written_as", "renumbered_from"}
    for records in DUMP["tables"].values():
        for record in records:
            assert required <= set(record) <= required | imported


def test_an_empty_cell_stays_empty():
    """Row 99 («-van (Mānandi)») names no base. Recorded as found."""
    row = next(r for r in DUMP["tables"]["suffixes"] if r["row"] == "99")
    assert row["attaches_to"] == ""
