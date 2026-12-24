"""Saving a document: revisions, two windows, versions, thinning.

What is asserted is mostly what must never happen: a save that overwrites
another, a sentence doubled because an answer got lost, an original thinned
out. The routes are in ``test_api_documents.py``.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import create_engine, select, update
from sqlalchemy.orm import Session

from murfulu.db import documents as store
from murfulu.db.models import Base, Document, DocumentRevision, User
from murfulu.db.site import account
from murfulu.documents.schema import DocumentRefusedError, clean, paragraph
from murfulu.documents.text import places

SLUG = "azmayesh"


def doc(*lines: str) -> dict[str, Any]:
    return clean(
        {
            "type": "doc",
            "content": [
                paragraph([{"type": "text", "text": one}] if one else [])
                for one in lines
            ],
        }
    )


def said(document: dict[str, Any]) -> list[str]:
    return [one.text for one in places(document)]


@pytest.fixture
def url(tmp_path: Path) -> str:
    return f"sqlite:///{tmp_path / 'authored.sqlite'}"


@pytest.fixture
def session(url: str) -> Iterator[Session]:
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as open_session:
        yield open_session
    engine.dispose()


@pytest.fixture
def who(session: Session) -> User:
    return account(session)


@pytest.fixture
def document(session: Session, who: User) -> Document:
    made = store.create(
        session,
        author=who,
        slug=SLUG,
        title_fa="متن آزمایشی",
        line_fa="یک خط",
        content=doc("یک", "دو", "سه"),
        note="sha256:0",
    )
    session.commit()
    return made


class Window:
    """One open window, as the browser behaves."""

    def __init__(
        self, session: Session, document: Document, who: User, name: str
    ) -> None:
        self.session, self.document, self.who, self.name = session, document, who, name
        self.base = store.head(session, document).id
        self.step = 0

    def send(self, *lines: str, step: int | None = None) -> store.Saved:
        self.step = step if step is not None else self.step + 1
        return store.save(
            self.session,
            self.document,
            author=self.who,
            content=doc(*lines),
            base_id=self.base,
            window=self.name,
            step=self.step,
        )


@pytest.fixture
def one(session: Session, document: Document, who: User) -> Window:
    return Window(session, document, who, "window-one")


@pytest.fixture
def two(session: Session, document: Document, who: User) -> Window:
    return Window(session, document, who, "window-two")


def now_says(session: Session, document: Document) -> list[str]:
    return said(store.head(session, document).content)


def test_a_save_is_a_new_version_and_the_original_stays(
    session: Session, document: Document, one: Window
):
    first = store.original(session, document)
    made = one.send("یک", "دو و نیم", "سه")
    assert made.outcome == "saved"
    assert made.head.base_id == first.id
    assert now_says(session, document) == ["یک", "دو و نیم", "سه"]
    assert said(store.original(session, document).content) == ["یک", "دو", "سه"]


def test_saving_what_is_stored_already_makes_no_new_version(
    session: Session, document: Document, one: Window
):
    first = store.head(session, document).id
    made = one.send("یک", "دو", "سه")
    assert (made.outcome, made.head.id) == ("unchanged", first)
    assert [row.id for row in store.versions(session, document)] == [first]


def test_a_change_taken_back_is_not_put_back_by_a_late_save(
    session: Session, document: Document, one: Window
):
    """Written and undone: the undoing arrives first, and has the last word."""
    assert one.send("یک", "دو", "سه", step=2).outcome == "unchanged"
    assert one.send("یک", "دو عوض شد", "سه", step=1).outcome == "unchanged"
    assert now_says(session, document) == ["یک", "دو", "سه"]


def test_a_text_too_long_when_brought_together_is_refused(
    session: Session,
    document: Document,
    one: Window,
    two: Window,
    monkeypatch: pytest.MonkeyPatch,
):
    """Stored, it could never be saved again; the window keeps its own."""
    one.send("یک", "الف " * 40, "سه")
    monkeypatch.setattr(store, "MAX_BYTES", 500)
    with pytest.raises(DocumentRefusedError):
        two.send("یک", "ب " * 60, "سه")
    assert now_says(session, document)[1].startswith("الف")


def test_two_windows_do_not_overwrite_each_other(
    session: Session, document: Document, one: Window, two: Window
):
    one.send("یک، از پنجرهٔ نخست", "دو", "سه")
    made = two.send("یک", "دو", "سه، از پنجرهٔ دوم")
    assert (made.outcome, made.kept_twice) == ("merged", 0)
    assert now_says(session, document) == [
        "یک، از پنجرهٔ نخست",
        "دو",
        "سه، از پنجرهٔ دوم",
    ]


def test_the_same_sentence_written_twice_is_kept_twice_and_listed(
    session: Session, document: Document, one: Window, two: Window
):
    one.send("یک", "نه", "سه")
    made = two.send("یک", "آری", "سه")
    assert made.kept_twice == 1
    assert now_says(session, document) == ["یک", "نه", "آری", "سه"]
    # The version list has the merge and what the second window sent, whole.
    kinds = [row.kind for row in store.versions(session, document)]
    assert kinds == ["merge", "aside", "save", "import"]


def test_a_window_that_goes_on_typing_is_not_merged_against_itself(
    session: Session, document: Document, one: Window, two: Window
):
    """It never took in the merged text, and every save still fits."""
    one.send("یک", "نه", "سه")
    two.send("یک", "آ", "سه")
    two.send("یک", "آر", "سه")
    two.send("یک", "آری، درست است", "سه")
    assert now_says(session, document) == ["یک", "نه", "آری، درست است", "سه"]


def test_a_lost_answer_does_not_double_what_was_written(
    session: Session, document: Document, one: Window
):
    """The save arrived and its answer did not; the next names the old base."""
    one.send("یک", "دو", "سه", "درست")
    made = one.send("یک", "دو", "سه", "درست است")
    assert made.outcome == "saved"
    assert now_says(session, document) == ["یک", "دو", "سه", "درست است"]


def test_a_save_that_arrives_twice_or_late_changes_nothing(
    session: Session, document: Document, one: Window
):
    one.send("یک", "دو", "سه", "الف", step=1)
    one.send("یک", "دو", "سه", "الف ب", step=3)
    assert one.send("یک", "دو", "سه", "الف", step=1).outcome == "unchanged"
    assert one.send("یک", "دو", "سه", "الف کهنه", step=2).outcome == "unchanged"
    assert now_says(session, document) == ["یک", "دو", "سه", "الف ب"]


def test_restoring_makes_a_new_version_and_loses_none(
    session: Session, document: Document, who: User, one: Window
):
    first = store.original(session, document)
    one.send("همه پاک شد")
    before = store.count_versions(session, document)
    made = store.restore(session, document, author=who, number=first.id)
    assert (made.kind, made.note) == ("restore", str(first.id))
    assert now_says(session, document) == ["یک", "دو", "سه"]
    assert store.count_versions(session, document) == before + 1


def test_a_save_written_before_a_restore_still_arrives(
    session: Session, document: Document, who: User, one: Window, two: Window
):
    one.send("یک", "دو عوض شد", "سه")
    two.base = store.head(session, document).id
    store.restore(
        session, document, author=who, number=store.original(session, document).id
    )
    two.send("یک", "دو عوض شد", "سه", "و این هم افزوده شد")
    assert now_says(session, document) == ["یک", "دو", "سه", "و این هم افزوده شد"]


def test_a_version_of_another_document_cannot_be_reached(
    session: Session, document: Document, who: User
):
    other = store.create(
        session,
        author=who,
        slug="digar",
        title_fa="دیگر",
        line_fa=None,
        content=doc("راز"),
    )
    number = store.head(session, other).id
    with pytest.raises(store.UnknownDocumentError):
        store.revision(session, document, number)
    with pytest.raises(store.UnknownDocumentError):
        store.restore(session, document, author=who, number=number)


def test_loading_again_refuses_a_document_somebody_wrote_in(
    session: Session, document: Document, who: User, one: Window
):
    store.replace(session, document, author=who, content=doc("نو"))
    one.base = store.head(session, document).id
    one.send("نو", "نوشتهٔ زبان‌شناس")
    with pytest.raises(store.DocumentLoadError):
        store.replace(session, document, author=who, content=doc("نوتر"))
    store.replace(
        session, document, author=who, content=doc("نوتر"), even_if_edited=True
    )
    assert now_says(session, document) == ["نوتر"]
    kinds = [row.kind for row in store.versions(session, document)]
    assert kinds == ["import", "save", "import", "import"]
    assert not store.is_edited(session, document)


@pytest.mark.parametrize("slug", ["", "Azmayesh", "با-فارسی", "a/b", "a--b", "x" * 81])
def test_an_address_is_plain_latin(session: Session, who: User, slug: str):
    with pytest.raises(store.DocumentLoadError):
        store.create(
            session,
            author=who,
            slug=slug,
            title_fa="نام",
            line_fa=None,
            content=doc("یک"),
        )


# -- thinning ----------------------------------------------------------------


def _aged(session: Session, row: DocumentRevision, when: datetime) -> None:
    session.execute(
        update(DocumentRevision)
        .where(DocumentRevision.id == row.id)
        .values(created_at=when)
    )


def test_thinning_keeps_what_is_worth_going_back_to(
    session: Session, document: Document, who: User, one: Window, two: Window
):
    # Every save thins as well, by the real clock, so the test runs on it: from
    # the last full ten minutes, because that is how versions are counted off.
    now = datetime.fromtimestamp(datetime.now(UTC).timestamp() // 600 * 600, UTC)
    _aged(session, store.original(session, document), now - timedelta(days=30))

    # A conflict twenty days ago, kept whole for good.
    _aged(session, one.send("یک", "نه", "سه").head, now - timedelta(days=20))
    fight = two.send("یک", "آری", "سه").head
    for row in session.scalars(
        select(DocumentRevision).where(DocumentRevision.kept_twice > 0)
    ):
        _aged(session, row, now - timedelta(days=20))
    two.base = fight.id

    # An hour of typing five days ago, a save every minute; then today's.
    last = fight
    start = now - timedelta(days=5)
    for minute in range(60):
        last = two.send("یک", "نه", "آری", "سه", f"دقیقهٔ {minute}").head
        two.base = last.id
        _aged(session, last, start + timedelta(minutes=minute))
    for minute in range(30):
        last = two.send("یک", "نه", "آری", "سه", f"امروز {minute}").head
        two.base = last.id
        _aged(session, last, now - timedelta(minutes=30 - minute))

    session.expire_all()
    store.thin(session, document, now=now)
    left = list(
        session.scalars(
            select(DocumentRevision)
            .where(DocumentRevision.document_id == document.id)
            .order_by(DocumentRevision.id)
        )
    )
    texts = [said(row.content)[-1] for row in left]
    assert left[0].kind == "import"
    assert [row.kind for row in left].count("aside") == 1
    assert sum(one.startswith("دقیقه") for one in texts) == 6
    assert "دقیقهٔ 59" in texts
    assert sum(one.startswith("امروز") for one in texts) == 30
    assert store.head(session, document).id == last.id
    # The other window's last save stays: a late one is measured against it.
    assert "window-one" in {row.window for row in left}
    assert store.thin(session, document, now=now) == 0


def test_the_text_a_restore_took_the_place_of_is_never_thinned(
    session: Session, document: Document, who: User, one: Window
):
    first = store.original(session, document)
    rows = [one.send("یک", "دو", "سه", f"{at}").head for at in range(3)]
    rows.append(store.restore(session, document, author=who, number=first.id))
    rows.append(one.send("پس از آن").head)
    start = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    for at, row in enumerate(rows):
        _aged(session, row, start + timedelta(seconds=at))
    session.expire_all()
    store.thin(session, document)
    left = {row.id for row in store.versions(session, document)}
    assert left == {first.id, rows[2].id, rows[3].id, rows[4].id}


def test_a_save_whose_base_is_gone_loses_nothing_of_either(
    session: Session, document: Document, one: Window, two: Window
):
    one.send("یک", "دو", "سه", "الف")
    gone = store.head(session, document)
    two.base = gone.id
    one.base = gone.id
    one.send("یک", "دو", "سه", "الف", "ب")
    session.delete(gone)
    session.flush()
    made = two.send("یکم", "دو", "سه", "الف")
    assert made.outcome == "merged"
    # Nobody can say who changed the first line, so both stay.
    assert now_says(session, document) == ["یک", "یکم", "دو", "سه", "الف", "ب"]


def test_a_line_put_back_is_not_taken_for_an_old_one(
    session: Session, document: Document, one: Window, two: Window
):
    """The text a window rests on is gone, and an older one says the same."""
    one.send("یک", "ب", "سه")
    gone = store.head(session, document)
    two.base = gone.id
    one.send("یک", "پ", "سه")
    session.delete(gone)
    session.flush()
    two.send("یک", "دو", "سه")
    assert now_says(session, document) == ["یک", "پ", "دو", "سه"]


def test_the_list_shows_one_autosave_a_minute_and_every_turning_point(
    session: Session, document: Document, who: User, one: Window
):
    start = datetime.now(UTC).replace(second=0, microsecond=0) - timedelta(minutes=9)
    _aged(session, store.original(session, document), start)
    rows = [one.send("یک", "دو", "سه", f"{at}").head for at in range(4)]
    for row, seconds in zip(rows, (60, 70, 80, 130), strict=True):
        _aged(session, row, start + timedelta(seconds=seconds))
    back = store.restore(session, document, author=who, number=rows[0].id)
    _aged(session, back, start + timedelta(seconds=140))
    after = one.send("یک", "دو", "سه", "0", "باز هم").head
    _aged(session, after, start + timedelta(seconds=150))
    session.expire_all()
    shown = [row.id for row in store.versions(session, document)]
    first = store.original(session, document).id
    # 130 stays although 150 is in the same minute: the restore came between.
    assert shown == [after.id, back.id, rows[3].id, rows[2].id, first]
