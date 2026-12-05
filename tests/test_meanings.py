"""Meaning sentences: our drafts, the linguist's decisions, and what is shown.

His answers of 2026-12-05: a sentence belongs to a rule and a rule may have
several (L10); we draft, he accepts, corrects or sets each aside, and **only
what he accepted reaches a reader** (L10b). What is asserted here is mostly
what must never happen: a draft shown before he accepted it, a decided
sentence reworded under him, a decision lost, a placeholder that reaches a
reader raw.
"""

from __future__ import annotations

import importlib.util
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest
import yaml
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from murfulu.api import meanings as route
from murfulu.api.app import app
from murfulu.db import meanings as store
from murfulu.db.models import Base, User
from murfulu.rules.pack import loaded

ROOT = Path(__file__).resolve().parent.parent

DAN = "ظرف یا جایی که {پایه} را در آن نگه می‌دارند"


def _tool() -> ModuleType:
    name = "load_meaning_sentences"
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


tool = _tool()


@pytest.fixture
def url(tmp_path: Path) -> str:
    return f"sqlite:///{tmp_path / 'authored.sqlite'}"


@pytest.fixture
def session(url: str) -> Iterator[Session]:
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def author(session: Session) -> User:
    made = User(username="site", display_name="site")
    session.add(made)
    session.flush()
    return made


# -- the store ---------------------------------------------------------------


def test_a_draft_is_not_shown(session: Session) -> None:
    store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    assert store.accepted_by_rule(session) == {}


def test_accepting_shows_the_draft_as_it_stands(session: Session, author: User) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.decide(session, author=author, sentence=row, action="accept")
    assert row.state == "accepted"
    assert store.accepted_by_rule(session) == {"N-048": (DAN,)}


def test_a_correction_shows_his_words_and_keeps_our_draft(
    session: Session, author: User
) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.decide(
        session,
        author=author,
        sentence=row,
        action="correct",
        text_fa="  ظرفِ   {پایه} ",
        note_fa="کوتاه‌تر",
    )
    assert store.accepted_by_rule(session) == {"N-048": ("ظرفِ {پایه}",)}
    assert row.draft_fa == DAN
    (decision,) = store.decisions_on(session, row)
    assert decision.draft_fa == DAN
    assert decision.note_fa == "کوتاه‌تر"


def test_setting_aside_shows_nothing(session: Session, author: User) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.decide(session, author=author, sentence=row, action="accept")
    store.decide(session, author=author, sentence=row, action="reject")
    assert row.state == "rejected"
    assert row.text_fa is None
    assert store.accepted_by_rule(session) == {}


def test_he_may_change_his_mind_and_both_decisions_stay(
    session: Session, author: User
) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.decide(session, author=author, sentence=row, action="reject")
    store.decide(session, author=author, sentence=row, action="accept")
    assert [d.action for d in store.decisions_on(session, row)] == [
        "reject",
        "accept",
    ]
    assert row.state == "accepted"


def test_several_meanings_of_one_rule_come_in_the_files_order(
    session: Session, author: User
) -> None:
    later = store.add(
        session, rule_id="N-068", sense="time", draft_fa="هنگام {پایه}", position=1
    )
    first = store.add(
        session, rule_id="N-068", sense="place", draft_fa="جای {پایه}", position=0
    )
    for row in (later, first):
        store.decide(session, author=author, sentence=row, action="accept")
    assert store.accepted_by_rule(session) == {"N-068": ("جای {پایه}", "هنگام {پایه}")}


@pytest.mark.parametrize(
    "text",
    ["", "   ", "جای {ریشه}", "{base} جای", "ظرف {پایه", "ظرف {{پایه}}", "ظرف }"],
)
def test_a_correction_nobody_could_fill_in_is_refused(
    session: Session, author: User, text: str
) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    with pytest.raises(store.MeaningRefusedError):
        store.decide(
            session, author=author, sentence=row, action="correct", text_fa=text
        )
    assert row.state == "draft"


def test_a_decision_on_a_draft_reworded_since_it_was_read_is_refused(
    session: Session, author: User
) -> None:
    """He decides on the wording he saw, never on one the loader put after."""
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.reword(session, row, draft_fa="ظرف {پایه}")
    with pytest.raises(store.DraftChangedError):
        store.decide(
            session, author=author, sentence=row, action="accept", seen_draft_fa=DAN
        )
    assert row.state == "draft"
    store.decide(
        session,
        author=author,
        sentence=row,
        action="accept",
        seen_draft_fa="ظرف {پایه}",
    )
    assert store.accepted_by_rule(session) == {"N-048": ("ظرف {پایه}",)}


def test_an_unknown_action_is_refused(session: Session, author: User) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    with pytest.raises(store.MeaningRefusedError):
        store.decide(session, author=author, sentence=row, action="maybe")


def test_a_withdrawn_draft_cannot_be_decided(session: Session, author: User) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    assert store.withdraw(session, row)
    with pytest.raises(store.MeaningRefusedError):
        store.decide(session, author=author, sentence=row, action="accept")


def test_a_decided_sentence_is_not_reworded(session: Session, author: User) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.decide(session, author=author, sentence=row, action="accept")
    with pytest.raises(store.MeaningRefusedError):
        store.reword(session, row, draft_fa="چیزی دیگر")
    assert not store.withdraw(session, row)


def test_rewording_keeps_the_earlier_draft(session: Session) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    assert store.reword(session, row, draft_fa="ظرف {پایه}")
    assert not store.reword(session, row, draft_fa="ظرف {پایه}")
    assert row.context["reworded"][0]["draft_fa"] == DAN


def test_an_unreachable_store_shows_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """A word is still built; it only says nothing about its meaning."""
    monkeypatch.delenv("MURFULU_DATABASE_URL", raising=False)
    assert store.load_accepted() == {}


# -- the loader --------------------------------------------------------------


@pytest.fixture
def drafts() -> dict:
    return tool.read()


def test_the_file_drafts_every_rule_that_builds_a_word(drafts: dict) -> None:
    """L10b: about 220 drafts, so he can decide each in one sitting."""
    pack = loaded()
    words = {
        rule.id
        for rule in pack.rules
        if rule.active and rule.kind != "stem" and rule.id[:2] in ("V-", "N-")
    }
    drafted = {one["rule"] for one in drafts["sentences"]}
    assert words <= drafted
    assert 200 <= len(drafts["sentences"]) <= 240


def test_a_dry_run_writes_nothing(session: Session, drafts: dict) -> None:
    plan = tool.load(session, drafts)
    assert plan.added == len(drafts["sentences"])
    session.rollback()
    assert store.sentences(session) == []


def test_loading_twice_changes_nothing(session: Session, drafts: dict) -> None:
    tool.load(session, drafts)
    again = tool.load(session, drafts)
    assert (again.added, again.reworded, again.withdrawn) == (0, 0, 0)
    assert again.unchanged == len(drafts["sentences"])


def test_a_decided_sentence_survives_a_reload(
    session: Session, author: User, drafts: dict
) -> None:
    tool.load(session, drafts)
    first = drafts["sentences"][0]
    row = store.find(session, first["rule"], first["sense"])
    assert row is not None
    store.decide(session, author=author, sentence=row, action="reject")
    changed = {
        "sentences": [{**first, "draft_fa": "جمله‌ای دیگر"}, *drafts["sentences"][1:]]
    }
    plan = tool.load(session, changed)
    assert plan.kept == 1
    assert plan.reworded == 0
    assert row.draft_fa == first["draft_fa"].strip()
    assert row.state == "rejected"


def test_a_draft_dropped_from_the_file_is_withdrawn_not_deleted(
    session: Session, drafts: dict
) -> None:
    tool.load(session, drafts)
    plan = tool.load(session, {"sentences": drafts["sentences"][1:]})
    assert plan.withdrawn == 1
    first = drafts["sentences"][0]
    row = store.find(session, first["rule"], first["sense"])
    assert row is not None
    assert row.state == "withdrawn"
    back = tool.load(session, drafts)
    assert back.reworded == 1
    assert row.state == "draft"


@pytest.mark.parametrize(
    ("entry", "says"),
    [
        ({"rule": "N-999", "sense": "x", "draft_fa": "جا"}, "not a rule"),
        ({"rule": "N-048", "sense": "x", "draft_fa": " "}, "no draft"),
        ({"rule": "N-048", "sense": "x", "draft_fa": "جای {ریشه}"}, "unknown"),
    ],
)
def test_a_bad_draft_is_refused_before_anything_is_written(
    tmp_path: Path, entry: dict, says: str
) -> None:
    path = tmp_path / "drafts.yaml"
    path.write_text(yaml.safe_dump({"sentences": [entry]}, allow_unicode=True))
    with pytest.raises(ValueError, match=says):
        tool.read(path)


def test_a_meaning_drafted_twice_is_refused(tmp_path: Path) -> None:
    one = {"rule": "N-048", "sense": "vessel", "draft_fa": DAN}
    path = tmp_path / "drafts.yaml"
    path.write_text(yaml.safe_dump({"sentences": [one, one]}, allow_unicode=True))
    with pytest.raises(ValueError, match="twice"):
        tool.read(path)


def test_the_proofreading_page_names_his_numbers(drafts: dict) -> None:
    page = tool.markdown(drafts)
    assert page.startswith("# پیش‌نویس جمله‌های معنا")
    assert page.count("\n- **") == len(drafts["sentences"])


# -- the route ---------------------------------------------------------------


@pytest.fixture
def client(
    url: str, session: Session, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN)
    store.add(
        session, rule_id="N-068", sense="place", draft_fa="جای {پایه}", position=0
    )
    session.commit()
    monkeypatch.setenv("MURFULU_DATABASE_URL", url)
    route.forget()
    yield TestClient(app)
    route.forget()


def _id(client: TestClient, rule_id: str) -> int:
    body = client.get("/meanings").json()
    return next(s["id"] for s in body["sentences"] if s["rule_id"] == rule_id)


def test_the_screen_lists_the_drafts_with_their_rule(client: TestClient) -> None:
    body = client.get("/meanings").json()
    assert body["count"] == 2
    assert body["counts"]["draft"] == 2
    assert body["placeholders"] == {"base": "{پایه}", "base_meaning": "{معنای پایه}"}
    dan = next(s for s in body["sentences"] if s["rule_id"] == "N-048")
    assert dan["rule"]["number"]
    assert dan["rule"]["examples"]
    assert dan["decisions"] == []


def test_a_decision_is_recorded_and_shown_at_once(client: TestClient) -> None:
    made = client.post(
        f"/meanings/{_id(client, 'N-048')}/decision",
        json={"action": "accept", "draft_fa": DAN},
    )
    assert made.status_code == 201, made.text
    assert made.json()["state"] == "accepted"
    assert made.json()["decisions"][0]["action"] == "accept"
    assert route.accepted() == {"N-048": (DAN,)}
    body = client.get("/meanings", params={"state": "accepted"}).json()
    assert [s["rule_id"] for s in body["sentences"]] == ["N-048"]


def test_an_accepted_sentence_reaches_the_build_screen(
    client: TestClient, lexicon_snapshot: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    client.post(
        f"/meanings/{_id(client, 'N-048')}/decision",
        json={"action": "correct", "text_fa": "ظرفِ «{پایه}»", "draft_fa": DAN},
    )
    monkeypatch.setenv("MURFULU_LEXICON_PATH", str(lexicon_snapshot))
    body = client.get("/generate", params={"word": "مرد", "depth": 1}).json()
    forms = [f for reading in body["readings"] for f in reading["forms"]]
    shown = [f for f in forms if f["meanings_fa"]]
    assert shown
    assert all(f["meanings_fa"] == ["ظرفِ «مرد»"] for f in shown)
    assert all(f["meaning_fa"] == "ظرفِ «مرد»" for f in shown)


@pytest.mark.parametrize(
    ("given", "status"),
    [
        ({"action": "maybe", "draft_fa": DAN}, 400),
        ({"action": "correct", "draft_fa": DAN}, 400),
        ({"action": "correct", "text_fa": "جای {ریشه}", "draft_fa": DAN}, 400),
        ({"action": "accept"}, 422),
        ({"action": "accept", "draft_fa": "جمله‌ای که دیگر نیست"}, 409),
    ],
)
def test_a_bad_decision_is_refused(client: TestClient, given: dict, status: int):
    sent = client.post(f"/meanings/{_id(client, 'N-048')}/decision", json=given)
    assert sent.status_code == status
    assert client.get("/meanings").json()["counts"]["accepted"] == 0


def test_an_unknown_sentence_is_a_404(client: TestClient) -> None:
    sent = client.post(
        "/meanings/9999/decision", json={"action": "accept", "draft_fa": DAN}
    )
    assert sent.status_code == 404


def test_a_bad_state_is_refused(client: TestClient) -> None:
    assert client.get("/meanings", params={"state": "maybe"}).status_code == 400
