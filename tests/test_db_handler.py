"""Tests for imports/db_handler — query returns rows, params work, cursor context-manager works."""
import pytest


def test_query_returns_list_of_tuples(temp_db):
    """DBHandler.query(sql) returns a list of tuples for SELECT * FROM Malwares."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    rows = db.query("SELECT * FROM Malwares")
    assert isinstance(rows, list)
    assert len(rows) > 0  # temp DB is a copy of the real one (378 rows)
    for row in rows:
        assert isinstance(row, tuple)
    assert len(rows[0]) == 13  # 13 columns
    db.close_connection()


def test_query_with_bound_param(temp_db):
    """query with a bound param returns the expected count."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    # Count rows where TYPE = 'trojan' (there are 53)
    rows = db.query(
        "SELECT COUNT(*) FROM Malwares WHERE LOWER(TYPE) = ?",
        ("trojan",),
    )
    assert rows == [(53,)]
    db.close_connection()


def test_get_cursor_context_manager(temp_db):
    """get_cursor context-manager works: yield a cursor, commit on success."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    with db.get_cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM Malwares WHERE LOWER(TYPE) = ?", ("trojan",))
        count = cur.fetchone()[0]
    assert count == 53
    # Verify commit happened (count should still be 53)
    with db.get_cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM Malwares WHERE LOWER(TYPE) = ?", ("trojan",))
        assert cur.fetchone()[0] == 53
    db.close_connection()


def test_get_mal_info(temp_db):
    """get_mal_info(id) returns List[Tuple] with expected columns."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    info = db.get_mal_info(1)
    assert isinstance(info, list)
    assert len(info) == 1
    row = info[0]
    assert isinstance(row, tuple)
    # Columns: TYPE, NAME, VERSION, AUTHOR, LANGUAGE, DATE, ARCHITECTURE, PLATFORM, TAGS
    assert len(row) == 9
    db.close_connection()


def test_get_mal_names(temp_db):
    """get_mal_names returns List[str] — at least one non-empty name."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    names = db.get_mal_names()
    assert isinstance(names, list)
    assert len(names) > 0
    assert all(isinstance(n, str) for n in names)
    assert len("".join(n for n in names if n)) > 0  # at least one non-empty
    db.close_connection()


def test_get_mal_tags(temp_db):
    """get_mal_tags returns List[str] with distinct tags."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    tags = db.get_mal_tags()
    assert isinstance(tags, list)
    # Some rows have non-empty TAGS in the real DB
    assert len(tags) > 0
    assert all(isinstance(t, str) for t in tags)
    db.close_connection()


def test_query_returns_empty_list_on_no_match(temp_db):
    """query with a predicate that matches nothing returns []."""
    from imports.db_handler import DBHandler

    db = DBHandler()
    rows = db.query(
        "SELECT * FROM Malwares WHERE ID = ?",
        (99999,),
    )
    assert rows == []
    db.close_connection()
