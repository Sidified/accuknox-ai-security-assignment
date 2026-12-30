"""Problem 3: read users from a CSV file and insert them into SQLite.

Run:  python -m problem3_csv_import.import_users
"""
import argparse
import csv
import re
import sqlite3

CSV_PATH = "problem3_csv_import/users.csv"
DB_PATH = "users.db"

# Simple shape check: something@something.something, with no spaces
EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
)
"""

# If the email is already stored, keep the first user and skip the new row.
INSERT_USER = "INSERT INTO users (name, email) VALUES (?, ?) ON CONFLICT (email) DO NOTHING"


def read_users(path: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Return (valid users, list of problems found)."""
    users, problems = [], []
    # utf-8-sig also handles the hidden marker Excel adds to CSV files
    with open(path, newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if not {"name", "email"} <= set(reader.fieldnames or []):
            raise ValueError("The CSV must have 'name' and 'email' columns")
        for row in reader:
            name = (row["name"] or "").strip()
            email = (row["email"] or "").strip().lower()
            if not name:
                problems.append(f"line {reader.line_num}: name is missing")
            elif not EMAIL_PATTERN.fullmatch(email):
                problems.append(f"line {reader.line_num}: invalid email '{email}'")
            else:
                users.append((name, email))
    return users, problems


def save_users(conn: sqlite3.Connection, users: list[tuple[str, str]]) -> int:
    """Insert users and return how many were new."""
    with conn:  # one transaction: every user is saved, or none
        conn.execute(CREATE_TABLE)
        return sum(conn.execute(INSERT_USER, user).rowcount for user in users)


def main() -> None:
    parser = argparse.ArgumentParser(description="Import users from a CSV into SQLite")
    parser.add_argument("--csv", default=CSV_PATH)
    args = parser.parse_args()

    try:
        users, problems = read_users(args.csv)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Could not read the CSV: {error}")

    conn = sqlite3.connect(DB_PATH)
    try:
        added = save_users(conn, users)
        rows = conn.execute("SELECT id, name, email FROM users ORDER BY id").fetchall()
    finally:
        conn.close()

    print(f"Added: {added}")
    print(f"Skipped (email already stored): {len(users) - added}")
    print(f"Skipped (bad data): {len(problems)}")
    for problem in problems:
        print(f"  - {problem}")
    print("\nUsers in the database:")
    for user_id, name, email in rows:
        print(f"  {user_id}. {name} <{email}>")


if __name__ == "__main__":
    main()