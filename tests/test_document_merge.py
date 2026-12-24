"""Two windows on one document: nothing anybody wrote may be lost."""

from __future__ import annotations

import itertools
import random
from typing import Any

import pytest

from murfulu.documents.merge import merge, shared
from murfulu.documents.schema import clean, paragraph
from murfulu.documents.text import places, plain

Node = dict[str, Any]


def line(said: str, **attributes: Any) -> Node:
    return paragraph([{"type": "text", "text": said}] if said else [], **attributes)


def doc(*blocks: Node) -> Node:
    return clean({"type": "doc", "content": list(blocks)})


def cell(*lines: str) -> Node:
    return {"type": "tableCell", "content": [line(one) for one in lines]}


def table(*rows: list[Node]) -> Node:
    return {
        "type": "table",
        "content": [{"type": "tableRow", "content": row} for row in rows],
    }


def box(*lines: str) -> Node:
    return table([cell("پاسخ شما:", *lines)])


def said(document: Node) -> list[str]:
    return [one.text for one in places(document)]


BASE = doc(line("نخست"), box(""), line("میان"), box(""), line("پایان"))


def test_two_answers_in_two_boxes_both_arrive():
    mine = doc(line("نخست"), box("درست است"), line("میان"), box(""), line("پایان"))
    theirs = doc(line("نخست"), box(""), line("میان"), box("نه"), line("پایان"))
    made = merge(BASE, mine, theirs)
    assert made.both == 0
    assert made.document == doc(
        line("نخست"), box("درست است"), line("میان"), box("نه"), line("پایان")
    )


def test_two_answers_in_one_box_are_both_kept_and_marked():
    mine = doc(line("نخست"), box("آری"), line("میان"), box(""), line("پایان"))
    theirs = doc(line("نخست"), box("نه"), line("میان"), box(""), line("پایان"))
    made = merge(BASE, mine, theirs)
    assert made.both == 1
    inside = made.document["content"][1]["content"][0]["content"][0]["content"]
    assert [plain(one) for one in inside] == ["پاسخ شما:", "نه", "آری"]
    assert inside[2]["attrs"] == {"twin": True}
    assert "attrs" not in inside[1]


def test_two_words_of_one_sentence_are_merged_word_by_word():
    base = doc(line("این جمله سه واژه بیشتر دارد"))
    mine = doc(line("آن جمله سه واژه بیشتر دارد"))
    theirs = doc(line("این جمله سه واژه کمتر دارد"))
    made = merge(base, mine, theirs)
    assert (said(made.document), made.both) == (["آن جمله سه واژه کمتر دارد"], 0)


def test_the_same_word_changed_twice_keeps_both_sentences():
    base = doc(line("خانه بزرگ است"))
    made = merge(base, doc(line("خانه کوچک است")), doc(line("خانه زیبا است")))
    assert said(made.document) == ["خانه زیبا است", "خانه کوچک است"]
    assert made.both == 1


def test_the_same_change_on_both_sides_is_made_once():
    once = doc(line("نو"), line("تازه"))
    made = merge(doc(line("کهنه")), once, once)
    assert (made.document, made.both) == (once, 0)


def test_the_same_line_added_by_both_is_added_once():
    base = doc(line("یک"), line("دو"))
    mine = doc(line("یک"), line("افزوده"), line("دو"))
    theirs = doc(line("یک"), line("افزوده"), line("دوم"))
    assert said(merge(base, mine, theirs).document) == ["یک", "افزوده", "دوم"]


def test_a_removal_does_not_take_the_others_writing_with_it():
    base = doc(line("یک"), line("دو"), line("سه"))
    mine = doc(line("یک"), line("سه"))
    theirs = doc(line("یک"), line("دو، و این هم نوشته شد"), line("سه"))
    kept = ["یک", "دو، و این هم نوشته شد", "سه"]
    assert said(merge(base, mine, theirs).document) == kept
    assert said(merge(base, theirs, mine).document) == kept
    # And what nobody else touched is gone when one side removed it.
    assert said(merge(base, mine, doc(*base["content"][:3])).document) == ["یک", "سه"]


def test_an_emptied_line_does_not_beat_a_written_one():
    base = doc(line("یک"), line("دو"))
    mine = doc(line("یک"), line(""))
    theirs = doc(line("یک"), line("دو و نیم"))
    for one, other in ((mine, theirs), (theirs, mine)):
        made = merge(base, one, other)
        assert (said(made.document), made.both) == (["یک", "دو و نیم"], 0)


def test_an_edit_beside_an_insertion_is_not_doubled():
    base = doc(line("بند یکم متن"), line("بند دوم متن"))
    mine = doc(line("بند یکم متن"), line("بند دوم متن، ویراسته"))
    theirs = doc(line("بند یکم متن، نو"), line("میانی"), line("بند دوم متن"))
    made = merge(base, mine, theirs)
    assert said(made.document) == ["بند یکم متن، نو", "میانی", "بند دوم متن، ویراسته"]
    assert made.both == 0


def test_a_row_added_and_a_cell_written_are_one_table():
    base = doc(table([cell("خانه"), cell("")], [cell("باغ"), cell("")]))
    mine = doc(table([cell("خانه"), cell("آری")], [cell("باغ"), cell("")]))
    theirs = doc(
        table(
            [cell("خانه"), cell("")], [cell("باغ"), cell("")], [cell("کوه"), cell("نه")]
        )
    )
    made = merge(base, mine, theirs)
    assert made.both == 0
    assert said(made.document) == ["خانه", "آری", "باغ", "", "کوه", "نه"]


def test_a_column_added_while_a_cell_was_written_keeps_both_tables():
    base = doc(table([cell("خانه"), cell("")]))
    mine = doc(table([cell("خانه"), cell("آری")]))
    theirs = doc(table([cell("خانه"), cell(""), cell("ستون نو")]))
    made = merge(base, mine, theirs)
    assert made.both == 1
    assert [one["type"] for one in made.document["content"]] == ["table", "table"]
    assert made.document["content"][1]["attrs"]["twin"] is True
    assert {"آری", "ستون نو"} <= set(said(made.document))


def test_a_paragraph_made_a_heading_while_its_words_changed():
    base = doc(line("عنوان بخش"))
    mine = doc(
        {
            "type": "heading",
            "attrs": {"level": 3},
            "content": [{"type": "text", "text": "عنوان بخش"}],
        }
    )
    theirs = doc(line("عنوان این بخش"))
    made = merge(base, mine, theirs).document
    assert made["content"][0]["type"] == "heading"
    assert made["content"][0]["attrs"] == {"level": 3}
    assert said(made) == ["عنوان این بخش"]


def test_a_list_and_its_points():
    def points(*lines: str) -> Node:
        return {
            "type": "bulletList",
            "content": [{"type": "listItem", "content": [line(one)]} for one in lines],
        }

    base = doc(points("یک", "دو"))
    made = merge(base, doc(points("یکم", "دو")), doc(points("یک", "دو", "سه")))
    assert said(made.document) == ["یکم", "دو", "سه"]


WORDS = "آب باد خاک آتش کوه دشت باغ راه شهر خانه درخت سنگ".split()


def _edited(document: Node, rng: random.Random, tag: str) -> tuple[Node, list[str]]:
    """A document somebody worked on, and the words only they wrote."""
    counter = itertools.count()
    wrote: list[str] = []

    def fresh() -> str:
        wrote.append(f"{tag}{next(counter)}")
        return wrote[-1]

    blocks: list[Node] = []
    for block in document["content"]:
        dice = rng.random()
        if block["type"] == "table":
            rows = []
            for row in block["content"]:
                if rng.random() < 0.1:
                    rows.append([cell(fresh()) for _ in row["content"]])
                cells = [
                    cell(*(fresh() if rng.random() < 0.3 else plain(p)
                           for p in one["content"]))
                    for one in row["content"]
                ]  # fmt: skip
                rows.append(cells)
            if rng.random() < 0.15:
                rows = [[*row, cell(fresh())] for row in rows]
            blocks.append(table(*rows))
        elif dice < 0.15:
            continue
        elif dice < 0.45:
            parts = plain(block).split()
            parts.insert(rng.randrange(len(parts) + 1), fresh())
            blocks.append(line(" ".join(parts)))
        elif dice < 0.6:
            blocks += [block, line(fresh())]
        else:
            blocks.append(block)
    return doc(*blocks), wrote


@pytest.mark.parametrize("seed", range(150))
def test_whatever_two_people_do_every_new_word_is_still_there(seed: int):
    rng = random.Random(seed)

    def some() -> str:
        return " ".join(rng.choice(WORDS) for _ in range(rng.randint(0, 6)))

    base = doc(
        *(
            table(*([cell(some()), cell(some())] for _ in range(rng.randint(1, 4))))
            if rng.random() < 0.3
            else line(some())
            for _ in range(rng.randint(1, 9))
        )
    )
    mine, from_me = _edited(base, rng, "من")
    theirs, from_them = _edited(base, rng, "تو")
    made = merge(base, mine, theirs).document
    text = " ".join(said(made)).split()
    assert not [one for one in (*from_me, *from_them) if one not in text]
    # And it is still a document the store takes as it is.
    assert clean(made) == made


@pytest.mark.parametrize("seed", range(60))
def test_without_a_base_every_line_of_both_is_still_there(seed: int):
    rng = random.Random(seed)
    names = itertools.count()

    def some() -> str:
        return f"واژه{next(names)} و واژه{next(names)}"

    base = doc(
        line(some()),
        table([cell(some()), cell(some())], [cell(some()), cell("")]),
        line(some()),
        box(""),
        line(some()),
    )
    mine, _ = _edited(base, rng, "الف")
    theirs, _ = _edited(base, rng, "ب")
    made = merge(shared(mine, theirs), mine, theirs)
    words = set(" ".join(said(made.document)).split())
    assert words >= set(" ".join(said(mine)).split())
    assert words >= set(" ".join(said(theirs)).split())
    assert made.document == clean(made.document)


def test_two_removals_never_leave_an_empty_page():
    base = doc(line("گزارش"), line("پیش‌نویس"))
    made = merge(base, doc(line("گزارش")), doc(line("پیش‌نویس")))
    assert said(made.document) == ["پیش‌نویس", "گزارش"]
    assert made.both == 1


def test_a_line_break_is_not_the_word_for_one():
    def broken(*pieces: str) -> Node:
        return paragraph(
            [
                {"type": "hardBreak"} if one == "\n" else {"type": "text", "text": one}
                for one in pieces
            ]
        )

    base = doc(broken("الف", "\n", "ب"))
    mine = doc(broken("الف ", "hardBreak", " ب"))
    theirs = doc(broken("الف", "\n", "ب پ"))
    text = " ".join(said(merge(base, mine, theirs).document))
    assert "hardBreak" in text
    assert "پ" in text
