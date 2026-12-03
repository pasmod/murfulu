"""A version written before the numbers were fixed, matched by what its rules say.

The version of 2026-12-02 put rules in where they belong and moved every
number after them. ``compare(..., by_content=True)`` matches such a version by
content: each rule keeps its fixed number, the document's stands beside it,
and a new rule takes the next free number. Tested on small hand-made versions.
"""

from __future__ import annotations

from murfulu.rules.document import realign
from murfulu.rules.document.diff import DocumentDiff, compare
from murfulu.rules.document.merge import merge
from murfulu.rules.document.persian import Version
from murfulu.rules.document.read import rules_of, shared_tags, similarity
from murfulu.rules.document.report_de import summary_de
from murfulu.rules.document.report_fa import lines_fa

from .test_rule_document import BASE, Row, _dump

V4 = Version(4, "2026-12-02")


def _shifted() -> list[Row]:
    """A rule put in at 2 and every later number one higher; rule 3 edited."""
    return [
        BASE[0],
        ("prefixes", "2", "be- (Dāštan)", "Nām", "Barnām", "bexrad"),
        ("prefixes", "3", *BASE[1][2:]),
        ("suffixes", "4", "-āgin", "Nām", "Barnām", "zahrāgin"),
        ("suffixes", "5", *BASE[3][2:]),
        ("no_affix", "6", *BASE[4][2:]),
    ]


def _diff() -> DocumentDiff:
    return compare(rules_of(_dump(BASE)), rules_of(_dump(_shifted())), by_content=True)


def test_by_number_the_shift_blocks_and_by_content_it_does_not():
    old, new = rules_of(_dump(BASE)), rules_of(_dump(_shifted()))
    assert compare(old, new).blocking
    diff = compare(old, new, by_content=True)
    assert diff.realigned and not diff.blocking
    pairs = {(c.old.key, c.new.key) for c in diff.of("unchanged") if c.old and c.new}
    assert pairs == {("1", "1"), ("2", "3"), ("4", "5"), ("5", "6")}
    [changed] = diff.of("changed")
    assert (changed.old.key, changed.new.key) == ("3", "4")
    assert [c.new.key for c in diff.of("new") if c.new] == ["2"]
    assert realign.shifts(diff) == [(2, 5, 1)]
    assert realign.next_free(diff) == 7
    assert realign.next_free(diff, retired=["9"]) == 10


def test_the_import_holds_the_fixed_numbers_and_records_the_documents():
    old, new = _dump(BASE), _dump(_shifted(), "v4.docx")
    diff = compare(rules_of(old), rules_of(new), by_content=True)
    imported = merge(old, new, diff, version=4, received="2026-12-02")
    rows = {r["row"]: r for t in imported.dump["tables"].values() for r in t}
    assert rows["2"]["affix"] == "bar-" and rows["2"]["written_as"] == "3"
    assert rows["3"]["examples"] == "zahrāgin" and rows["3"]["written_as"] == "4"
    assert "written_as" not in rows["1"]
    added = rows["7"]  # the next free number, not the document's 2
    assert (added["affix"], added["written_as"]) == ("be- (Dāštan)", "2")
    assert imported.added == [("prefixes", "7", 2)]


def test_the_reports_name_the_fixed_number_and_the_documents():
    diff = _diff()
    text = "\n".join(t for _, t in lines_fa(diff, Version(3, "2026-11-19"), V4))
    assert "دستور ۳ (در نسخهٔ ۴: ۴)" in text
    assert "(شمارهٔ ثابت: ۷)" in text
    assert "دستورهای ۲ تا ۵: در نسخهٔ ۴ با شمارهٔ ۳ تا ۶" in text
    summary = summary_de(diff, Version(3, "2026-11-19"), V4, report_name="x")
    assert "Regel 3 (im Dokument 4)" in summary
    assert "- 2–5 → 3–6" in summary
    assert "feste Nummer 7" in summary


def test_the_stress_accent_does_not_hide_a_rule():
    """-i (Šegefti) written -í (Šegefti) on 2026-12-02 is the same rule."""
    old = rules_of(_dump([("suffixes", "1", "-i (Šegefti)", "Nām", "Nām", "če Goli!")]))
    new = rules_of(_dump([("suffixes", "1", "-í (Šegefti)", "Nām", "Nām", "če Golí!")]))
    assert similarity(old[0], new[0]) > 0.99
    [change] = compare(old, new, by_content=True).of("changed")
    assert change.changed_fields == ("affix", "examples")
    assert not change.cosmetic and not change.unsure


def test_rules_folded_into_one_point_to_it():
    folded: list[Row] = [
        ("suffixes", "1", "-i (Gozarāni)", "Kārvāže", "Kārvāže", "raftami"),
        ("suffixes", "2", "-i (Ārezuyi)", "Kārvāže", "Kārvāže", "didami"),
    ]
    into: list[Row] = [
        (
            "suffixes",
            "1",
            "-í (Pišingozarāni, Ārezuyi)",
            "Pišinkārbon",
            "Kārvāže",
            "āmadí",
        ),
    ]
    old, new = rules_of(_dump(folded)), rules_of(_dump(into))
    assert shared_tags(old[0], new[0]) == 1.0
    diff = compare(old, new, by_content=True)
    assert {c.old.key for c in diff.of("dropped") if c.old} == {"1", "2"}
    assert all(c.resembles == new[0] for c in diff.of("dropped"))
