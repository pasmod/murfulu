"""The routes say when word formation leaves a word alone, and why.

The linguist's ruling of 2026-12-12: word formation does not deal with Arabic
words at all. A word the data marks Arabic (rules/arabic_words.yaml) or files
as a loanword builds nothing, is not taken apart and is not offered as a
partner; each route names the reason, so a screen says "this word is Arabic"
rather than "no rule fits it".
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from murfulu.api import bank as bank_api
from murfulu.api.app import app

from .conftest import FIELDS, SCHEMA


def _row(row_id: int, spelling: str, latin: str, pos: str) -> tuple:
    return (
        row_id, spelling, spelling, spelling, latin,
        None, None, None, None, 1.0, 0, None, None, pos, None, None,
    )  # fmt: skip


ROWS = [
    _row(1, "دل", "Del", "اسم ذات"),
    _row(2, "سرحد", "Sarhad", "اسم ذات"),
    _row(3, "دلار", "dolār", "وام‌واژه"),
    _row(4, "جهالت", "Jahālat", "اسم معنی"),
]
GROUPS = {1: "نام", 2: "نام", 3: "وام‌واژه", 4: "کارنام"}


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    # A name no overrides table lists, so the shipped table stays out of it.
    path = tmp_path / "lexicon-20991229.sqlite"
    connection = sqlite3.connect(path)
    connection.execute(SCHEMA)
    connection.executemany(
        f"INSERT INTO infinitives ({FIELDS}) VALUES ({', '.join('?' * 16)})", ROWS
    )
    # Dehkhoda's own tag at the head of the definition: from Arabic.
    connection.execute(
        "UPDATE infinitives SET definition_preview = '(از ع، مص) جهل.' WHERE id = 4"
    )
    connection.execute("CREATE TABLE bank_group (word_id INTEGER, bank_group TEXT)")
    connection.executemany("INSERT INTO bank_group VALUES (?, ?)", GROUPS.items())
    connection.execute("CREATE TABLE bank_labels (key TEXT PRIMARY KEY, label_fa TEXT)")
    connection.commit()
    connection.close()
    monkeypatch.setenv("MURFULU_LEXICON_PATH", str(path))
    bank_api._shelf.cache_clear()
    yield TestClient(app)
    bank_api._shelf.cache_clear()


@pytest.mark.parametrize(
    ("word", "reason"),
    [("سرحد", "arabic"), ("جهالت", "arabic"), ("دلار", "loanword"), ("دل", None)],
)
def test_the_build_route_names_why_a_word_builds_nothing(
    client: TestClient, word: str, reason: str | None
) -> None:
    answer = client.get("/generate", params={"word": word})
    assert answer.status_code == 200, answer.text
    (reading,) = answer.json()["readings"]
    assert reading["left_alone"] == reason
    if reason:
        assert reading["count"] == 0


@pytest.mark.parametrize("word", ["سرحد", "Sarhad"])
def test_an_arabic_word_is_not_taken_apart_and_the_answer_says_why(
    client: TestClient, word: str
) -> None:
    answer = client.get("/explain", params={"word": word})
    assert answer.status_code == 200, answer.text
    body = answer.json()
    assert body["analysed_as"] == []
    assert body["accounts"] == []
    assert body["left_alone"] == [
        {"latin": "Sarhad", "spelling_fa": "سرحد", "bank_groups": ["نام"],
         "reason": "arabic"}
    ]  # fmt: skip


def test_a_loanword_is_not_taken_apart_either(client: TestClient) -> None:
    body = client.get("/explain", params={"word": "دلار"}).json()
    assert body["analysed_as"] == []
    assert [one["reason"] for one in body["left_alone"]] == ["loanword"]


def test_a_persian_word_is_taken_apart_as_before(client: TestClient) -> None:
    for word in ("دل", "Del"):
        body = client.get("/explain", params={"word": word}).json()
        assert body["analysed_as"] == ["Del"]
        assert body["left_alone"] == []


def test_a_latin_form_the_bank_does_not_hold_is_taken_apart_as_before(
    client: TestClient,
) -> None:
    # The letters alone do not say which word was meant; nothing is declined.
    body = client.get("/explain", params={"word": "hadd"}).json()
    assert body["analysed_as"] == ["hadd"]
    assert body["left_alone"] == []


def test_the_bank_page_says_why_a_word_is_out(client: TestClient) -> None:
    words = {one["spelling_fa"]: one for one in client.get("/bank").json()["words"]}
    assert words["سرحد"]["left_alone"] == "arabic"
    assert words["سرحد"]["in_word_formation"] is False
    assert words["دلار"]["left_alone"] == "loanword"
    assert words["دل"]["left_alone"] is None
    assert words["دل"]["in_word_formation"] is True


def test_the_compound_route_names_why_a_word_joins_nothing(client: TestClient) -> None:
    answer = client.get("/compound", params={"word": "سرحد"})
    assert answer.status_code == 200, answer.text
    (reading,) = answer.json()["readings"]
    assert reading["left_alone"] == "arabic"


def test_behnevis_still_reads_an_arabic_word(
    client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Behnevis handles Arabic words: loaded the way the reading screen loads
    # it, from this lexicon, the marked words are read from the bank.
    from murfulu.behnevis import serve
    from murfulu.behnevis.choice import ChoiceModel
    from murfulu.behnevis.letters import LetterModel
    from murfulu.behnevis.transcribe import BANK, Transcriber, bank_from

    pairs = [("دل", "Del"), ("دار", "Dār")]
    model = tmp_path / "behnevis-v0.json"
    Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train([]),
    ).save(model, {"corpus_version": "test"})
    monkeypatch.setenv(serve.PATH_VARIABLE, str(model))

    transcriber = serve.loaded()
    assert transcriber is not None
    read = transcriber.line("سرحد جهالت")
    assert [(one.latin, one.source) for one in read] == [
        ("Sarhad", BANK),
        ("Jahālat", BANK),
    ]


def test_behnevis_never_asks_the_word_formation_gate() -> None:
    # The one gate is murfulu.lexicon.bank; Behnevis must not import it, nor
    # anything that goes through it, or an Arabic word would vanish there too.
    import murfulu.behnevis

    gate = (
        "murfulu.lexicon.bank",
        "murfulu.lexicon.arabic",
        "murfulu.generation",
        "murfulu.compounding",
        "murfulu.analysis",
        "from murfulu.lexicon import bank",
        "from murfulu.lexicon import arabic",
        "from murfulu import analysis",
        "from murfulu import compounding",
        "from murfulu import generation",
    )
    package = Path(murfulu.behnevis.__file__).parent
    for source in sorted(package.glob("*.py")):
        text = source.read_text(encoding="utf-8")
        assert not [one for one in gate if one in text], source.name
