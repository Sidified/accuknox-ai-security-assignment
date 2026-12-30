"""Problem 1: fetch books from a REST API, store them in SQLite, display them.

Run:  python -m problem1_books_api.books --query "machine learning" --limit 10
"""
import argparse
import sqlite3

import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = "books.db"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    id               INTEGER PRIMARY KEY,
    api_key          TEXT NOT NULL UNIQUE,
    title            TEXT NOT NULL,
    author           TEXT NOT NULL,
    publication_year INTEGER
)
"""

# If the book is already stored, update it instead of adding a duplicate.
UPSERT_BOOK = """
INSERT INTO books (api_key, title, author, publication_year)
VALUES (:api_key, :title, :author, :publication_year)
ON CONFLICT (api_key) DO UPDATE SET
    title = excluded.title,
    author = excluded.author,
    publication_year = excluded.publication_year
"""


def parse_book(raw: dict) -> dict | None:
    """Turn one API record into our format. Returns None if it is unusable."""
    if not raw.get("key") or not raw.get("title"):
        return None
    return {
        "api_key": raw["key"],
        "title": raw["title"],
        "author": ", ".join(raw.get("author_name") or ["Unknown"]),
        "publication_year": raw.get("first_publish_year"),
    }


def fetch_books(query: str, limit: int) -> list[dict]:
    """Call the API and return clean book records."""
    response = requests.get(
        API_URL,
        params={
            "q": query,
            "limit": limit,
            "fields": "key,title,author_name,first_publish_year",
        },
        timeout=20,
    )
    response.raise_for_status()  # turn 4xx/5xx replies into an error
    books = [parse_book(raw) for raw in response.json()["docs"]]
    return [book for book in books if book is not None]


def save_books(conn: sqlite3.Connection, books: list[dict]) -> None:
    with conn:  # one transaction: every book is saved, or none
        conn.execute(CREATE_TABLE)
        conn.executemany(UPSERT_BOOK, books)


def load_books(conn: sqlite3.Connection) -> list[tuple]:
    return conn.execute(
        "SELECT title, author, publication_year FROM books "
        "ORDER BY publication_year IS NULL, publication_year, title"
    ).fetchall()


def display_books(rows: list[tuple]) -> None:
    print(f"{'Title':<50} {'Author':<30} Year")
    print("-" * 86)
    for title, author, year in rows:
        print(f"{title[:49]:<50} {author[:29]:<30} {year or 'N/A'}")
    print(f"\n{len(rows)} books in the database")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch books and store them in SQLite")
    parser.add_argument("--query", default="machine learning")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()

    try:
        books = fetch_books(args.query, args.limit)
    except requests.RequestException as error:
        raise SystemExit(f"Could not fetch books: {error}")

    conn = sqlite3.connect(DB_PATH)
    try:
        save_books(conn, books)
        display_books(load_books(conn))
    finally:
        conn.close()


if __name__ == "__main__":
    main()