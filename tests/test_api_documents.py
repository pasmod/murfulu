"""The documents' routes: what goes over the wire, and what is refused.

The rules of saving are tested in ``test_documents.py``; here it is that an
answer says what was stored, that what is stored was cleaned, and that nothing
malformed gets in.
"""

from __future__ import annotations

import base64
import gzip
import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from murfulu.api.app import app
from murfulu.db import documents as store
from murfulu.db.models import Base, User
from murfulu.db.site import account
from murfulu.documents.schema import clean, paragraph
from murfulu.documents.text import places

SLUG = "azmayesh"


def doc(*lines: str) -> dict[str, Any]:
    return clean(
        {
            "type": "doc",
            "content": [paragraph([{"type": "text", "text": one}]) for one in lines],
        }
    )


def said(document: dict[str, Any]) -> list[str]:
    return [one.text for one in places(document)]


@pytest.fixture
def url(tmp_path: Path) -> str:
    made = f"sqlite:///{tmp_path / 'authored.sqlite'}"
    engine = create_engine(made)
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        store.create(
            session,
            author=account(session),
            slug=SLUG,
            title_fa="متن آزمایشی",
            line_fa="یک خط",
            content=doc("یک", "دو", "سه"),
        )
        session.commit()
    engine.dispose()
    return made


@pytest.fixture
def client(url: str, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("MURFULU_DATABASE_URL", url)
    return TestClient(app)


def packed(document: object) -> str:
    raw = json.dumps(document, ensure_ascii=False).encode()
    return base64.b64encode(gzip.compress(raw)).decode()


def sending(base: int, document: object, step: int = 1) -> dict[str, Any]:
    return {
        "base": base,
        "window": "window-one",
        "step": step,
        "packed": packed(document),
    }


def test_the_list_names_the_document_without_its_text(client: TestClient):
    body = client.get("/documents").json()
    assert body["count"] == 1
    shown = body["documents"][0]
    assert (shown["slug"], shown["title_fa"]) == (SLUG, "متن آزمایشی")
    assert shown["written_in"] is False
    assert "document" not in shown


def test_open_save_and_read_again(client: TestClient):
    opened = client.get(f"/documents/{SLUG}").json()
    made = client.post(
        f"/documents/{SLUG}/revisions",
        json=sending(opened["revision"], doc("یک", "دو", "سه", "چهار")),
    )
    assert made.status_code == 201
    answer = made.json()
    assert (answer["outcome"], answer["document"]) == ("saved", None)
    assert (
        client.get(f"/documents/{SLUG}/head").json()["revision"] == (answer["revision"])
    )
    again = client.get(f"/documents/{SLUG}").json()
    assert said(again["document"]) == ["یک", "دو", "سه", "چهار"]
    assert again["written_in"] is True


def test_the_stored_text_is_cleaned(client: TestClient):
    opened = client.get(f"/documents/{SLUG}").json()
    dirty = {
        "type": "doc",
        "content": [
            {"type": "iframe", "attrs": {"src": "https://example.org"}},
            {
                "type": "paragraph",
                "attrs": {"style": "x"},
                "content": [{"type": "text", "text": "پاک"}],
            },
        ],
    }
    client.post(f"/documents/{SLUG}/revisions", json=sending(opened["revision"], dirty))
    assert client.get(f"/documents/{SLUG}").json()["document"] == doc("پاک")


def test_the_versions_and_a_restore(client: TestClient):
    first = client.get(f"/documents/{SLUG}").json()["revision"]
    client.post(f"/documents/{SLUG}/revisions", json=sending(first, doc("نو")))
    listed = client.get(f"/documents/{SLUG}/revisions").json()
    assert [one["kind"] for one in listed["versions"]] == ["save", "import"]
    assert "document" not in listed["versions"][0]
    old = client.get(f"/documents/{SLUG}/revisions/{first}").json()
    assert said(old["document"]) == ["یک", "دو", "سه"]
    back = client.post(f"/documents/{SLUG}/restore", json={"revision": first})
    assert back.status_code == 201
    assert said(client.get(f"/documents/{SLUG}").json()["document"]) == [
        "یک",
        "دو",
        "سه",
    ]


@pytest.mark.parametrize(
    ("change", "status"),
    [
        ({"packed": "***"}, 422),
        ({"packed": base64.b64encode(b"plain").decode()}, 422),
        ({"packed": packed(doc("یک"))[:-24]}, 422),
        ({"packed": packed([1, 2])}, 422),
        ({"packed": packed({"type": "doc", "x": "ا" * 4_000_000})}, 422),
        ({"window": "a b"}, 422),
        ({"window": "'; drop table documents; --"}, 422),
        ({"step": 0}, 422),
        ({"base": 0}, 422),
    ],
)
def test_what_is_not_a_save_is_refused_and_stores_nothing(
    client: TestClient, change: dict[str, Any], status: int
):
    opened = client.get(f"/documents/{SLUG}").json()["revision"]
    given = sending(opened, doc("نو")) | change
    answer = client.post(f"/documents/{SLUG}/revisions", json=given)
    assert answer.status_code == status
    assert client.get(f"/documents/{SLUG}/head").json()["revision"] == opened


def test_a_bomb_is_not_unpacked(client: TestClient):
    bomb = base64.b64encode(gzip.compress(b" " * 200_000_000, 9)).decode()
    given = sending(1, doc("x")) | {"packed": bomb}
    assert client.post(f"/documents/{SLUG}/revisions", json=given).status_code == 422


def test_an_unknown_document_or_version_is_missing(client: TestClient):
    assert client.get("/documents/nist").status_code == 404
    assert client.get("/documents/nist/head").status_code == 404
    assert client.get("/documents/nist/revisions").status_code == 404
    assert client.get(f"/documents/{SLUG}/revisions/999").status_code == 404
    assert (
        client.post("/documents/nist/revisions", json=sending(1, doc("x"))).status_code
        == 404
    )
    assert (
        client.post(f"/documents/{SLUG}/restore", json={"revision": 999}).status_code
        == 404
    )


def test_one_account_writes_everything(client: TestClient, url: str):
    opened = client.get(f"/documents/{SLUG}").json()["revision"]
    client.post(f"/documents/{SLUG}/revisions", json=sending(opened, doc("نو")))
    engine = create_engine(url)
    with Session(engine) as session:
        assert session.scalar(select(func.count()).select_from(User)) == 1
    engine.dispose()


def test_a_document_is_read_from_one_version(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
):
    """Two questions could get two answers, with a save in between."""
    asked: list[int] = []
    real = store.head

    def counted(session: Session, document: Any) -> Any:
        asked.append(1)
        return real(session, document)

    monkeypatch.setattr(store, "head", counted)
    assert client.get(f"/documents/{SLUG}").status_code == 200
    assert len(asked) == 1


def test_a_base_the_server_does_not_have_loses_nothing(client: TestClient):
    answer = client.post(
        f"/documents/{SLUG}/revisions",
        json=sending(999_999, doc("یک", "دو", "سه", "چهار")),
    )
    assert answer.status_code == 201
    now = client.get(f"/documents/{SLUG}").json()
    assert said(now["document"]) == ["یک", "دو", "سه", "چهار"]
