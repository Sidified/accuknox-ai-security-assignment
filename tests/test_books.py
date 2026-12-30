"""These tests use an in-memory database and a fake API reply, so they need no internet."""
import sqlite3

import pytest
import requests

from problem1_books_api import books

BOOK = {"api_key": "/works/1", "title": "Dune", "author": "Frank Herbert", "publication_year": 1965}


@pytest.fixture
def conn():
    connection = sqlite3.connect(":memory:")
    yield connection
    connection.close()


def fake_reply(status: int, body: bytes) -> requests.Response:
    response = requests.Response()
    response.status_code = status
    response._content = body
    return response


def test_missing_author_and_year_are_handled():
    book = books.parse_book({"key": "/works/2", "title": "Old Book"})
    assert book["author"] == "Unknown"
    assert book["publication_year"] is None


def test_fetch_skips_records_without_a_title(monkeypatch):
    body = b'{"docs": [{"key": "/works/1", "title": "Dune"}, {"key": "/works/2"}]}'
    monkeypatch.setattr(books.requests, "get", lambda *a, **k: fake_reply(200, body))
    assert [b["title"] for b in books.fetch_books("x", 2)] == ["Dune"]


def test_server_error_is_raised(monkeypatch):
    monkeypatch.setattr(books.requests, "get", lambda *a, **k: fake_reply(500, b""))
    with pytest.raises(requests.HTTPError):
        books.fetch_books("x", 1)


def test_saving_twice_updates_instead_of_duplicating(conn):
    books.save_books(conn, [BOOK])
    books.save_books(conn, [{**BOOK, "title": "Dune (new edition)"}])
    assert books.load_books(conn) == [("Dune (new edition)", "Frank Herbert", 1965)]


def test_sql_in_a_title_is_stored_as_plain_text(conn):
    attack = "x'); DROP TABLE books; --"
    books.save_books(conn, [{**BOOK, "title": attack}])
    assert books.load_books(conn)[0][0] == attack