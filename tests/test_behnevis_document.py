"""Versions of the Behnevis book, compared rule by rule, paragraph and cell.

``murfulu.rules.document.behnevis`` splits a version into the text before the
writing rules, the numbered writing rules with their example lines, and the
tables; ``compare_books`` compares two. Tested on small hand-made books, and
the area map (``rules/behnevis_areas.yaml``) on its own.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from murfulu.rules.document.behnevis import Book, compare_books, read_book, split_book
from murfulu.rules.document.behnevis_report import changes_fa, lines_fa
from murfulu.rules.document.behnevis_summary import summary_de
from murfulu.rules.document.persian import Version

ROOT = Path(__file__).resolve().parent.parent
AREAS = yaml.safe_load((ROOT / "rules" / "behnevis_areas.yaml").read_text("utf-8"))

V10, V11 = Version(10, "2026-12-02"), Version(11, "2026-12-03", "پیش‌نویس ۳")
V12 = Version(12, "2026-12-03", "نسخه ۱")

HEAD = [
    "دیباچه",
    "متن دیباچه.",
    "۱-بُن‌واژه‌ها",
    "متن فصل یکم.",
    "۴-نویسانِ بهنویس",
    "جدول بالا ارزش‌های آوایی را دربرمی‌گیرد.",
    "دستورهایِ نوشتن فارسی با نویسانِ بهنویس",
]
RULES = [
    "۱-نویسهِ نخست واژه بزرگ نوشته می‌شود.",
    "Man Goftehāyé urā šenida.",
    "۲-پیشوندِ کارواژه به کارواژه می‌پیوندند، همچون",
    "migoft, hamigoft",
    "۳-پیشوند be- واج‌میانجی y می‌گیرد، همچون",
    "beyāvaram",
]
TABLE = [["فارسی", "بهنویس"], ["آ", "Ā ā"], ["", ""]]


def _book(paragraphs: list[str], tables: list[list[list[str]]] | None = None) -> Book:
    prose, rules, later = split_book(paragraphs)
    return Book("b.docx", "0" * 64, prose, rules, tables or [TABLE], later)


def test_a_book_splits_into_prose_rules_and_examples():
    book = _book(HEAD + RULES)
    assert [r.number for r in book.rules] == ["1", "2", "3"]
    assert book.rules[1].lines == ("migoft, hamigoft",)
    chapters = [chapter for chapter, _ in book.prose]
    assert chapters[0] == "" and chapters[-1] == "۴-نویسانِ بهنویس"
    with pytest.raises(ValueError, match="heading of the writing rules"):
        split_book(RULES)


def test_rules_compare_by_number_and_text_by_paragraph():
    old = _book(HEAD + RULES)
    new_paragraphs = HEAD[:-1] + [
        "«ع» و «ء» در بهنویس با «ˈ» نوشته می‌شوند.",
        HEAD[-1],
        RULES[0],
        RULES[1],
        "۲-پیشوندِ کارواژه به کارواژه می‌پیوندند، همچون",
        "migoft, hamigoft, barmigardam",
        "۴-برای دامنه‌های اینترنتی: č (ch)",
    ]
    table = [row[:] for row in TABLE]
    table[2] = ["ع، ء", "ˈ"]
    diff = compare_books(old, _book(new_paragraphs, [table]))
    assert diff.unchanged_rules == 1
    assert [(c.kind, c.number) for c in diff.rules] == [
        ("changed", "2"),
        ("dropped", "3"),
        ("new", "4"),
    ]
    [prose] = diff.prose
    assert prose.chapter == "۴-نویسانِ بهنویس" and len(prose.added) == 1
    assert [(c.row, c.column, c.new) for c in diff.cells] == [
        (3, 1, "ع، ء"),
        (3, 2, "ˈ"),
    ]

    text = "\n".join(t for _, t in lines_fa(diff, V10, V11))
    assert "دستور ۲: در «migoft, hamigoft, barmigardam …»" in text
    assert "جدول ۱، ردیف ۳، ستون ۱: خالی بود، اکنون «ع، ء»" in text
    summary = summary_de(diff, V10, V11, areas=AREAS, report_name="x")
    assert "- Regel 2 (betrifft: automatische Umschrift, Wortbank" in summary
    assert "Tabelle 1, Zeile 3, Spalte 2: «leer» → «ˈ»" in summary
    assert "an 1 Stelle geändert und die Tabellen in 2 Zellen." in summary


def test_a_line_moved_to_another_rule_says_where():
    old = _book(HEAD + RULES[:4] + ["Jānām-Barnām"])
    new = _book(HEAD + RULES[:4] + ["۳-فونت بهنویس", "Jānām-Barnām"])
    diff = compare_books(old, new)
    assert diff.moved == {"Jānām-Barnām": "3"}
    [line] = [t for k, t in lines_fa(diff, V10, V11) if t.startswith("دستور ۲")]
    assert line == "دستور ۲: ۱ سطر به دستور ۳ رفت"


def test_an_edit_inside_a_line_shows_the_words():
    [phrase] = changes_fa(
        ["Harjā ke bāšam, Irān Sarāyé man ast."],
        ["Harjā, ke bāšam, Irān Sarāyé man ast."],
    )
    assert "افزوده شد" in phrase and "Harjā," in phrase and "برداشته شد" in phrase


def test_a_docx_is_read(tmp_path: Path):
    import docx

    document = docx.Document()
    for text in HEAD + RULES:
        document.add_paragraph(text)
    table = document.add_table(rows=2, cols=2)
    table.cell(1, 1).text = "Ā ā"
    path = tmp_path / "book.docx"
    document.save(str(path))
    book = read_book(path)
    assert len(book.sha256) == 64 and len(book.rules) == 3
    assert book.tables == [[["", ""], ["", "Ā ā"]]]


def test_every_writing_rule_of_version_1_has_its_areas():
    known = {"bank", "reading_screen", "word_formation", "terms", "conjugation", "none"}
    rules = AREAS["writing_rules"]
    assert set(rules) == {str(n) for n in range(1, 27)} | {"3b"}
    assert set(AREAS["draft_numbers"].values()) <= set(rules)
    entries = [*rules.values(), *AREAS["book"].values(), *AREAS["tables"].values()]
    for entry in entries:
        assert entry["topic"] and set(entry["areas"]) <= known


def test_every_writing_rule_says_how_the_current_book_numbers_it():
    """«نسخه ۲» numbers the rules 1–26 anew.

    Two moved into the punctuation chapter; every number it writes belongs to
    one key.
    """
    rules = AREAS["writing_rules"]
    written = [str(e["written_as"]) for e in rules.values() if e["written_as"]]
    also = [str(e["also_written_as"]) for e in rules.values() if "also_written_as" in e]
    assert sorted([*written, *also], key=int) == [str(n) for n in range(1, 27)]
    moved = {key for key, e in rules.items() if e["written_as"] is None}
    assert moved == {"19", "24"}
    assert all(rules[key]["moved_to"] in AREAS["book"] for key in moved)
    assert rules["3b"]["written_as"] == "4" and rules["18"]["written_as"] == "19"


def test_a_renumbered_version_is_read_by_content():
    """The linguist's version 1: a paragraph became rule 1, the rest moved up."""
    glottal = "«ع» و «ء» در بهنویس با «ˈ» نوشته می‌شوند، همچون Maˈlum."
    old = _book(HEAD[:-1] + [glottal, HEAD[-1]] + RULES)
    renumbered = [
        "۱-" + glottal,
        "۱-نویسهِ نخست واژه بزرگ نوشته می‌شود.",
        RULES[1],
        "۲-پیشوندِ کارواژه به کارواژه می‌پیوندند، همچون",
        RULES[3],
        "۳-پیشوند be- واج‌میانجی y می‌گیرد، همچون",
        RULES[5],
    ]
    new = _book(HEAD + renumbered)
    assert [r.number for r in new.rules] == ["1", "1b", "2", "3"]
    by_number = compare_books(old, new)
    assert [c.kind for c in by_number.rules] == ["changed", "new"]
    diff = compare_books(old, new, by_content=True)
    assert diff.unchanged_rules == 3 and not diff.prose
    [rule] = diff.rules
    assert (rule.kind, rule.number, rule.chapter) == (
        "from_text",
        "1",
        "۴-نویسانِ بهنویس",
    )
    assert diff.renumbered == [("1", "1b")] and diff.duplicates == ["1"]

    text = "\n".join(t for _, t in lines_fa(diff, V11, V12))
    assert "از پیش‌نویس ۳ (۳ دسامبر ۲۰۲۶) به نسخهٔ ۱ (۳ دسامبر ۲۰۲۶)" in text
    assert "دستور ۱: پیش‌تر بندی از فصل «۴-نویسانِ بهنویس» بود" in text
    assert "دستور ۱ پیش‌نویس ۳: اکنون ۱ (دومین)" in text
    assert "شمارهٔ ۱ دو بار آمده است" in text
    summary = summary_de(diff, V11, V12, areas=AREAS, report_name="x")
    assert "Version 12 = «نسخه ۱»" in summary
    assert "- Regel 1 (betrifft: Wortbank (Formen aus karbon))" in summary


# -- «نسخه ۲»: the book goes on after the writing rules ----------------------

LATER = [
    "۲-سجاوندی در بهنویسی",
    "بست‌نشان « . »",
    "Man be Xāne raftam.",
    "۱. بیش‌جدا‌نشان اجزای هم‌پایه را گروه‌بندی می‌کند، همچون",
    "۴-برای دامنه‌های اینترنتی: č (ch)",
    "۵-برای دامنه‌های اینترنتی، بار دیگر: č (ch)",
    "۳-دستورهای واژه‌سازی",
    "Vāžesāzi bā Pišvand",
]


def test_the_rules_end_at_a_chapter_heading_and_the_count_goes_on_after_it():
    """A short numbered paragraph below the last rule's number opens a chapter.

    The punctuation chapter and the word-formation chapter are the book's later
    text, not rules «2b» and «3b»; paragraphs that continue the rules' own
    count (4 and 5 after 3, as «نسخه ۲» writes 25 and 26 after its
    punctuation chapter) are still writing rules, wherever they stand.
    """
    prose, rules, later = split_book(HEAD + RULES + LATER)
    assert [r.number for r in rules] == ["1", "2", "3", "4", "5"]
    assert rules[3].text.startswith("برای دامنه‌های اینترنتی:")
    chapters = [chapter for chapter, _ in later]
    assert chapters[0] == "۲-سجاوندی در بهنویسی"
    assert chapters[-1] == "۳-دستورهای واژه‌سازی"
    assert "Vāžesāzi bā Pišvand" in [t for _, t in later]
    assert prose[-1][1] == HEAD[-1]


def test_a_rule_that_became_a_paragraph_of_a_later_chapter_is_to_text():
    old = _book(HEAD + RULES)
    new = _book(
        HEAD
        + RULES[:4]
        + [
            "۱-سجاوندی در بهنویسی",
            "پیشوند be- پیش از واکه واج‌میانجی y می‌گیرد، همچون",
            "beyāvaram",
        ]
    )
    diff = compare_books(old, new)
    [moved] = diff.of("to_text")
    assert moved.number == "3" and moved.chapter == "۱-سجاوندی در بهنویسی"
    assert all("beyāvaram" not in p.added for p in diff.prose)


def test_tables_are_paired_by_their_header_not_their_place():
    """«نسخه ۲» moved the terms table to the end; it is compared with itself."""
    terms = [["دستور سنتی", "برابرنهاده"], ["اسم", "نام"]]
    letters = [["فارسی", "بهنویس"], ["آ", "Ā ā"]]
    old = _book(HEAD + RULES, [terms, letters])
    moved_terms = [row[:] for row in terms]
    moved_terms[1] = ["اسم", "نامِ"]
    new = _book(HEAD + RULES, [letters, moved_terms])
    diff = compare_books(old, new)
    assert diff.tables_moved == [(2, 1), (1, 2)]
    assert [(c.table, c.row, c.column) for c in diff.cells] == [(2, 2, 2)]
    assert not diff.reshaped
    # The area map knows the old book's places: the moved terms table is
    # still the terms (a review of 2026-12-11 found it read as nothing).
    areas = {"tables": {1: {"areas": ["terms"]}, 2: {"areas": ["bank"]}}}
    summary = summary_de(diff, V11, V12, areas=areas, report_name="x")
    [line] = [one for one in summary.splitlines() if one.startswith("- Tabelle 2,")]
    assert line.endswith("(betrifft: Grammatikbegriffe)")
