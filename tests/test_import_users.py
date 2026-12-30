"""These tests use temporary CSV files and an in-memory database."""
import sqlite3

import pytest

from problem3_csv_import.import_users import read_users, save_users


def write_csv(folder, text):
    path = folder / "users.csv"
    path.write_text(text, encoding="utf-8")
    return str(path)


def test_valid_rows_are_read_and_email_is_lowercased(tmp_path):
    path = write_csv(tmp_path, "name,email\n Asha ,ASHA@Example.com\n")
    assert read_users(path) == ([("Asha", "asha@example.com")], [])


def test_bad_rows_are_reported_with_line_numbers(tmp_path):
    path = write_csv(tmp_path, "name,email\n,a@example.com\nRahul,not-an-email\nNeha\n")
    users, problems = read_users(path)
    assert users == []
    assert [p.split(":")[0] for p in problems] == ["line 2", "line 3", "line 4"]


def test_missing_column_gives_a_clear_error(tmp_path):
    path = write_csv(tmp_path, "name,phone\nAsha,123\n")
    with pytest.raises(ValueError, match="columns"):
        read_users(path)


def test_duplicate_email_keeps_the_first_user():
    conn = sqlite3.connect(":memory:")
    added = save_users(conn, [("Asha", "a@example.com"), ("Other", "a@example.com")])
    assert added == 1
    assert conn.execute("SELECT name FROM users").fetchall() == [("Asha",)]
    conn.close()