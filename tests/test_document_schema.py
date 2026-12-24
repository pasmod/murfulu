"""What a stored document may hold, and how its lines are read.

Everything here is invented text: the real documents live in the store.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from murfulu.documents.schema import DocumentRefusedError, clean, paragraph, read
from murfulu.documents.text import LATIN, direction, places

LINES = json.loads(
    (Path(__file__).parent / "document_lines.json").read_text(encoding="utf-8")
)["lines"]


def doc(*blocks: object) -> dict[str, object]:
    return {"type": "doc", "content": list(blocks)}


def words(said: str, *marks: object) -> dict[str, object]:
    return {"type": "text", "text": said} | ({"marks": list(marks)} if marks else {})


def test_a_document_of_known_parts_passes_unchanged():
    given = doc(
        {
            "type": "heading",
            "attrs": {"level": 2, "newPage": True},
            "content": [words("بخش")],
        },
        paragraph([words("یک "), words("دو", {"type": "bold"})]),
        {
            "type": "table",
            "content": [
                {
                    "type": "tableRow",
                    "content": [
                        {
                            "type": "tableCell",
                            "attrs": {"background": "#f1f6fa", "colwidth": [120]},
                            "content": [paragraph([words("خانه")])],
                        }
                    ],
                }
            ],
        },
    )
    assert clean(given) == given
    assert clean(clean(given)) == clean(given)


def test_scripts_images_and_links_do_not_survive_but_their_words_do():
    given = doc(
        {"type": "script", "content": [words("alert(1)")]},
        {"type": "image", "attrs": {"src": "https://example.org/x.png"}},
        {
            "type": "paragraph",
            "attrs": {"onclick": "x()", "style": "position:fixed", "class": "a"},
            "content": [
                words(
                    "پیوند",
                    {"type": "link", "attrs": {"href": "javascript:x()"}},
                    {"type": "bold", "attrs": {"onload": "x()"}},
                )
            ],
        },
    )
    assert clean(given) == doc(
        paragraph([words("alert(1)")]),
        paragraph([words("پیوند", {"type": "bold"})]),
    )


@pytest.mark.parametrize(
    "colour",
    [
        "red",
        "#fff",
        "url(https://example.org)",
        "#12345g",
        "#123456;x",
        "#123456\n",
        7,
        None,
    ],
)
def test_a_colour_is_six_digits_or_nothing(colour: object):
    given = doc(
        paragraph([words("رنگ", {"type": "textStyle", "attrs": {"color": colour}})])
    )
    assert clean(given) == doc(paragraph([words("رنگ")]))


def test_a_colour_that_is_one_is_kept_in_one_spelling():
    mark = {"type": "highlight", "attrs": {"color": "#FFEE00"}}
    kept = clean(doc(paragraph([words("رنگ", mark)])))
    assert kept["content"][0]["content"][0]["marks"] == [
        {"type": "highlight", "attrs": {"color": "#ffee00"}}
    ]


def test_what_a_database_cannot_hold_is_taken_out():
    said = "الف\x00ب\ud800\tپ"
    assert clean(doc(paragraph([words(said)]))) == doc(paragraph([words("الفب\tپ")]))


def test_defaults_are_left_out_and_neighbours_joined():
    given = doc(
        {
            "type": "paragraph",
            "attrs": {"dir": None, "align": None, "twin": False},
            "content": [
                words("یک", {"type": "italic"}, {"type": "bold"}),
                words(" دو", {"type": "bold"}, {"type": "italic"}),
            ],
        }
    )
    both = [{"type": "bold"}, {"type": "italic"}]
    assert clean(given) == doc(paragraph([words("یک دو", *both)]))


def test_a_cell_and_a_list_item_always_have_a_line():
    given = doc(
        {"type": "table", "content": [{"type": "tableRow", "content": [
            {"type": "tableCell", "attrs": {"colspan": 0, "rowspan": "9"}}]}]},
        {"type": "bulletList", "content": [{"type": "listItem"}]},
    )  # fmt: skip
    table, points = clean(given)["content"]
    assert table["content"][0]["content"][0] == {
        "type": "tableCell",
        "content": [paragraph()],
    }
    assert points["content"][0]["content"] == [paragraph()]


@pytest.mark.parametrize("given", [None, [], "doc", {"type": "paragraph"}])
def test_what_is_not_a_document_is_refused(given: object):
    with pytest.raises(DocumentRefusedError):
        clean(given)


def test_an_empty_document_has_one_line_to_write_in():
    assert clean({"type": "doc"}) == doc(paragraph())


def test_depth_and_size_are_limited():
    deep: dict[str, object] = {"type": "x", "content": [words("ته")]}
    for _ in range(100):
        deep = {"type": "x", "content": [deep]}
    with pytest.raises(DocumentRefusedError):
        clean(doc(deep))
    with pytest.raises(DocumentRefusedError):
        read(b"[" * 200_000)
    with pytest.raises(DocumentRefusedError):
        read(b" " * 4_000_001)
    with pytest.raises(DocumentRefusedError):
        read(b"{no")


@pytest.mark.parametrize("line", LINES, ids=[one["text"][:20] for one in LINES])
def test_the_lines_the_editor_and_the_server_read_alike(line: dict[str, object]):
    said = str(line["text"])
    assert [found.group() for found in LATIN.finditer(said)] == line["latin"]
    assert direction(said) == line["direction"]


def test_places_know_where_they_stand():
    def cell(kind: str, said: str) -> dict[str, object]:
        return {"type": kind, "content": [paragraph([words(said)])]}

    given = clean(
        doc(
            {"type": "heading", "attrs": {"level": 2}, "content": [words("بخش")]},
            {"type": "heading", "attrs": {"level": 3}, "content": [words("زیر")]},
            {
                "type": "table",
                "content": [
                    {
                        "type": "tableRow",
                        "content": [
                            cell("tableHeader", "واژه"),
                            cell("tableHeader", "پاسخ"),
                        ],
                    },
                    {
                        "type": "tableRow",
                        "content": [
                            cell("tableCell", "خانه"),
                            cell("tableCell", "آری"),
                        ],
                    },
                ],
            },
            {
                "type": "table",
                "content": [
                    {"type": "tableRow", "content": [cell("tableCell", "پاسخ شما:")]}
                ],
            },
        )
    )
    found = list(places(given))
    last = found[-1]
    assert (last.kind, last.box, last.table, last.under) == (
        "cell",
        True,
        2,
        ("بخش", "زیر"),
    )
    answer = found[-2]
    assert (answer.text, answer.row, answer.column) == ("آری", 2, 2)
    assert answer.heads == ("پاسخ", "خانه")
