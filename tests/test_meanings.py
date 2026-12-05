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
from murfulu.engine.meaning import Accepted
from murfulu.rules.pack import loaded

ROOT = Path(__file__).resolve().parent.parent

DAN = "ظرف یا جایی که {پایه} را در آن نگه می‌دارند"

#: Two examples as the loader stores them: his table word, and a corpus word.
EXAMPLES = [
    {
        "fa": "نمکدان",
        "latin": "Namakdān",
        "gloss_fa": "ظرفی که نمک را در آن نگه می‌دارند.",
        "table": True,
        "corpus": {"count": 311, "texts": 304, "authors": 65},
        "dehkhoda": True,
        "fits": True,
    },
    {
        "fa": "گلدان",
        "latin": "Goldān",
        "gloss_fa": "ظرفی که گل را در آن می‌گذارند.",
        "table": False,
        "corpus": {"count": 33, "texts": 28, "authors": 14},
        "dehkhoda": True,
        "fits": True,
    },
]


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
    assert store.accepted_by_rule(session) == {"N-048": (Accepted(DAN),)}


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
    assert store.accepted_by_rule(session) == {"N-048": (Accepted("ظرفِ {پایه}"),)}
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
    assert store.accepted_by_rule(session) == {
        "N-068": (Accepted("جای {پایه}"), Accepted("هنگام {پایه}"))
    }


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
    assert store.accepted_by_rule(session) == {"N-048": (Accepted("ظرف {پایه}"),)}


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


#: Rule 8, kam-: its two senses differ by the base (S62, 2026-12-05).
KAM_NOUN = "کسی یا چیزی که {پایه} کم دارد"
KAM_STEM = "کسی یا چیزی که کم {می‌کند}"


def test_a_sentence_carries_the_bases_it_is_for(session: Session, author: User) -> None:
    noun = store.add(
        session,
        rule_id="N-106",
        sense="main",
        draft_fa=KAM_NOUN,
        kinds=["nam", "karnam"],
    )
    stem = store.add(
        session,
        rule_id="N-106",
        sense="verb",
        draft_fa=KAM_STEM,
        position=1,
        kinds=["karbon_do"],
    )
    for row in (noun, stem):
        store.decide(session, author=author, sentence=row, action="accept")
    assert store.accepted_by_rule(session) == {
        "N-106": (
            Accepted(KAM_NOUN, ("nam", "karnam")),
            Accepted(KAM_STEM, ("karbon_do",)),
        )
    }


def test_a_decision_on_bases_changed_since_they_were_read_is_refused(
    session: Session, author: User
) -> None:
    """The card said «for a noun»; the loader then made it «for a present stem».

    Same wording, same examples: only the bases changed, and accepting would
    accept a scope he never read (the review of 2026-12-05).
    """
    row = store.add(
        session, rule_id="N-106", sense="main", draft_fa=KAM_NOUN, kinds=["nam"]
    )
    store.reword(session, row, draft_fa=KAM_NOUN, kinds=["karbon_do"])
    seen = {"seen_draft_fa": KAM_NOUN, "seen_examples": []}
    with pytest.raises(store.DraftChangedError, match="bases"):
        store.decide(
            session,
            author=author,
            sentence=row,
            action="accept",
            seen_base_kinds=["nam"],
            **seen,
        )
    with pytest.raises(store.DraftChangedError, match="bases"):
        store.decide(session, author=author, sentence=row, action="accept", **seen)
    store.decide(
        session,
        author=author,
        sentence=row,
        action="accept",
        seen_base_kinds=["karbon_do"],
        **seen,
    )
    assert row.state == "accepted"


def test_no_bases_named_is_every_base(session: Session) -> None:
    row = store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN, kinds=[])
    assert row.base_kinds is None


@pytest.mark.parametrize("bad", ["nam", [""], ["nam", "nam"], [3]])
def test_bases_that_are_not_a_list_of_classes_are_refused(
    session: Session, bad: object
) -> None:
    with pytest.raises(store.MeaningRefusedError, match="base_kinds"):
        store.add(session, rule_id="N-048", sense="vessel", draft_fa=DAN, kinds=bad)  # type: ignore[arg-type]


def test_rewording_the_bases_keeps_the_earlier_ones(session: Session) -> None:
    row = store.add(session, rule_id="N-106", sense="main", draft_fa=KAM_NOUN)
    assert store.reword(session, row, draft_fa=KAM_NOUN, kinds=["nam"])
    assert row.base_kinds == ["nam"]
    assert row.context["reworded"][0]["base_kinds"] is None
    assert not store.reword(session, row, draft_fa=KAM_NOUN, kinds=["nam"])


def test_an_unreachable_store_shows_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """A word is still built; it only says nothing about its meaning."""
    monkeypatch.delenv("MURFULU_DATABASE_URL", raising=False)
    assert store.load_accepted() == {}


# -- examples ----------------------------------------------------------------


def test_examples_are_stored_with_the_draft(session: Session) -> None:
    row = store.add(
        session,
        rule_id="N-048",
        sense="vessel",
        draft_fa=DAN,
        examples=EXAMPLES,
        examples_note_fa="  فقط  دو ",
    )
    assert row.examples == EXAMPLES
    assert row.examples_note_fa == "فقط دو"
    assert row.accepted_examples is None


@pytest.mark.parametrize(
    "bad",
    [
        {"fa": "دانگل", "latin": "dāngol", "gloss_fa": "ساختگی.", "table": False},
        {**EXAMPLES[0], "gloss_fa": ""},
        {**EXAMPLES[0], "gloss_fa": "ظرف {پایه}."},
        {**EXAMPLES[0], "fa": " "},
        {**EXAMPLES[1], "corpus": {"count": 0, "texts": 0, "authors": 0}},
    ],
)
def test_an_invented_or_broken_example_is_refused(session: Session, bad: dict) -> None:
    """Never an invented word shown as one that exists; never a raw brace."""
    with pytest.raises(store.MeaningRefusedError):
        store.add(
            session, rule_id="N-048", sense="vessel", draft_fa=DAN, examples=[bad]
        )


def test_too_many_examples_or_one_twice_is_refused(session: Session) -> None:
    with pytest.raises(store.MeaningRefusedError, match="at most"):
        store.add(
            session,
            rule_id="N-048",
            sense="vessel",
            draft_fa=DAN,
            examples=[
                {**EXAMPLES[0], "latin": f"x{n}"} for n in range(store.MAX_EXAMPLES + 1)
            ],
        )
    with pytest.raises(store.MeaningRefusedError, match="twice"):
        store.add(
            session,
            rule_id="N-048",
            sense="vessel",
            draft_fa=DAN,
            examples=[EXAMPLES[0], EXAMPLES[0]],
        )


def test_accepting_accepts_the_examples_with_the_sentence(
    session: Session, author: User
) -> None:
    row = store.add(
        session, rule_id="N-048", sense="vessel", draft_fa=DAN, examples=EXAMPLES
    )
    store.decide(
        session,
        author=author,
        sentence=row,
        action="accept",
        seen_draft_fa=DAN,
        seen_examples=EXAMPLES,
    )
    assert row.accepted_examples == EXAMPLES
    (decision,) = store.decisions_on(session, row)
    assert decision.draft_examples == EXAMPLES
    assert decision.examples is None


def test_a_correction_rewords_an_explanation_and_drops_an_example(
    session: Session, author: User
) -> None:
    row = store.add(
        session, rule_id="N-048", sense="vessel", draft_fa=DAN, examples=EXAMPLES
    )
    store.decide(
        session,
        author=author,
        sentence=row,
        action="correct",
        text_fa=DAN,
        seen_draft_fa=DAN,
        seen_examples=EXAMPLES,
        examples=[{"fa": "گلدان", "latin": "Goldān", "gloss_fa": " ظرف  گل. "}],
    )
    assert row.accepted_examples == [{**EXAMPLES[1], "gloss_fa": "ظرف گل."}]
    assert row.examples == EXAMPLES
    (decision,) = store.decisions_on(session, row)
    assert decision.examples == row.accepted_examples
    store.decide(session, author=author, sentence=row, action="reject")
    assert row.accepted_examples is None


@pytest.mark.parametrize(
    "his",
    [
        [{"fa": "شمعدان", "latin": "Šamdān", "gloss_fa": "جای شمع."}],
        [{"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": ""}],
        [
            {"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": "ظرف نمک."},
            {"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": "ظرف نمک."},
        ],
    ],
)
def test_a_correction_cannot_add_an_example_or_empty_one(
    session: Session, author: User, his: list
) -> None:
    """He may reword or drop; a word he adds would have no source or counts."""
    row = store.add(
        session, rule_id="N-048", sense="vessel", draft_fa=DAN, examples=EXAMPLES
    )
    with pytest.raises(store.MeaningRefusedError):
        store.decide(
            session,
            author=author,
            sentence=row,
            action="correct",
            text_fa=DAN,
            seen_draft_fa=DAN,
            seen_examples=EXAMPLES,
            examples=his,
        )
    assert row.state == "draft"


def test_a_decision_on_examples_changed_since_they_were_read_is_refused(
    session: Session, author: User
) -> None:
    row = store.add(
        session, rule_id="N-048", sense="vessel", draft_fa=DAN, examples=EXAMPLES
    )
    store.reword(session, row, draft_fa=DAN, examples=EXAMPLES[:1])
    with pytest.raises(store.DraftChangedError):
        store.decide(
            session,
            author=author,
            sentence=row,
            action="accept",
            seen_draft_fa=DAN,
            seen_examples=EXAMPLES,
        )
    # A screen that sends the draft but not the examples has not shown them.
    with pytest.raises(store.DraftChangedError):
        store.decide(
            session, author=author, sentence=row, action="accept", seen_draft_fa=DAN
        )
    # Nor one that shows another note on them.
    with pytest.raises(store.DraftChangedError):
        store.decide(
            session,
            author=author,
            sentence=row,
            action="accept",
            seen_draft_fa=DAN,
            seen_examples=EXAMPLES[:1],
            seen_examples_note_fa="یادداشتی دیگر",
        )
    assert row.state == "draft"
    assert row.context["reworded"][0]["examples"] == EXAMPLES


def test_the_verb_placeholders_are_known(session: Session, author: User) -> None:
    row = store.add(
        session,
        rule_id="V-022",
        sense="main",
        draft_fa="کسی یا چیزی که {می\u200cکند}، یا {کارواژه} پیشهٔ اوست",
    )
    store.decide(session, author=author, sentence=row, action="accept")
    assert row.state == "accepted"
    with pytest.raises(store.MeaningRefusedError):
        store.decide(
            session, author=author, sentence=row, action="correct", text_fa="{میکند}"
        )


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


def test_a_decided_sentence_keeps_its_bases_through_a_reload(
    session: Session, author: User, drafts: dict
) -> None:
    tool.load(session, drafts)
    first = next(one for one in drafts["sentences"] if one.get("base_kinds"))
    row = store.find(session, first["rule"], first["sense"])
    assert row is not None
    assert row.base_kinds == first["base_kinds"]
    store.decide(session, author=author, sentence=row, action="accept")
    changed = {
        "sentences": [
            {**one, "base_kinds": None} if one is first else one
            for one in drafts["sentences"]
        ]
    }
    assert tool.load(session, changed).kept == 1
    assert row.base_kinds == first["base_kinds"]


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
    one = {
        "rule": "N-048",
        "sense": "vessel",
        "draft_fa": DAN,
        "examples": [{"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": "ظرف."}],
        "examples_note_fa": "نمونه‌ای نیست.",
    }
    path = tmp_path / "drafts.yaml"
    path.write_text(yaml.safe_dump({"sentences": [one, one]}, allow_unicode=True))
    with pytest.raises(ValueError, match="twice"):
        tool.read(path, counts=_counted(tmp_path, {"نمکدان": SEEN}))


def _counted(tmp_path: Path, words: dict) -> Path:
    counts = tmp_path / "counts.yaml"
    counts.write_text(yaml.safe_dump({"words": words}, allow_unicode=True))
    return counts


def _drafted(tmp_path: Path, examples: list, note: str | None = None) -> Path:
    entry = {"rule": "N-048", "sense": "vessel", "draft_fa": DAN, "examples": examples}
    if note:
        entry["examples_note_fa"] = note
    path = tmp_path / "drafts.yaml"
    path.write_text(yaml.safe_dump({"sentences": [entry]}, allow_unicode=True))
    return path


SEEN = {"count": 33, "texts": 28, "authors": 14, "dehkhoda": True}
UNSEEN = {"count": 0, "texts": 0, "authors": 0, "dehkhoda": False}


def test_the_loader_joins_the_counts_to_each_example(tmp_path: Path) -> None:
    words = {"گلدان": SEEN, "قلمدان": SEEN, "شمعدان": SEEN, "گل‌دان": SEEN}
    examples = [
        {"fa": "گلدان", "latin": "Goldān", "gloss_fa": "ظرف گل.", "also": ["گل‌دان"]},
        {"fa": "قلمدان", "latin": "Qalamdān", "gloss_fa": "جعبهٔ قلم."},
        {"fa": "شمعدان", "latin": "Šamdān", "gloss_fa": "جای شمع.", "fits": False},
    ]
    data = tool.read(_drafted(tmp_path, examples), counts=_counted(tmp_path, words))
    (first, _, third) = data["sentences"][0]["examples"]
    assert first["corpus"] == {"count": 33, "texts": 28, "authors": 14}
    assert first["dehkhoda"] is True
    assert first["also"] == [
        {"fa": "گل‌دان", "corpus": {"count": 33, "texts": 28, "authors": 14}}
    ]
    assert third["fits"] is False
    assert "3 seen in the corpus" in tool.tally(data)


def test_a_word_nobody_counted_stops_the_load(tmp_path: Path) -> None:
    examples = [{"fa": "گلدان", "latin": "Goldān", "gloss_fa": "ظرف گل."}]
    with pytest.raises(ValueError, match="has not been counted"):
        tool.read(_drafted(tmp_path, examples, "کم."), counts=_counted(tmp_path, {}))


def test_an_unseen_word_not_in_his_table_stops_the_load(tmp_path: Path) -> None:
    examples = [{"fa": "دانگل", "latin": "Dāngol", "gloss_fa": "ساختگی."}]
    with pytest.raises(ValueError, match="invented"):
        tool.read(
            _drafted(tmp_path, examples, "کم."),
            counts=_counted(tmp_path, {"دانگل": UNSEEN}),
        )


def test_his_unseen_table_word_is_kept_and_said_to_be_unseen(tmp_path: Path) -> None:
    examples = [
        {"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": "ظرف.", "table": True}
    ]
    data = tool.read(
        _drafted(tmp_path, examples, "تنها نمونهٔ جدول."),
        counts=_counted(tmp_path, {"نمکدان": UNSEEN}),
    )
    (one,) = data["sentences"][0]["examples"]
    assert one["corpus"] is None
    assert one["table"] is True


def test_a_word_not_in_his_table_cannot_claim_to_be(tmp_path: Path) -> None:
    """The table mark admits an unseen word, so it is checked against his table."""
    examples = [
        {"fa": "دانگل", "latin": "Dāngol", "gloss_fa": "ساختگی.", "table": True}
    ]
    with pytest.raises(ValueError, match="marked as his table's"):
        tool.read(
            _drafted(tmp_path, examples, "کم."),
            counts=_counted(tmp_path, {"دانگل": UNSEEN}),
        )


def test_his_table_word_is_recognised_through_a_slip_in_its_latin() -> None:
    rule = tool.loaded().by_id("V-010")  # his table writes Gotfār for Goftār
    assert tool.in_his_table("Goftār", rule)
    assert not tool.in_his_table("Raftār", rule)
    assert not tool.in_his_table("GoftārJostār", rule)
    # His table splits Dustgāni as «Dustg», «ani»: the pieces are joined.
    assert tool.in_his_table("Dustgāni", tool.loaded().by_id("N-067"))


def test_a_sentence_without_examples_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="has no examples"):
        tool.read(_drafted(tmp_path, [], "هیچ."), counts=_counted(tmp_path, {}))


def test_a_base_the_rule_does_not_take_is_refused(tmp_path: Path) -> None:
    """A sentence for present stems on -dān, which takes nouns, fits no word."""
    path = _drafted(
        tmp_path, [{"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": "ظرف نمک."}]
    )
    data = yaml.safe_load(path.read_text())
    data["sentences"][0]["base_kinds"] = ["karbon_do"]
    path.write_text(yaml.safe_dump(data, allow_unicode=True))
    with pytest.raises(ValueError, match="not bases N-048 takes"):
        tool.read(path, counts=_counted(tmp_path, {}))


def test_the_file_names_the_bases_only_where_the_senses_differ_by_them(
    drafts: dict,
) -> None:
    """Rule 8 alone, so far: kam- of a noun and of a present stem."""
    named = {
        (one["rule"], one["sense"]): one["base_kinds"]
        for one in drafts["sentences"]
        if one.get("base_kinds")
    }
    assert named == {
        ("N-106", "main"): ["nam", "karnam"],
        ("N-106", "verb"): ["karbon_do"],
    }


def test_fewer_than_three_attested_must_say_why(tmp_path: Path) -> None:
    examples = [{"fa": "گلدان", "latin": "Goldān", "gloss_fa": "ظرف گل."}]
    with pytest.raises(ValueError, match="examples_note_fa"):
        tool.read(
            _drafted(tmp_path, examples), counts=_counted(tmp_path, {"گلدان": SEEN})
        )


def test_the_counts_file_counts_every_example_word(drafts: dict) -> None:
    """Every word the file names was counted, and the file says against what."""
    counts = yaml.safe_load(tool.COUNTS.read_text(encoding="utf-8"))
    assert counts["corpus_version"]
    assert counts["lexicon"]
    for one in drafts["sentences"]:
        assert 1 <= len(one["examples"]) <= store.MAX_EXAMPLES
        # Ours stop at five; only his own table words may make a list longer.
        table = sum(1 for example in one["examples"] if example.get("table"))
        assert len(one["examples"]) <= max(5, table + 1), one["rule"]
        for example in one["examples"]:
            assert example["fa"] in counts["words"]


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
    assert body["placeholders"] == {
        "base": "{پایه}",
        "base_meaning": "{معنای پایه}",
        "verb": "{کارواژه}",
        "does": "{می\u200cکند}",
    }
    dan = next(s for s in body["sentences"] if s["rule_id"] == "N-048")
    assert dan["rule"]["number"]
    assert dan["rule"]["examples"]
    assert dan["decisions"] == []


def test_the_screen_says_which_bases_a_sentence_is_for(
    client: TestClient, session: Session
) -> None:
    store.add(
        session,
        rule_id="N-106",
        sense="verb",
        draft_fa=KAM_STEM,
        kinds=["karbon_do"],
    )
    session.commit()
    body = client.get("/meanings").json()
    kam = next(s for s in body["sentences"] if s["rule_id"] == "N-106")
    assert kam["base_kinds"] == ["karbon_do"]
    assert kam["base_kinds_fa"] == ["کنون‌کاربن"]
    dan = next(s for s in body["sentences"] if s["rule_id"] == "N-048")
    assert dan["base_kinds"] == [] and dan["base_kinds_fa"] == []


def test_a_card_showing_other_bases_than_stand_is_refused(
    client: TestClient, session: Session
) -> None:
    row = store.add(
        session, rule_id="N-106", sense="verb", draft_fa=KAM_STEM, kinds=["karbon_do"]
    )
    session.commit()
    stale = client.post(
        f"/meanings/{row.id}/decision",
        json={"action": "accept", "draft_fa": KAM_STEM, "draft_base_kinds": ["nam"]},
    )
    assert stale.status_code == 409, stale.text
    made = client.post(
        f"/meanings/{row.id}/decision",
        json={
            "action": "accept",
            "draft_fa": KAM_STEM,
            "draft_base_kinds": ["karbon_do"],
        },
    )
    assert made.status_code == 201, made.text


def test_a_decision_is_recorded_and_shown_at_once(client: TestClient) -> None:
    made = client.post(
        f"/meanings/{_id(client, 'N-048')}/decision",
        json={"action": "accept", "draft_fa": DAN},
    )
    assert made.status_code == 201, made.text
    assert made.json()["state"] == "accepted"
    assert made.json()["decisions"][0]["action"] == "accept"
    assert route.accepted() == {"N-048": (Accepted(DAN),)}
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


def test_the_route_shows_examples_and_refuses_a_decision_on_changed_ones(
    url: str, session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    row = store.add(
        session, rule_id="N-048", sense="vessel", draft_fa=DAN, examples=EXAMPLES
    )
    session.commit()
    monkeypatch.setenv("MURFULU_DATABASE_URL", url)
    route.forget()
    client = TestClient(app)
    shown = client.get("/meanings").json()["sentences"][0]
    assert shown["examples"] == EXAMPLES
    stale = client.post(
        f"/meanings/{row.id}/decision",
        json={"action": "accept", "draft_fa": DAN, "draft_examples": EXAMPLES[:1]},
    )
    assert stale.status_code == 409
    blind = client.post(
        f"/meanings/{row.id}/decision", json={"action": "accept", "draft_fa": DAN}
    )
    assert blind.status_code == 409
    made = client.post(
        f"/meanings/{row.id}/decision",
        json={
            "action": "correct",
            "draft_fa": DAN,
            "draft_examples": shown["examples"],
            "draft_examples_note_fa": shown["examples_note_fa"],
            "text_fa": DAN,
            "examples": [{"fa": "نمکدان", "latin": "Namakdān", "gloss_fa": "ظرف نمک."}],
        },
    )
    assert made.status_code == 201, made.text
    body = made.json()
    assert body["accepted_examples"] == [{**EXAMPLES[0], "gloss_fa": "ظرف نمک."}]
    assert body["decisions"][0]["draft_examples"] == EXAMPLES
    route.forget()


def test_a_sentence_on_a_stem_names_the_verb_on_the_build_screen(
    url: str,
    session: Session,
    author: User,
    lexicon_snapshot: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """رونده says «کسی یا چیزی که می‌رود», not the bare stem رو."""
    row = store.add(
        session,
        rule_id="V-022",
        sense="main",
        draft_fa="کسی یا چیزی که {می‌کند}، یا {کارواژه} پیشهٔ اوست",
    )
    store.decide(session, author=author, sentence=row, action="accept")
    session.commit()
    monkeypatch.setenv("MURFULU_DATABASE_URL", url)
    monkeypatch.setenv("MURFULU_LEXICON_PATH", str(lexicon_snapshot))
    route.forget()
    body = TestClient(app).get("/generate", params={"word": "رفتن", "depth": 1}).json()
    forms = [f for reading in body["readings"] for f in reading["forms"]]
    ravande = next(f for f in forms if f["form_latin"] == "ravande")
    assert ravande["meanings_fa"] == ["کسی یا چیزی که می‌رود، یا رفتن پیشهٔ اوست"]
    route.forget()
