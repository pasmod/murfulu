"""A new version of the rules document, compared with the one before by rule number.

Since 2026-12-03 a rule's number is fixed: never reused, never renumbered, a
new rule takes the next free number and a dropped one stays on record. The
comparison (``murfulu.rules.document``) rests on that, and these tests hold it
to it on small hand-made versions. The import is tested in
``test_rule_document_import.py``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from murfulu.rules.document.diff import compare
from murfulu.rules.document.merge import ImportRefusedError, merge
from murfulu.rules.document.persian import LRI, Version, markdown_fa, write_docx_fa
from murfulu.rules.document.read import read_document, rules_of, transcribe
from murfulu.rules.document.report_de import summary_de
from murfulu.rules.document.report_fa import lines_fa

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"

#: (table, number, affix, attaches to, produces, examples)
Row = tuple[str, str | None, str, str, str, str]

BASE: list[Row] = [
    ("prefixes", "1", "bā- (Dāštan)", "Nām", "Barnām", "bāhonar, bāhuš"),
    ("prefixes", "2", "bar-", "Nām", "Barnām", "barkenār"),
    ("suffixes", "3", "-āgin", "Nām", "Barnām", "zahrāgin, xašmāgin"),
    ("suffixes", "4", "-ande (Kārandegi)", "Konunkārbon", "Kārandekārbahr", "ravande"),
    ("no_affix", "5", "‒", "Pišinkārbon", "Kārnām", "Darxāst"),
]


def _dump(rows: list[Row], name: str = "rules.docx") -> dict[str, Any]:
    tables: dict[str, list[dict[str, Any]]] = {
        "prefixes": [],
        "suffixes": [],
        "no_affix": [],
    }
    for table, number, affix, attaches_to, produces, examples in rows:
        tables[table].append(
            {
                "examples": examples,
                "produces": produces,
                "attaches_to": attaches_to,
                "affix": affix,
                "row": number,
                "docx_row_position": len(tables[table]) + 1,
                "blank": False,
            }
        )
    return {
        "source_document": name,
        "source_sha256": name * 4,
        "received": "2026-11-19",
        "tables": tables,
    }


def _diff(old: list[Row], new: list[Row], **kwargs: Any) -> Any:
    return compare(rules_of(_dump(old)), rules_of(_dump(new)), **kwargs)


def _kinds(diff: Any) -> dict[str, list[str | None]]:
    kinds: dict[str, list[str | None]] = {}
    for change in diff.changes:
        rule = change.new or change.old
        kinds.setdefault(change.kind, []).append(rule.key)
    return kinds


def _version_4() -> tuple[list[Row], list[Row]]:
    new = [r for r in BASE if r[1] != "2"]  # 2 dropped
    new[1] = ("suffixes", "3", "-āgin", "Nām", "Barnām", "zahrāgin")  # 3 changed
    new.append(("suffixes", "6", "-ak", "Nām", "Nām", "sangak"))  # 6 added
    return BASE, new


# -- the four kinds the agreement is about ------------------------------------


def test_an_added_rule_is_new():
    new = [*BASE, ("suffixes", "6", "-ak", "Nām", "Nām", "sangak")]
    diff = _diff(BASE, new)
    assert _kinds(diff) == {"unchanged": ["1", "2", "3", "4", "5"], "new": ["6"]}
    assert not diff.blocking


def test_a_changed_rule_keeps_its_number_and_says_what_changed():
    new = list(BASE)
    new[2] = ("suffixes", "3", "-āgin, -agan", "Nām", "Barnām", "zahrāgin")
    diff = _diff(BASE, new)
    [change] = diff.of("changed")
    assert change.old.key == change.new.key == "3"
    assert change.changed_fields == ("affix", "examples")
    assert not change.cosmetic
    assert not diff.blocking


def test_a_dropped_rule_is_dropped():
    diff = _diff(BASE, [r for r in BASE if r[1] != "2"])
    assert _kinds(diff)["dropped"] == ["2"]
    assert not diff.blocking


def test_a_renumbered_rule_is_flagged_and_never_accepted_silently():
    """Rule 2 written as 7, word for word: the same rule under another number."""
    new = [r for r in BASE if r[1] != "2"] + [("prefixes", "7", *BASE[1][2:])]
    diff = _diff(BASE, new)
    [change] = diff.of("renumbered")
    assert (change.old.key, change.new.key) == ("2", "7")
    assert diff.blocking == [change]
    assert not diff.of("new") and not diff.of("dropped")
    with pytest.raises(ImportRefusedError, match="renumbers"):
        merge(_dump(BASE), _dump(new), diff, version=4, received="2026-12-02")


# -- what the agreement forbids, and how it shows -----------------------------


def test_inserting_a_rule_and_shifting_the_rest_reuses_numbers():
    """A rule put in at 2 pushes old 2 to 3 and old 3 to 4: renumbered, reused."""
    new: list[Row] = [
        BASE[0],
        ("prefixes", "2", "be- (Dāštan)", "Nām", "Barnām", "bexrad"),
        ("prefixes", "3", *BASE[1][2:]),
        ("suffixes", "4", *BASE[2][2:]),
        ("suffixes", "5", *BASE[3][2:]),
        ("no_affix", "6", *BASE[4][2:]),
    ]
    diff = _diff(BASE, new)
    renumbered = {(c.old.key, c.new.key) for c in diff.of("renumbered")}
    assert renumbered == {("2", "3"), ("3", "4"), ("4", "5"), ("5", "6")}
    assert [c.new.key for c in diff.of("reused")] == ["2"]
    assert not diff.of("changed")


def test_a_number_dropped_earlier_is_never_given_out_again():
    new = [*BASE, ("suffixes", "9", "-ak", "Nām", "Nām", "sangak")]
    diff = _diff(BASE, new, retired_numbers={"9"})
    assert [c.new.key for c in diff.of("reused")] == ["9"]


def test_a_new_rule_without_a_number_is_flagged():
    new = [*BASE, ("suffixes", None, "-ak", "Nām", "Nām", "sangak")]
    diff = _diff(BASE, new)
    [change] = diff.of("unnumbered")
    assert change.new.affix == "-ak"
    assert diff.blocking == [change]


def test_a_number_written_twice_and_a_row_said_twice_are_reported():
    new = [*BASE, ("suffixes", "3", "-ak", "Nām", "Nām", "sangak")]
    new.append(("suffixes", "8", *BASE[3][2:]))
    diff = _diff(BASE, new)
    assert diff.duplicates == ["3"]
    assert ("4", "8") in diff.repeats


# -- what does not count as a change ------------------------------------------


def test_spacing_alone_is_no_change():
    new = list(BASE)
    new[0] = ("prefixes", "1", "bā-  (Dāštan)", "Nām", "Barnām", "bāhonar,\nbāhuš")
    assert not _diff(BASE, new).of("changed")


def test_punctuation_or_case_alone_is_a_cosmetic_change():
    new = list(BASE)
    new[3] = ("suffixes", "4", "-ande (Kārandegi)", "konunkārbon,", *BASE[3][4:])
    [change] = _diff(BASE, new).of("changed")
    assert change.cosmetic


# -- a version with no numbers at all (the draft of 2026-11-18) ---------------


def test_without_numbers_rules_are_matched_by_what_they_say():
    unnumbered = [(t, None, a, b, p, e) for t, _, a, b, p, e in BASE]
    new = list(BASE)
    new[2] = ("suffixes", "3", "-āgin (Mānand)", "Nām", "Barnām", "zahrāgin, xašmāgin")
    new.append(("suffixes", "6", "-ak", "Nām", "Nām", "sangak"))
    diff = _diff(unnumbered, new)
    assert not diff.by_number
    assert _kinds(diff) == {
        "unchanged": ["1", "2", "4", "5"],
        "changed": ["3"],
        "new": ["6"],
    }
    with pytest.raises(ImportRefusedError, match="no rule numbers"):
        merge(_dump(unnumbered), _dump(new), diff, version=3, received="2026-11-19")


# -- reading a .docx ----------------------------------------------------------


def _write_docx(path: Path, tables: list[list[list[str]]]) -> None:
    import docx

    document = docx.Document()
    for rows in tables:
        table = document.add_table(rows=len(rows), cols=len(rows[0]))
        for i, values in enumerate(rows):
            for j, value in enumerate(values):
                table.cell(i, j).text = value
    document.save(str(path))


HEADERS = {
    "prefixes": ["Nemune", "Barsāxte", "Afzudan be", "Pišvand", ""],
    "suffixes": ["Nemune", "Barsāxte", "Afzudan be", "Pasvand", ""],
    "no_affix": ["Nemune", "Barsāxte", "Afzudan be", "", ""],
}


def test_a_docx_is_read_cell_for_cell(tmp_path: Path):
    path = tmp_path / "v4.docx"
    _write_docx(
        path,
        [
            [HEADERS["suffixes"], ["sangak", "Nām", "Nām", "-ak", "6"]],
            [HEADERS["prefixes"], ["bāhonar", "Barnām", "Nām", "bā-", ""]],
            [HEADERS["no_affix"], ["", "", "", "", ""]],
        ],
    )
    dump = read_document(path)
    assert dump["source_document"] == "v4.docx"
    assert len(dump["source_sha256"]) == 64
    assert list(dump["tables"]) == ["prefixes", "suffixes", "no_affix"]
    [prefix] = dump["tables"]["prefixes"]
    assert prefix["row"] is None and prefix["affix"] == "bā-"
    assert dump["tables"]["suffixes"][0]["row"] == "6"
    assert dump["tables"]["no_affix"][0]["blank"]


def test_a_table_of_unknown_shape_is_an_error_not_a_skip():
    with pytest.raises(ValueError, match="does not know"):
        transcribe([[["Nemune", "Barsāxte", "Afzudan be", "Miyānvand", ""]]])
    with pytest.raises(ValueError, match="not found"):
        transcribe([[HEADERS["prefixes"]]])


def test_the_stored_transcription_compares_as_unchanged_with_itself():
    dump = json.loads((RULES / "affix_source_rows.json").read_text(encoding="utf-8"))
    diff = compare(rules_of(dump), rules_of(dump))
    # Version 4's 224 rules: 229 fixed rows less the six it dropped, plus 230.
    assert diff.counts() == {"unchanged": 224}
    assert diff.duplicates == ["46"]
    assert ("120", "132") in diff.repeats


# -- the reports --------------------------------------------------------------


def test_the_persian_list_has_one_line_per_changed_rule(tmp_path: Path):
    old_rows, new_rows = _version_4()
    diff = _diff(old_rows, new_rows)
    lines = lines_fa(diff, Version(3, "2026-11-19"), Version(4, "2026-12-02"))
    items = [text for kind, text in lines if kind == "li"]
    assert len(items) == 3  # 3 changed, 6 new, 2 dropped
    assert items[0].startswith("دستور ۳ (")
    assert f"برداشته شد {LRI}«xašmāgin»" in items[0]
    text = markdown_fa(lines)
    assert "۲ دسامبر ۲۰۲۶" in text
    write_docx_fa(lines, tmp_path / "list.docx")
    assert (tmp_path / "list.docx").stat().st_size > 0


def test_the_german_summary_counts_and_names_what_to_decide():
    new = [r for r in BASE if r[1] != "2"] + [("prefixes", "7", *BASE[1][2:])]
    summary = summary_de(
        _diff(BASE, new),
        Version(3, "2026-11-19"),
        Version(4, "2026-12-02"),
        report_name="x.docx",
    )
    assert "Version 4 (2.12.2026) hat 5 Regeln" in summary
    assert "Regel 2 steht jetzt unter Nummer 7" in summary


def test_the_book_passes_over_the_grammar_tables_but_not_a_broken_rule_table():
    """Since «نسخه ۲» the rule tables are chapter 4 of the Behnevis book."""
    from murfulu.rules.document.read import is_book, transcribe

    header = ["Nemune", "Barsāxte", "Afzudan be"]
    rule_tables = [
        [[*header, name, ""], ["x", "Nām", "Nām", "a-", "1"]]
        for name in ("Pišvand", "Pasvand", "")
    ]
    grammar = [["گردانش", "دستور سنتی", "نمونه"], ["a", "b", "c"]]
    assert is_book(["متن", "۴-دستورهای واژه‌سازی", "Vāžesāzi bā Pišvand"])
    assert not is_book(["Vāžesāzi bā Pišvand"])
    tables = transcribe([grammar, *rule_tables], book=True)
    assert [len(rows) for rows in tables.values()] == [1, 1, 1]
    with pytest.raises(ValueError, match="does not know"):
        transcribe([grammar, *rule_tables])
    broken = [["Nemune", "Barsāxte", "x", "y", ""], ["x", "Nām", "Nām", "a-", "1"]]
    with pytest.raises(ValueError, match="does not know"):
        transcribe([broken, *rule_tables], book=True)
