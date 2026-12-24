"""What a Word file can hold that is easy to walk past without noticing.

Each of these was read by the importer *and* by the check that watches it as
if it were not there. Every file is built here, out of invented text.
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Any

import docx
import pytest
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

from murfulu.documents import changes, fidelity, from_docx, to_docx
from murfulu.documents.schema import clean, paragraph
from murfulu.documents.text import plain
from tests.test_document_files import _line, _run, _tool, word

MATH = 'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"'
SUM = "<m:oMath><m:r><m:t>x=2</m:t></m:r></m:oMath>"


def _refused(raw: bytes, *, without: bool = False) -> str:
    tool = _tool("load_document")
    with pytest.raises(tool.LoadError) as said:
        tool.convert(raw, without=without)
    return str(said.value)


def test_words_inside_a_custom_wrapper_are_read():
    raw = word(
        _line(_run("پیش")),
        f'<w:customXml w:element="a">{_line(_run("درون"))}</w:customXml>',
        _line(_run("پس")),
    )
    made = from_docx.read(raw)
    assert [plain(one) for one in made.document["content"]] == ["پیش", "درون", "پس"]
    assert not made.lost
    assert fidelity.compare(raw, made.document).whole


def test_a_sentence_that_was_moved_is_read_where_it_is_now():
    raw = word(
        f"<w:p><w:moveFrom>{_run('جابه‌جا')}</w:moveFrom>{_run('یک')}</w:p>",
        f"<w:p>{_run('دو ')}<w:moveTo>{_run('جابه‌جا')}</w:moveTo></w:p>",
    )
    made = from_docx.read(raw)
    assert [plain(one) for one in made.document["content"]] == ["یک", "دو جابه‌جا"]
    assert fidelity.compare(raw, made.document).whole


@pytest.mark.parametrize(
    "block",
    [
        f"<w:p><m:oMathPara {MATH}>{SUM}</m:oMathPara></w:p>",
        f"<w:p>{_run('الف')}{SUM.replace('<m:oMath>', f'<m:oMath {MATH}>')}</w:p>",
        f"<m:oMathPara {MATH}>{SUM}</m:oMathPara>",
        "<w:altChunk/>",
    ],
)
def test_a_formula_or_a_file_inside_the_file_stops_the_load(block: str):
    raw = word(_line(_run("متن")), block)
    made = from_docx.read(raw)
    assert made.lost
    # The second reader sees it by itself.
    assert not fidelity.compare(raw, made.document).whole
    assert _refused(raw)
    _, proof = _tool("load_document").convert(raw, without=True)
    assert any("left out as asked" in one for one in proof)


def test_text_in_a_header_stops_the_load_unless_it_may_stay_out():
    file = docx.Document(io.BytesIO(word(_line(_run("متن")))))
    file.sections[0].header.paragraphs[0].text = "سربرگ"
    out = io.BytesIO()
    file.save(out)
    assert "سربرگ" in _refused(out.getvalue())
    _tool("load_document").convert(out.getvalue(), without=True)


def test_a_file_that_unpacks_to_far_too_much_is_not_opened():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as file:
        for at in range(3):
            file.writestr(f"word/{at}.xml", b"0" * 40_000_000)
    assert "too large" in _refused(out.getvalue())


def test_a_text_that_could_never_be_saved_again_is_not_loaded(
    monkeypatch: pytest.MonkeyPatch,
):
    tool = _tool("load_document")
    monkeypatch.setattr(tool, "MAX_BYTES", 200)
    with pytest.raises(tool.LoadError, match="larger than a document"):
        tool.convert(word(*(_line(_run("یک خط بلند")) for _ in range(9))))


# -- numbered lists ----------------------------------------------------------


def _numbered(
    tmp_path: Path,
    starts: dict[int, int],
    *points: tuple[int, str],
    outer: str = "decimal",
    inner: str = "",
    override: str = "",
) -> Any:
    """A file whose points name numberings; 0 stands for a plain sentence.

    A point's number is the numbering's, plus a thousand for the inner level.
    """
    file = docx.Document()
    root = file.part.numbering_part.element
    levels = "".join(
        f'<w:lvl w:ilvl="{at}"><w:start w:val="1"/><w:numFmt w:val="{kind}"/>{more}'
        "</w:lvl>"
        for at, kind, more in ((0, outer, ""), (1, "decimal", inner))
    )
    scheme = f'<w:abstractNum {nsdecls("w")} w:abstractNumId="90">{levels}'
    root.insert(0, parse_xml(f"{scheme}</w:abstractNum>"))
    for number, start in starts.items():
        restart = (
            f'<w:lvlOverride w:ilvl="0"><w:startOverride w:val="{start}"/>'
            "</w:lvlOverride>"
            if start
            else ""
        )
        root.append(
            parse_xml(
                f'<w:num {nsdecls("w")} w:numId="{number}">'
                f'<w:abstractNumId w:val="90"/>{restart}{override}</w:num>'
            )
        )
    for number, said in points:
        line = file.add_paragraph(said)
        if not number:
            continue
        properties = line._p.get_or_add_pPr()
        named = OxmlElement("w:numPr")
        for tag, value in (("ilvl", number // 1000), ("numId", number % 1000)):
            one = OxmlElement(f"w:{tag}")
            one.set(qn("w:val"), str(value))
            named.append(one)
        properties.append(named)
    path = tmp_path / "lists.docx"
    file.save(path)
    return from_docx.read(path.read_bytes()).document["content"]


def test_a_list_goes_on_counting_after_a_sentence(tmp_path: Path):
    made = _numbered(tmp_path, {91: 0}, (91, "یک"), (91, "دو"), (0, "متن"), (91, "سه"))
    assert [one["type"] for one in made] == ["orderedList", "paragraph", "orderedList"]
    assert "attrs" not in made[0]
    assert made[2]["attrs"] == {"start": 3}


def test_a_list_that_starts_anew_is_a_list_of_its_own(tmp_path: Path):
    made = _numbered(
        tmp_path, {91: 0, 92: 1, 93: 7}, (91, "یک"), (91, "دو"), (92, "یک"), (93, "هفت")
    )
    assert [len(one["content"]) for one in made] == [2, 1, 1]
    assert [one.get("attrs", {}).get("start", 1) for one in made] == [1, 1, 7]


def test_points_inside_a_point_count_for_themselves(tmp_path: Path):
    made = _numbered(
        tmp_path,
        {91: 0},
        (91, "۱"),
        (1091, "۱.۱"),
        (1091, "۱.۲"),
        (91, "۲"),
        (1091, "۲.۱"),
    )
    assert len(made) == 1
    first, second = made[0]["content"]
    assert len(first["content"][1]["content"]) == 2
    assert "attrs" not in second["content"][1]


def _inner(point: Any) -> list[int]:
    """The first numbers of the lists inside a point."""
    return [
        one.get("attrs", {}).get("start", 1)
        for one in point["content"]
        if one["type"] == "orderedList"
    ]


NESTED = ((91, "۱"), (1091, "۱.۱"), (1091, "۱.۲"), (91, "۲"), (1091, "۲.۱"))


def test_numbers_inside_bullets_start_anew_in_each(tmp_path: Path):
    made = _numbered(tmp_path, {91: 0}, *NESTED, outer="bullet")
    assert [_inner(one) for one in made[0]["content"]] == [[1], [1]]


def test_an_inner_list_starts_where_its_numbering_says_each_time(tmp_path: Path):
    fourth = '<w:lvlOverride w:ilvl="1"><w:startOverride w:val="4"/></w:lvlOverride>'
    made = _numbered(tmp_path, {91: 0}, *NESTED, override=fourth)
    assert [_inner(one) for one in made[0]["content"]] == [[4], [4]]


def test_an_inner_list_that_never_starts_anew_goes_on(tmp_path: Path):
    made = _numbered(tmp_path, {91: 0}, *NESTED, inner='<w:lvlRestart w:val="0"/>')
    assert [_inner(one) for one in made[0]["content"]] == [[1], [3]]


def test_a_first_number_survives_word_and_back():
    points = [{"type": "listItem", "content": [_text(one)]} for one in ("الف", "ب")]
    start = {"type": "orderedList", "attrs": {"start": 5}, "content": points}
    whole = clean({"type": "doc", "content": [start]})
    assert from_docx.read(to_docx.write(whole, "عنوان")).document == whole


# -- what was written, told whole --------------------------------------------


def _text(said: str) -> dict[str, Any]:
    return paragraph([{"type": "text", "text": said}] if said else [])


def _box(*rows: str) -> dict[str, Any]:
    cells = [
        [{"type": "tableCell", "attrs": {}, "content": [_text(one)]}] for one in rows
    ]
    return {
        "type": "table",
        "attrs": {"box": True},
        "content": [{"type": "tableRow", "content": one} for one in cells],
    }


def _points(*items: list[str], kind: str = "bulletList", **attrs: int) -> Any:
    return {
        "type": kind,
        "attrs": attrs,
        "content": [
            {"type": "listItem", "content": [_text(one) for one in lines]}
            for lines in items
        ],
    }


def _changes(before: Any, after: Any) -> list[changes.Change]:
    return changes.changes(
        clean({"type": "doc", "content": [before]}),
        clean({"type": "doc", "content": [after]}),
    )


def test_an_answer_in_a_row_added_to_the_box_is_told():
    found = _changes(_box("نظر شما:"), _box("نظر شما:", "پاسخ در سطر دوم"))
    assert any("پاسخ در سطر دوم" in one.after for one in found)


@pytest.mark.parametrize(
    "after",
    [
        _points(["الف", "ب"], ["پ"], kind="orderedList"),
        _points(["الف"], ["ب"], ["پ"]),
    ],
)
def test_another_kind_of_list_is_told(after: Any):
    found = _changes(_points(["الف", "ب"], ["پ"]), after)
    assert [one.kind for one in found] == ["look"]
