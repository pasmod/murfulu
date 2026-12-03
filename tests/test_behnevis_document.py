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
from murfulu.rules.document.behnevis_report import changes_fa, lines_fa, summary_de
from murfulu.rules.document.persian import Version

ROOT = Path(__file__).resolve().parent.parent
AREAS = yaml.safe_load((ROOT / "rules" / "behnevis_areas.yaml").read_text("utf-8"))

V10, V11 = Version(10, "2026-12-02"), Version(11, "2026-12-03")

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
    prose, rules = split_book(paragraphs)
    return Book("b.docx", "0" * 64, prose, rules, tables or [TABLE])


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


def test_every_writing_rule_of_the_final_version_has_its_areas():
    known = {"bank", "reading_screen", "word_formation", "terms", "conjugation", "none"}
    rules = AREAS["writing_rules"]
    assert sorted(rules) == list(range(1, 25))
    entries = [*rules.values(), *AREAS["book"].values(), *AREAS["tables"].values()]
    for entry in entries:
        assert entry["topic"] and set(entry["areas"]) <= known
