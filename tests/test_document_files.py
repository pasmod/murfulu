"""Word in, Word and Markdown out, and the list of what was written.

Every file here is built in the test, out of invented text: no document of
ours, and no part of one, is in this repository.
"""

from __future__ import annotations

import importlib.util
import io
import sys
import zipfile
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import docx
import pytest
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from murfulu.db import documents as store
from murfulu.db.models import Base
from murfulu.documents import changes, fidelity, from_docx, to_docx, to_markdown
from murfulu.documents.schema import clean
from murfulu.documents.text import places, plain

ROOT = Path(__file__).resolve().parent.parent
LRM, RLM = "\u200e", "\u200f"


def _run(text: str, *, rtl: bool = True, extra: str = "") -> str:
    flag = "<w:rtl/>" if rtl else ""
    return (
        f'<w:r><w:rPr>{extra}{flag}</w:rPr><w:t xml:space="preserve">{text}</w:t></w:r>'
    )


def _line(*runs: str, extra: str = "", bidi: bool = True) -> str:
    flag = "<w:bidi/>" if bidi else ""
    return f"<w:p><w:pPr>{extra}{flag}</w:pPr>{''.join(runs)}</w:p>"


def _cell(*lines: str, extra: str = "") -> str:
    return f"<w:tc><w:tcPr>{extra}</w:tcPr>{''.join(lines)}</w:tc>"


def _row(*cells: str, head: bool = False) -> str:
    flag = "<w:trPr><w:tblHeader/></w:trPr>" if head else ""
    return f"<w:tr>{flag}{''.join(cells)}</w:tr>"


def _table(*rows: str, widths: tuple[int, ...] = ()) -> str:
    grid = "".join(f'<w:gridCol w:w="{one}"/>' for one in widths)
    return f"<w:tbl><w:tblPr/><w:tblGrid>{grid}</w:tblGrid>{''.join(rows)}</w:tbl>"


def word(*blocks: str) -> bytes:
    """A Word file with these blocks as its body."""
    file = docx.Document()
    body = file.element.body
    for block in blocks:
        made = parse_xml(f"<w:body {nsdecls('w')}>{block}</w:body>")
        for one in list(made):
            body.insert(len(body) - 1, one)
    out = io.BytesIO()
    file.save(out)
    return out.getvalue()


def _tool(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


HEAD = '<w:shd w:val="clear" w:color="auto" w:fill="E6EFF5"/>'
SAMPLE = word(
    _line(_run("باغِ کوچک"), extra='<w:pStyle w:val="Title"/>'),
    _line(_run("درخت‌ها"), extra='<w:pStyle w:val="Heading2"/>'),
    _line(
        _run(f"در باغ {RLM}"),
        _run(f"{LRM}Derakhté sib.{LRM}", rtl=False),
        _run(f"{RLM} کاشته‌اند و "),
        _run("تماشایی", extra="<w:b/><w:i/>"),
        _run(" است."),
    ),
    _line(),
    _table(
        _row(
            _cell(_line(_run("میوه", extra="<w:b/>")), extra=HEAD),
            _cell(_line(_run("رنگ", extra="<w:b/>")), extra=HEAD),
            head=True,
        ),
        _row(
            _cell(_line(_run("سیب"))),
            _cell(_line(_run("sorx", rtl=False), bidi=False)),
        ),
        _row(_cell(_line(_run("به"))), _cell(_line())),
        widths=(3000, 1500),
    ),
    _table(
        _row(
            _cell(
                _line(_run("نظر شما:", extra='<w:b/><w:color w:val="123B5D"/>')),
                _line(_run(" ")),
                extra='<w:shd w:val="clear" w:color="auto" w:fill="F1F6FA"/>',
            )
        ),
        widths=(9000,),
    ),
)


@pytest.fixture
def sample() -> dict[str, Any]:
    return from_docx.read(SAMPLE).document


def test_the_words_the_headings_and_the_boxes_arrive(sample: dict[str, Any]) -> None:
    kinds = [one["type"] for one in sample["content"]]
    assert kinds[:4] == ["heading", "heading", "paragraph", "paragraph"]
    assert [one["attrs"]["level"] for one in sample["content"][:2]] == [1, 2]
    table, box = sample["content"][4:6]
    assert table["content"][0]["content"][0]["type"] == "tableHeader"
    assert table["content"][1]["content"][0]["attrs"]["colwidth"] == [200]
    assert box["attrs"] == {"box": True}
    assert [one.text for one in places(sample) if one.box] == ["نظر شما:", " "]


def test_direction_marks_go_and_a_latin_sentence_keeps_its_full_stop(
    sample: dict[str, Any],
) -> None:
    line = sample["content"][2]
    assert plain(line) == "در باغ Derakhté sib. کاشته‌اند و تماشایی است."
    latin = [one for one in line["content"] if one.get("marks") == [{"type": "latin"}]]
    assert [one["text"] for one in latin] == ["Derakhté sib."]


def test_the_look_every_head_cell_has_is_not_stored(sample: dict[str, Any]) -> None:
    cell = sample["content"][4]["content"][0]["content"][0]
    assert cell["content"][0]["content"] == [{"type": "text", "text": "میوه"}]
    label = sample["content"][5]["content"][0]["content"][0]["content"][0]
    assert [one["type"] for one in label["content"][0]["marks"]] == [
        "bold",
        "textStyle",
    ]


def test_the_proof_holds_for_a_whole_file(sample: dict[str, Any]) -> None:
    held = fidelity.compare(SAMPLE, sample)
    assert held.whole
    assert held.controls == 4
    assert held.counts["answer boxes"] == 1
    assert held.counts["tables"] == 1
    assert held.counts["cells"] == 7


@pytest.mark.parametrize("harm", ["word", "swap", "row", "empty line"])
def test_the_proof_fails_when_something_is_missing(
    sample: dict[str, Any], harm: str
) -> None:
    blocks = sample["content"]
    if harm == "word":
        blocks[0]["content"][0]["text"] = "باغ کوچک"
    elif harm == "swap":
        blocks[1], blocks[2] = blocks[2], blocks[1]
    elif harm == "row":
        blocks[4]["content"].pop()
    else:
        blocks.pop(3)
    assert not fidelity.compare(SAMPLE, sample).whole


LISTS = word(
    _line(_run("یک"), extra='<w:pStyle w:val="ListBullet"/>'),
    _line(_run("دو"), extra='<w:pStyle w:val="ListBullet"/>'),
    _line(_run("پس از فهرست")),
    _line(_run("نخست"), extra='<w:pStyle w:val="ListNumber"/>'),
)


def test_lists_become_lists_and_nothing_is_lost() -> None:
    made = from_docx.read(LISTS).document
    kinds = [one["type"] for one in made["content"]]
    assert kinds == ["bulletList", "paragraph", "orderedList"]
    assert len(made["content"][0]["content"]) == 2
    assert fidelity.compare(LISTS, made).whole


def test_cells_merged_downwards_and_across() -> None:
    down = '<w:vMerge w:val="restart"/>'
    raw = word(
        _table(
            _row(
                _cell(_line(_run("بلند")), extra=down),
                _cell(_line(_run("یک"))),
                _cell(_line(_run("دو"))),
            ),
            _row(
                _cell(_line(), extra="<w:vMerge/>"),
                _cell(_line(_run("پهن")), extra='<w:gridSpan w:val="2"/>'),
            ),
            widths=(1500, 1500, 1500),
        )
    )
    made = from_docx.read(raw).document
    rows = made["content"][0]["content"]
    assert rows[0]["content"][0]["attrs"]["rowspan"] == 2
    assert rows[1]["content"][0]["attrs"]["colspan"] == 2
    assert fidelity.compare(raw, made).whole
    again = from_docx.read(to_docx.write(made, "")).document
    assert _without_widths(again) == _without_widths(made)


def test_a_tracked_deletion_is_gone_and_an_insertion_is_there() -> None:
    raw = word(
        "<w:p>"
        + _run("ماند ")
        + '<w:del w:id="1" w:author="x"><w:r><w:delText>رفت</w:delText></w:r></w:del>'
        + f'<w:ins w:id="2" w:author="x">{_run("آمد")}</w:ins></w:p>'
    )
    made = from_docx.read(raw).document
    assert plain(made["content"][0]) == "ماند آمد"
    assert fidelity.compare(raw, made).whole


def test_what_has_no_place_is_named() -> None:
    raw = word(
        "<w:p>" + _run("متن") + "<w:r><w:drawing/></w:r>"
        '<w:r><w:footnoteReference w:id="2"/></w:r></w:p>'
    )
    assert from_docx.read(raw).lost == ["a picture or a drawing", "a footnote"]


def _without_widths(node: dict[str, Any]) -> dict[str, Any]:
    """Pixels to centimetres and back is a pixel off; nothing else may be."""
    made = dict(node)
    made["attrs"] = {
        name: value for name, value in node.get("attrs", {}).items()
        if name != "colwidth"
    }  # fmt: skip
    made["content"] = [_without_widths(one) for one in node.get("content", [])]
    return made


RICH = clean(
    {
        "type": "doc",
        "content": [
            {"type": "heading", "attrs": {"level": level}, "content": [
                {"type": "text", "text": f"عنوان {level}"}]}
            for level in (1, 2, 3, 4)
        ]
        + [
            {"type": "paragraph", "attrs": attributes, "content": [
                {"type": "text", "text": "رنگ "},
                {"type": "text", "text": "سرخ", "marks": marks},
                {"type": "hardBreak"},
                {"type": "text", "text": "و rang (abi) در متن"},
            ]}
            for attributes, marks in (
                ({}, [{"type": "bold"}, {"type": "underline"}]),
                ({"align": "center"}, [{"type": "italic"}, {"type": "strike"}]),
                ({"align": "end"}, [
                    {"type": "textStyle", "attrs": {"color": "#aa0000"}}]),
                ({"align": "justify", "newPage": True}, [
                    {"type": "highlight", "attrs": {"color": "#fff2a8"}}]),
            )
        ]
        + [
            {"type": "orderedList", "content": [
                {"type": "listItem", "content": [
                    {"type": "paragraph", "content": [{"type": "text", "text": "یک"}]},
                    {"type": "bulletList", "content": [{"type": "listItem", "content": [
                        {"type": "paragraph", "content": [
                            {"type": "text", "text": "درون"}]}]}]},
                ]},
                {"type": "listItem", "content": [
                    {"type": "paragraph", "content": [
                        {"type": "text", "text": "دو"}]}]},
            ]},
            {"type": "paragraph"},
        ],
    }
)  # fmt: skip


@pytest.mark.parametrize("which", ["sample", "rich"])
def test_out_to_word_and_in_again_is_the_same_document(which: str) -> None:
    before = from_docx.read(SAMPLE).document if which == "sample" else RICH
    raw = to_docx.write(before, "متن")
    again = from_docx.read(raw)
    assert again.title == "متن"
    assert not again.lost
    assert _without_widths(again.document) == _without_widths(before)
    assert fidelity.compare(raw, again.document).whole


def test_a_latin_word_is_held_by_marks_on_both_sides() -> None:
    raw = to_docx.write(RICH, "")
    with zipfile.ZipFile(io.BytesIO(raw)) as file:
        body = file.read("word/document.xml").decode()
    assert f"{LRM}rang{LRM}" in body
    assert f"{RLM} ({RLM}" in body


def test_markdown_has_every_word_and_no_accidental_signs() -> None:
    said = to_markdown.write(from_docx.read(SAMPLE).document)
    assert said.startswith("# باغِ کوچک\n\n## درخت‌ها\n\n")
    assert "***تماشایی***" in said
    assert "| میوه | رنگ |\n| --- | --- |\n| سیب | sorx |" in said
    assert "> **نظر شما:**" in said
    tricky = clean({"type": "doc", "content": [
        {"type": "paragraph", "content": [{"type": "text", "text": "- a_b*c"}]}]}
    )  # fmt: skip
    assert to_markdown.write(tricky) == "\\- a\\_b\\*c\n"


def _write(document: dict[str, Any], old: str, new: str) -> None:
    for one in places(document):
        if one.text == old:
            one.node["content"] = [{"type": "text", "text": new}]
            return
    raise AssertionError(old)


def test_what_was_written_is_told_with_its_place(sample: dict[str, Any]) -> None:
    original = from_docx.read(SAMPLE).document
    assert changes.changes(original, sample) == []
    _write(sample, " ", "درست است.")
    _write(sample, "sorx", "zard")
    _write(sample, "درخت‌ها", "درختان")
    del sample["content"][3]
    found = changes.changes(original, clean(sample))
    assert [(one.kind, one.before.strip(), one.after) for one in found] == [
        ("text", "درخت‌ها", "درختان"),
        ("cell", "sorx", "zard"),
        ("answer", "", "درست است."),
    ]
    assert found[1].where == "باغِ کوچک › درختان › row 2, column 2 (سیب / رنگ)"
    said = changes.report(found, "متن")
    assert "1 answers written in the answer boxes" in said
    assert "- was: **sorx**\n- now: **zard**" in said


def test_a_new_row_a_removed_line_and_a_new_look(sample: dict[str, Any]) -> None:
    original = from_docx.read(SAMPLE).document
    table = sample["content"][4]
    table["content"].append(
        {"type": "tableRow", "content": [
            {"type": "tableCell", "content": [
                {"type": "paragraph", "content": [{"type": "text", "text": said}]}]}
            for said in ("انار", "سرخ")]}
    )  # fmt: skip
    sample["content"][1]["content"][0]["marks"] = [{"type": "underline"}]
    del sample["content"][2]
    found = changes.changes(original, clean(sample))
    assert [(one.kind, one.after) for one in found] == [
        ("look", "underlined: «درخت‌ها»"),
        ("removed", ""),
        ("added", "انار | سرخ"),
    ]


# -- the tools ---------------------------------------------------------------


@pytest.fixture
def url(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    made = f"sqlite:///{tmp_path / 'authored.sqlite'}"
    engine = create_engine(made)
    Base.metadata.create_all(engine)
    engine.dispose()
    monkeypatch.setenv("MURFULU_DATABASE_URL", made)
    return made


@pytest.fixture
def session(url: str) -> Iterator[Session]:
    engine = create_engine(url)
    with Session(engine, expire_on_commit=False) as open_session:
        yield open_session
    engine.dispose()


@pytest.fixture
def file(tmp_path: Path) -> str:
    path = tmp_path / "sample.docx"
    path.write_bytes(SAMPLE)
    return str(path)


def test_a_load_is_dry_unless_told(
    session: Session, file: str, capsys: pytest.CaptureFixture[str]
) -> None:
    tool = _tool("load_document")
    asked = [file, "--slug", "bagh", "--title", "باغ"]
    assert tool.main(asked) == 0
    assert "dry run" in capsys.readouterr().out
    assert store.documents(session) == []
    assert tool.main([*asked, "--apply"]) == 0
    assert "every paragraph, cell and answer box" in capsys.readouterr().out
    session.expire_all()
    assert store.by_slug(session, "bagh").title_fa == "باغ"
    assert tool.main([*asked, "--apply"]) == 0
    assert "says this already" in capsys.readouterr().out


def test_a_document_written_in_is_replaced_only_when_told(
    session: Session, file: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tool = _tool("load_document")
    tool.main([file, "--slug", "bagh", "--title", "باغ", "--apply"])
    row = store.by_slug(session, "bagh")
    written = from_docx.read(SAMPLE).document
    _write(written, " ", "پاسخ")
    store.save(
        session,
        row,
        author=tool.account(session),
        content=clean(written),
        base_id=store.head(session, row).id,
        window="window-one",
        step=1,
    )
    session.commit()
    newer = tmp_path / "newer.docx"
    newer.write_bytes(LISTS)
    asked = [str(newer), "--slug", "bagh", "--apply"]
    assert tool.main(asked) == 1
    assert "written in" in capsys.readouterr().err
    assert tool.main([*asked, "--replace-edited"]) == 0
    session.expire_all()
    kinds = [one.kind for one in store.versions(session, row)]
    assert kinds == ["import", "save", "import"]


def test_a_file_that_cannot_be_carried_whole_is_refused(
    session: Session, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    tool = _tool("load_document")
    path = tmp_path / "picture.docx"
    path.write_bytes(word("<w:p>" + _run("متن") + "<w:r><w:drawing/></w:r></w:p>"))
    asked = [str(path), "--slug", "a", "--title", "ب", "--apply"]
    assert tool.main(asked) == 1
    assert "picture" in capsys.readouterr().err
    assert tool.main([*asked, "--without"]) == 0
    path.write_bytes(b"not a file of Word's")
    assert tool.main(asked) == 1
    assert store.by_slug(session, "a")


def test_the_export_tool_writes_all_three(
    session: Session, file: str, tmp_path: Path, capsysbinary: Any
) -> None:
    _tool("load_document").main([file, "--slug", "bagh", "--title", "باغ", "--apply"])
    tool = _tool("export_document")
    capsysbinary.readouterr()
    assert tool.main(["bagh"]) == 0
    assert b"Nothing was changed." in capsysbinary.readouterr().out
    assert tool.main(["bagh", "--as", "md"]) == 0
    assert "باغِ کوچک".encode() in capsysbinary.readouterr().out
    out = tmp_path / "out.docx"
    assert tool.main(["bagh", "--as", "docx", "--out", str(out)]) == 0
    assert from_docx.read(out.read_bytes()).title == "باغ"
    assert tool.main([]) == 0
    assert b"as loaded" in capsysbinary.readouterr().out
    assert tool.main(["nist"]) == 1
