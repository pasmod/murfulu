"""Reading a text: the words as written, their readings, and the marks.

Every line here is written for the test; no corpus text (NOTICE).
"""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from elasticsearch import NotFoundError
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from murfulu.api import texts as route
from murfulu.api.app import app
from murfulu.behnevis.transcribe import Transcriber
from murfulu.corpus.wordtypes import tokenise
from murfulu.db.models import Base
from murfulu.search import texts

LINES = [
    "دلِ ما با رفتار تو آرام گرفت",
    "«سخن» کوتاه، بهتر از سخنِ دراز!",
    "خانهٔ ما می‌رود به سوي باغ",  # an Arabic ي, folded as the count folds it
    "این ‌ نیم‌فاصلهٔ تنها ‌ واژه نیست",
    "۱۲۳ عدد است و ABC هم",
]


@pytest.mark.parametrize("line", LINES)
def test_the_words_are_the_counted_words(line: str):
    """The screen's word is always the word whose count it shows."""
    assert [t.spelling for t in texts.tokens(line) if t.spelling] == tokenise(line)


def test_a_word_keeps_its_marks_and_its_punctuation():
    first, *_ = texts.tokens("دلِ ما")
    assert (first.fa, first.spelling) == ("دلِ", "دل")
    words = texts.tokens("«سخن» کوتاه، بهتر!")
    assert words[0] == texts.Token("«", None)
    assert (words[1].fa, words[1].after) == ("سخن", "»")
    assert (words[2].fa, words[2].after) == ("کوتاه", "،")
    assert words[-1].after == "!"


def test_a_number_or_a_latin_name_stands_on_its_own_with_its_spaces():
    """Not glued to the word before it: «سال ۱۲۳۴» stays two parts."""
    year = texts.tokens("سال ۱۲۳۴ خورشیدی")
    assert [(t.fa, t.spelling, t.after) for t in year] == [
        ("سال", "سال", ""),
        ("۱۲۳۴", None, ""),
        ("خورشیدی", "خورشیدی", ""),
    ]
    assert texts.tokens("ABC DEF و")[0] == texts.Token("ABC DEF", None)
    comma = texts.tokens("دل،  ۱۲ و")
    assert (comma[0].after, comma[1].fa) == ("،", "۱۲")


def test_the_hamza_of_the_ezafe_stays_on_the_word():
    [house, ours] = texts.tokens("خانهٔ ما")
    assert house.fa == "خانهٔ" and house.spelling == "خانه"
    assert ours.fa == "ما"


STORED: dict[str, Any] = {
    "document_id": "fixture:a:1",
    "author": "نویسنده",
    "work": "کتاب",
    "section": ["باب نخست"],
    "title": "عنوان",
    "corpus_version": "v17",
    "source_id": "fixture",
    "units": [
        {"kind": "note", "lines": [{"text": "یادداشت گردآورنده", "position": "note"}]},
        {
            "kind": "couplet",
            "lines": [
                {"text": "دلِ ما آرام", "position": "first"},
                {"text": "راه تازه", "position": "second"},
            ],
        },
        {"kind": "prose", "lines": [{"text": "نثر کوتاه. دل.", "position": "prose"}]},
    ],
}


def test_a_window_is_numbered_by_counted_units_and_a_note_is_not_split():
    units, spellings, total = texts.lay_out(STORED)
    assert total == 3
    assert [(u["index"], u["number"], u["kind"]) for u in units] == [
        (0, None, "note"),
        (1, 1, "couplet"),
        (2, 2, "prose"),
    ]
    assert units[0]["lines"] == [{"position": "note", "text": "یادداشت گردآورنده"}]
    assert "یادداشت" not in spellings
    assert {"دل", "ما", "آرام", "راه", "تازه", "نثر", "کوتاه"} == spellings


def test_a_window_keeps_the_numbers_of_the_whole_text():
    units, _, _ = texts.lay_out(STORED, start=2, limit=5)
    assert [(u["index"], u["number"]) for u in units] == [(2, 2)]


def test_a_text_stored_before_units_is_one_unit_per_line():
    units, _, total = texts.lay_out({"text_fa": "سطر یکم\nسطر دوم"})
    assert total == 2
    assert [u["kind"] for u in units] == ["line", "line"]


class _Client:
    """Stands in for Elasticsearch: answers ``get`` and ``search`` from lists."""

    def __init__(self, words: list[dict[str, Any]], document: dict[str, Any]) -> None:
        self.words = words
        self.document = document
        self.asked: list[dict[str, Any]] = []

    def get(self, index: str, id: str) -> dict[str, Any]:
        if id != self.document.get("document_id"):
            raise NotFoundError(404, "not found", {})  # type: ignore[arg-type]
        return {"_source": self.document}

    def search(self, **asked: Any) -> dict[str, Any]:
        self.asked.append(asked)
        if asked["index"] == "documents":
            return {
                "hits": {
                    "total": {"value": 1},
                    "hits": [{"_source": self.document}],
                }
            }
        wanted = set(asked["query"]["terms"]["spelling_fa"])
        hits = [{"_source": w} for w in self.words if w["spelling_fa"] in wanted]
        return {"hits": {"hits": hits}}


WORDS = [
    {"id": "دل:Del", "spelling_fa": "دل", "latin": "Del", "bank_groups": ["nam"]},
    {"id": "دل:dall", "spelling_fa": "دل", "latin": "dall", "bank_groups": []},
    {
        "id": "دل:Dal",
        "spelling_fa": "دل",
        "latin": "Dal",
        "total_count": 9,
        "doc_count": 4,
        "lexicon_snapshot_id": "lexicon-test",
    },
    # A spelling the bank does not read: counted, no reading.
    {"id": "راه:", "spelling_fa": "راه", "latin": None, "total_count": 3},
    # A spelling the bank reads one way only.
    {"id": "نثر:nasr", "spelling_fa": "نثر", "latin": "nasr"},
]


def test_every_reading_comes_back_in_alphabetical_order_and_none_is_proposed():
    found, snapshot = texts.look_up(
        _Client(WORDS, STORED),  # type: ignore[arg-type]
        ["دل", "راه", "تازه"],
        {"nam": "نام"},
    )
    assert [one["latin"] for one in found["دل"]["readings"]] == ["Dal", "dall", "Del"]
    assert "proposed" not in str(found)
    assert found["دل"]["readings"][2]["groups"] == ["نام"]
    assert (found["دل"]["total_count"], found["دل"]["doc_count"]) == (9, 4)
    assert snapshot == "lexicon-test"


def test_a_spelling_without_a_reading_comes_back_empty_never_guessed():
    found, _ = texts.look_up(
        _Client(WORDS, STORED),  # type: ignore[arg-type]
        ["راه", "تازه"],
        {},
    )
    assert found["راه"]["readings"] == [] and found["راه"]["total_count"] == 3
    assert found["تازه"] == {
        "readings": [],
        "total_count": None,
        "doc_count": None,
        "function_word": None,
    }


def test_a_heading_search_needs_every_word_and_keeps_the_source_order():
    client = _Client(WORDS, STORED)
    found = texts.find(client, "نویسنده، کتاب")  # type: ignore[arg-type]
    query = client.asked[0]
    assert query["query"]["match"]["heading"] == {
        "query": "نویسنده کتاب",
        "operator": "and",
    }
    assert query["sort"][1] == {
        "order": {"order": "asc", "missing": "_last", "unmapped_type": "integer"}
    }
    assert found["texts"][0]["section"] == ["باب نخست"]
    assert found["corpus_version"] == "v17"


# -- over HTTP -----------------------------------------------------------------


@pytest.fixture
def http(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    url = f"sqlite:///{tmp_path / 'authored.sqlite'}"
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    engine.dispose()
    monkeypatch.setenv("MURFULU_DATABASE_URL", url)
    monkeypatch.setattr(route, "connect", lambda: _Client(WORDS, STORED))
    yield TestClient(app)


def test_a_text_is_served_with_its_place_and_its_words(http: TestClient):
    answer = http.get("/texts/fixture:a:1")
    assert answer.status_code == 200, answer.text
    body = answer.json()
    assert (body["work"], body["section"], body["corpus_version"]) == (
        "کتاب",
        ["باب نخست"],
        "v17",
    )
    assert body["units"][1]["lines"][0]["words"][0] == {"fa": "دلِ", "s": "دل"}
    assert len(body["words"]["دل"]["readings"]) == 3


def test_a_word_read_one_way_is_served_with_its_vowels_and_stays_plain(
    http: TestClient,
):
    """Marks for display only, and only where one reading is shown (2026-11-21)."""
    body = http.get("/texts/fixture:a:1").json()
    prose = body["units"][2]["lines"][0]["words"]
    assert prose[0] == {"fa": "نثر", "s": "نثر", "fa_marked": "نَثر"}
    # Several readings: marking one would choose it. No reading: nothing to
    # mark from. Either way the word stays as written.
    first, second = (line["words"] for line in body["units"][1]["lines"])
    assert first[0] == {"fa": "دلِ", "s": "دل"}
    assert second[0] == {"fa": "راه", "s": "راه"}
    # The spelling stays the key of the readings.
    assert "نثر" in body["words"] and "نَثر" not in body["words"]


def test_a_word_written_with_its_own_marks_keeps_them():
    from murfulu.behnevis.vowels import vocalise_written

    # A mark inside the word is the source's: never replaced, never added to.
    assert vocalise_written("مَرد", "mord") == "مَرد"
    # The ezafe's kasra or hamza after the last letter stays where it was.
    assert vocalise_written("دلِ", "Del") == "دِلِ"
    assert vocalise_written("مرد", "mard") == "مَرد"
    # Nothing to add: the word as written, the very same string.
    assert vocalise_written("آرام", "ārām") == "آرام"


def test_an_unknown_text_is_a_404(http: TestClient):
    assert http.get("/texts/fixture:a:2").status_code == 404


def test_a_text_is_found_by_its_heading(http: TestClient):
    body = http.get("/texts", params={"q": "عنوان"}).json()
    assert body["total"] == 1 and body["texts"][0]["document_id"] == "fixture:a:1"


def test_a_reading_marked_wrong_is_listed_for_review(http: TestClient):
    """Through the feedback store, owned by karbon, read back here."""
    mark = {
        "category": "linguistic",
        "target_type": "lexicon_entry",
        "target_id": "دل:dall",
        "verdict": "wrong",
        "note": None,
        "context": {
            "screen": "texts",
            "spelling_fa": "دل",
            "latin": "dall",
            "written": "دلِ",
            "document_id": "fixture:a:1",
            "unit": 1,
            "heading": "نویسنده · کتاب · عنوان",
        },
        "corpus_version": "v17",
    }
    written = http.post("/feedback", json=mark)
    assert written.status_code == 201, written.text
    assert written.json()["owner"] == "karbon"
    # Feedback that is not a wrong reading stays off the list.
    http.post(
        "/feedback",
        json={**mark, "target_type": "derivation", "target_id": "Dalbar:nam"},
    )

    listed = http.get("/texts/marked").json()
    assert listed["returned"] == 1 and listed["total"] == 1
    [row] = listed["marked"]
    assert (row["spelling_fa"], row["latin"], row["document_id"], row["unit"]) == (
        "دل",
        "dall",
        "fixture:a:1",
        1,
    )


def test_the_marks_are_paged_and_can_be_asked_for_one_spelling(http: TestClient):
    """No mark falls off the list, and an old one still shows in its panel."""

    def mark(target: str) -> None:
        spelling, _, latin = target.partition(":")
        http.post(
            "/feedback",
            json={
                "category": "linguistic",
                "target_type": "lexicon_entry",
                "target_id": target,
                "verdict": "wrong",
                "context": {"spelling_fa": spelling, "latin": latin},
            },
        )

    for target in ["دل:Dol", "دلبر:Delbar", "د_ل:x", "ما:mā"]:
        mark(target)
    page = http.get("/texts/marked", params={"limit": 2, "offset": 2}).json()
    assert (page["total"], page["returned"]) == (4, 2)
    assert [row["latin"] for row in page["marked"]] == ["Delbar", "Dol"]
    # Only دل's own readings: not دلبر, and an underscore is a letter here.
    one = http.get("/texts/marked", params={"spelling": "دل"}).json()
    assert [row["target_id"] for row in one["marked"]] == ["دل:Dol"]
    odd = http.get("/texts/marked", params={"spelling": "د_ل"}).json()
    assert [row["target_id"] for row in odd["marked"]] == ["د_ل:x"]


# -- the automatic Behnevis on the screen (direction A, 2026-11-14) ------------


def _toy_transcriber() -> Transcriber:
    from murfulu.behnevis.choice import Answered, ChoiceModel
    from murfulu.behnevis.letters import LetterModel
    from murfulu.behnevis.transcribe import bank_from

    pairs = [
        ("دل", "Dal"),
        ("دل", "Del"),
        ("دست", "Dast"),
        ("کار", "Kār"),
        ("آرام", "ārām"),
    ]
    return Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        choice=ChoiceModel.train([Answered("دل", "Del")] * 30),
        functions={"ما": ("mā",)},
        covered={"دل": (30, 0)},  # marked often, and always one of its readings
    )


def test_each_word_gets_one_reading_and_a_level():
    from murfulu.behnevis import serve

    units, _, _ = texts.lay_out(STORED)
    serve.annotate(units, _toy_transcriber())
    first = units[1]["lines"][0]["words"]  # «دلِ ما آرام»
    del_, ma, aram = (w["auto"] for w in first)
    assert (del_["latin"], del_["level"]) == ("Del", "sure")
    assert ma["latin"] == "mā" and ma["level"] == "sure"
    assert [c[0] for c in del_["candidates"]] == ["Del", "Dal"]
    assert aram["source"] == "bank"
    assert serve.level(0.95) == "sure" and serve.level(0.8) == "mid"
    assert serve.level(0.2) == "unsure"
    assert "auto" not in str(units[0])  # the note: never split, never read


def test_a_text_carries_its_levels_when_the_model_is_on(
    http: TestClient, monkeypatch: pytest.MonkeyPatch
):
    from murfulu.behnevis import serve

    off = http.get("/texts/fixture:a:1").json()
    assert off["behnevis"] is None
    assert "auto" not in str(off["units"])

    monkeypatch.setattr(serve, "loaded", _toy_transcriber)
    on = http.get("/texts/fixture:a:1").json()
    # The fixture's text has no known metre: none is named, none weighs.
    assert on["behnevis"] == {"sure": serve.SURE, "mid": serve.MID, "metre": None}
    assert on["units"][1]["lines"][0]["words"][0]["auto"]["latin"] == "Del"
    # The model's one reading puts its vowels on the word as written, the
    # ezafe's kasra kept; the word itself stays plain (2026-11-21).
    del_, ma, aram = on["units"][1]["lines"][0]["words"]
    assert (del_["fa"], del_["auto"]["fa_marked"]) == ("دلِ", "دِلِ")
    assert "fa_marked" not in ma["auto"] and "fa_marked" not in aram["auto"]
    # The readings a pick of which the model learns: the bank's, here.
    auto = on["units"][1]["lines"][0]["words"][0]["auto"]
    assert sorted(auto["known"]) == ["Dal", "Del"]


def test_the_second_reading_page_needs_the_model_and_sorts_its_differences(
    http: TestClient, monkeypatch: pytest.MonkeyPatch
):
    from murfulu.behnevis import serve

    monkeypatch.setattr(serve, "loaded", lambda: None)
    assert http.get("/texts/second-reading").status_code == 503
    monkeypatch.setattr(serve, "loaded", _toy_transcriber)
    body = http.get("/texts/second-reading").json()
    assert len(body["pages"]) == 10
    assert body["totals"]["words"] > 1500
    kinds = {kind["key"] for kind in body["kinds"]}
    paragraph = body["pages"][0]["paragraphs"][0]
    assert {"fa", "ai", "ours", "ai_tokens", "ours_tokens"} <= set(paragraph)
    first = body["pages"][0]["paragraphs"]
    assert {d["kind"] for p in first for d in p["differences"]} <= kinds


def test_a_proposed_reading_is_listed_apart_from_the_marks(http: TestClient):
    proposal = {
        "category": "linguistic",
        "target_type": "lexicon_entry",
        "target_id": "آرد:ārad",
        "verdict": "good",
        "note": None,
        "context": {
            "screen": "texts",
            "kind": "reading_here",
            "spelling_fa": "آرد",
            "latin": "ārad",
            "in_bank": False,
            "model_latin": "Ārd",
            "model_confidence": 0.06,
            "written": "آرد",
            "document_id": "fixture:a:1",
            "unit": 1,
            "line": 0,
            "word": 2,
            "before": "از",
            "after": None,
            "heading": "نویسنده · کتاب · عنوان",
        },
        "corpus_version": "v17",
    }
    elsewhere = {
        **proposal,
        "context": {**proposal["context"], "document_id": "fixture:b:1"},
    }
    assert http.post("/feedback", json=elsewhere).status_code == 201
    written = http.post("/feedback", json=proposal)
    assert written.status_code == 201, written.text
    assert written.json()["owner"] == "karbon"
    assert http.get("/texts/marked").json()["total"] == 0
    assert http.get("/texts/marked", params={"kind": "proposed"}).json()["total"] == 2
    # The reading screen asks for what was saved in the text it shows.
    [row] = http.get(
        "/texts/marked", params={"kind": "proposed", "document_id": "fixture:a:1"}
    ).json()["marked"]
    assert (row["latin"], row["in_bank"], row["model_latin"]) == ("ārad", False, "Ārd")
    assert (row["unit"], row["line"], row["word"]) == (1, 0, 2)
    assert (row["before"], row["after"]) == ("از", None)
    # The proposed reading's vowels, beside the plain spelling and word.
    assert (row["spelling_fa"], row["spelling_fa_marked"]) == ("آرد", "آرَد")
    assert (row["written"], row["written_marked"]) == ("آرد", "آرَد")
    # … and only for the units of the window it shows.
    window = {"kind": "proposed", "document_id": "fixture:a:1"}
    assert (
        http.get(
            "/texts/marked", params={**window, "unit_from": 0, "unit_to": 1}
        ).json()["total"]
        == 1
    )
    assert (
        http.get(
            "/texts/marked", params={**window, "unit_from": 2, "unit_to": 9}
        ).json()["total"]
        == 0
    )
    assert http.get("/texts/marked", params={"kind": "other"}).status_code == 422


def test_the_proposals_export_as_one_list_for_karbon():
    import importlib.util
    from types import SimpleNamespace

    spec = importlib.util.spec_from_file_location(
        "export_reading_proposals",
        Path(__file__).resolve().parents[1] / "tools" / "export_reading_proposals.py",
    )
    tool = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(tool)  # type: ignore[union-attr]
    context = {
        "screen": "texts",
        "kind": "reading_here",
        "spelling_fa": "آرد",
        "latin": "ārad",
        "in_bank": False,
        "model_latin": "Ārd",
        "heading": "حافظ · غزل ۳",
        "written": "آرد",
    }
    rows = [SimpleNamespace(context=context, target_id="آرد:ārad")] * 2 + [
        SimpleNamespace(context={**context, "kind": "other"}, target_id="x:y")
    ]
    text = tool.report(tool.gather(rows))
    assert "| آرد | ārad | 2 | Ārd |" in text
    assert "x:y" not in text and "| x |" not in text
    # a pick of a reading the bank has is the model's, not karbon's
    picked = SimpleNamespace(
        context={**context, "latin": "Ārd", "in_bank": True, "before": "دست"},
        target_id="آرد:Ārd",
    )
    assert "Ārd | 1" not in tool.report(tool.gather([picked]))
    # the current bank decides over the saved flag: ārad added since is no gap
    added = tool.report(tool.gather(rows, lambda spelling, latin: latin == "ārad"))
    assert "ārad" not in added
    [one] = tool.picks([picked])
    assert (one["latin"], one["in_bank"], one["before"]) == ("Ārd", True, "دست")


def test_the_export_counts_a_function_words_own_reading_as_held(
    lexicon_snapshot: Path, monkeypatch: pytest.MonkeyPatch
):
    """و picked as *o* is learned by the model; karbon is not asked for it."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "export_reading_proposals",
        Path(__file__).resolve().parents[1] / "tools" / "export_reading_proposals.py",
    )
    tool = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(tool)  # type: ignore[union-attr]
    monkeypatch.setenv("MURFULU_LEXICON_PATH", str(lexicon_snapshot))
    held = tool.current_bank()
    assert held is not None
    assert held("و", "o") and held("و", "va") and held("به", "be")
    assert not held("و", "vo")


def test_only_the_newest_save_for_a_place_is_exported():
    """A reader who saves again at the same word changed their mind."""
    import importlib.util
    from types import SimpleNamespace

    spec = importlib.util.spec_from_file_location(
        "export_reading_proposals",
        Path(__file__).resolve().parents[1] / "tools" / "export_reading_proposals.py",
    )
    tool = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
    spec.loader.exec_module(tool)  # type: ignore[union-attr]
    here = {
        "screen": "texts",
        "kind": "reading_here",
        "spelling_fa": "دل",
        "document_id": "fixture:a:1",
        "unit": 0,
        "line": 0,
        "word": 1,
        "in_bank": True,
    }
    rows = [
        SimpleNamespace(context={**here, "latin": "Dal"}, target_id="دل:Dal"),
        SimpleNamespace(
            context={**here, "word": 3, "latin": "Dal"}, target_id="دل:Dal"
        ),
        SimpleNamespace(context={**here, "latin": "Del"}, target_id="دل:Del"),
        SimpleNamespace(context={"kind": "reading_here"}, target_id="x:y"),
    ]
    kept = tool.latest(rows)
    assert [(r.context.get("word"), r.context.get("latin")) for r in kept] == [
        (3, "Dal"),
        (1, "Del"),
        (None, None),
    ]
    assert [p["latin"] for p in tool.picks(kept)] == ["Dal", "Del"]
    # A save from before positions were sent cannot say which of two like
    # words it was for: a positioned save never replaces it.
    legacy = {k: v for k, v in here.items() if k not in ("line", "word")}
    corrected = [
        SimpleNamespace(context={**legacy, "latin": "Dal"}, target_id="دل:Dal"),
        SimpleNamespace(context={**here, "latin": "Del"}, target_id="دل:Del"),
        SimpleNamespace(context={**legacy, "latin": "Dil"}, target_id="دل:Dil"),
    ]
    assert [r.context["latin"] for r in tool.latest(corrected)] == ["Del", "Dil"]
    # Another word under the same coordinates is not a correction.
    moved = [
        SimpleNamespace(context={**here, "latin": "Dal"}, target_id="دل:Dal"),
        SimpleNamespace(
            context={**here, "spelling_fa": "گل", "latin": "Gol"}, target_id="گل:Gol"
        ),
    ]
    assert [r.context["latin"] for r in tool.latest(moved)] == ["Dal", "Gol"]
    # An old save whose context two places share stays: it is not clear which.
    twice = [
        SimpleNamespace(context={**legacy, "latin": "Dal"}, target_id="دل:Dal"),
        SimpleNamespace(context={**here, "latin": "Del"}, target_id="دل:Del"),
        SimpleNamespace(
            context={**here, "line": 1, "latin": "Del"}, target_id="دل:Del"
        ),
    ]
    assert len(tool.latest(twice)) == 3


# -- the poem's metre on the screen (2026-11-21) --------------------------------


def _verse(*words: str) -> list[dict[str, Any]]:
    return [
        {"kind": "couplet", "lines": [{"words": [{"fa": w, "s": w} for w in words]}]}
    ]


def _metre_transcriber() -> Transcriber:
    from murfulu.behnevis.choice import Answered, ChoiceModel
    from murfulu.behnevis.letters import LetterModel
    from murfulu.behnevis.transcribe import bank_from

    pairs = [("بود", "Bud"), ("بود", "bovad"), ("دل", "Del")]
    return Transcriber(
        bank=bank_from(pairs),
        letters=LetterModel.train(pairs),
        # The marked corpus prefers bovad; the line, read in فعل (U-), holds Bud.
        choice=ChoiceModel.train([Answered("بود", "bovad")] * 30),
        functions={"که": ("ke",)},
        covered={"بود": (30, 0)},
    )


def test_the_metre_moves_a_verse_half_to_the_reading_it_holds():
    from murfulu.behnevis import serve

    plain = _verse("که", "بود")
    serve.annotate(plain, _metre_transcriber())
    assert plain[0]["lines"][0]["words"][1]["auto"]["latin"] == "bovad"

    weighed = _verse("که", "بود")
    serve.annotate(weighed, _metre_transcriber(), "فعل")
    auto = weighed[0]["lines"][0]["words"][1]["auto"]
    assert auto["latin"] == "Bud"
    assert auto["level"] == serve.level(auto["confidence"])

    # Prose is not weighed, whatever the text's metre.
    prose = _verse("که", "بود")
    prose[0]["kind"] = "prose"
    serve.annotate(prose, _metre_transcriber(), "فعل")
    assert prose[0]["lines"][0]["words"][1]["auto"]["latin"] == "bovad"


def test_a_reading_without_a_number_still_shows_none_after_the_metre():
    from murfulu.behnevis import serve
    from murfulu.behnevis.metre import Metre

    before = [
        serve.Word("که", "که", "ke", 0.9, "function", (("ke", 0.9),)),
        serve.Word(
            "بود", "بود", "Bud", 0.4, "inflected", (("Bud", 0.4), ("bovad", None))
        ),
    ]
    after = serve._weighed(Metre(), before, frozenset({"UU-"}))
    assert after[1].latin == "bovad"
    assert dict(after[1].candidates)["bovad"] is None
    assert dict(after[1].candidates)["Bud"] is not None


def test_the_metre_labels_sit_beside_the_model_and_can_be_switched_off(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    import json

    from murfulu.behnevis import serve

    model = tmp_path / "behnevis-v99.json"
    model.write_text("{}", encoding="utf-8")
    monkeypatch.setenv(serve.PATH_VARIABLE, str(model))
    assert serve.metre_path() is None  # no labels: no metre
    assert serve.metre_of("ganjoor:hafez:2132") is None

    table = tmp_path / "behnevis-metre-v99.json"
    table.write_text(
        json.dumps(
            {"labels": ["مفاعیلن مفاعیلن مفاعیلن مفاعیلن"], "documents": {"a:b:1": 0}}
        ),
        encoding="utf-8",
    )
    assert serve.metre_path() == table
    assert serve.metre_of("a:b:1") == "مفاعیلن مفاعیلن مفاعیلن مفاعیلن"
    assert serve.metre_of("a:b:2") is None

    monkeypatch.setenv(serve.METRE_VARIABLE, "off")
    assert serve.metre_path() is None
    assert serve.metre_of("a:b:1") is None


@pytest.mark.parametrize(
    "broken",
    [
        "{not json",
        '{"labels": ["x"]}',  # no documents
        '{"labels": ["x"], "documents": {"a:b:1": 7}}',  # no such label
        '{"labels": [3], "documents": {"a:b:1": 0}}',  # a label not text
        "[]",
    ],
)
def test_a_labels_file_that_cannot_be_read_turns_the_metre_off(
    broken: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    from murfulu.behnevis import serve

    model = tmp_path / "behnevis-v98.json"
    model.write_text("{}", encoding="utf-8")
    (tmp_path / "behnevis-metre-v98.json").write_text(broken, encoding="utf-8")
    monkeypatch.setenv(serve.PATH_VARIABLE, str(model))
    assert serve.metre_of("a:b:1") is None
