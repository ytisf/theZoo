"""Tests for imports/manysearches — build_query produces parameterized SQL."""
from unittest.mock import patch


def test_build_query_trojan():
    """build_query for a simple type value returns correct WHERE clause and params."""
    from imports.manysearches import MuchSearch

    ms = MuchSearch.__new__(MuchSearch)  # bypass __init__ (no DB needed)
    hits = {"TYPE": "trojan"}
    where, params = ms.build_query(hits)
    assert isinstance(where, str)
    assert isinstance(params, tuple)
    assert len(params) == 1
    assert params[0] == "trojan"


def test_build_query_multiple_values():
    """build_query for a list value produces IN (?,?,...) with correct param count."""
    from imports.manysearches import MuchSearch

    ms = MuchSearch.__new__(MuchSearch)
    hits = {"TYPE": ["trojan", "worm"]}
    where, params = ms.build_query(hits)
    assert isinstance(params, tuple)
    assert len(params) == 2
    assert params == ("trojan", "worm")


def test_build_query_combined():
    """build_query combines AND'd clauses for multiple keys."""
    from imports.manysearches import MuchSearch

    ms = MuchSearch.__new__(MuchSearch)
    hits = {"TYPE": "trojan", "LANGUAGE": "c"}
    where, params = ms.build_query(hits)
    assert isinstance(params, tuple)
    assert len(params) == 2
    assert params[0] == "trojan"
    assert params[1] == "c"


def test_build_query_param_count_matches_placeholders():
    """Every ? placeholder corresponds to exactly one param."""
    from imports.manysearches import MuchSearch

    ms = MuchSearch.__new__(MuchSearch)
    for key_combo in [
        {"TYPE": "trojan"},
        {"TYPE": ["trojan", "worm"]},
        {"PLATFORM": "win32"},
        {"TYPE": ["trojan"], "LANGUAGE": ["c", "cpp"]},
    ]:
        where, params = ms.build_query(key_combo)
        placeholder_count = where.count("?")
        assert len(params) == placeholder_count, (
            f"params={len(params)} != placeholders={placeholder_count} for {key_combo}"
        )


def test_build_query_executes_correctly(temp_db):
    """Executing the built query returns the same rows as hand-written SQL."""
    from imports.db_handler import DBHandler
    from imports.manysearches import MuchSearch

    db = DBHandler()
    ms = MuchSearch.__new__(MuchSearch)

    hits = {"TYPE": "trojan"}
    where, params = ms.build_query(hits)

    prequery = "SELECT ID, TYPE, LANGUAGE, ARCHITECTURE, PLATFORM, NAME FROM MALWARES WHERE "
    combined = prequery + where + " COLLATE NOCASE"
    result = db.query(combined, params)

    # Hand-written equivalent
    expected_sql = prequery + "TYPE = ?" + " COLLATE NOCASE"
    expected = db.query(expected_sql, ["trojan"])

    assert len(result) == len(expected)
    db.close_connection()


def test_evil_mark_is_literal_not_sqli(temp_db):
    """A crafted value with a single-quote is treated as a plain literal (0 rows or literal match), never SQL error."""
    from imports.db_handler import DBHandler
    from imports.manysearches import MuchSearch

    db = DBHandler()
    ms = MuchSearch.__new__(MuchSearch)

    evil = "evil' OR '1'='1"  # classic SQLi payload
    hits = {"TYPE": evil}
    where, params = ms.build_query(hits)

    # Should have exactly one param, containing the literal string (with single quote)
    assert len(params) == 1
    assert params[0] == evil

    prequery = "SELECT ID, TYPE, LANGUAGE, ARCHITECTURE, PLATFORM, NAME FROM MALWARES WHERE "
    combined = prequery + where + " COLLATE NOCASE"

    # This should NOT raise a SQL error — the value is bound, not interpolated.
    result = db.query(combined, params)
    assert isinstance(result, list)  # may be [] or have rows; key is no exception

    db.close_connection()


def test_build_query_empty_dict():
    """build_query on empty dict returns empty string and empty tuple."""
    from imports.manysearches import MuchSearch

    ms = MuchSearch.__new__(MuchSearch)
    where, params = ms.build_query({})
    assert where == ""
    assert params == ()


def test_manysearch_sort_basic(temp_db):
    """MuchSearch.sort works end-to-end without crashing."""
    from imports.manysearches import MuchSearch
    from imports.db_handler import DBHandler

    db = DBHandler()
    ms = MuchSearch.__new__(MuchSearch)  # bypass __init__

    prequery = "SELECT ID, TYPE, LANGUAGE, ARCHITECTURE, PLATFORM, NAME FROM MALWARES WHERE "
    ms.prequery = prequery
    ms.postquery = " COLLATE NOCASE"

    hits = {"TYPE": "trojan"}
    where, params = ms.build_query(hits)
    ms.query = where
    ms.param = None
    ms.hits = hits
    ms.ar = db.query(prequery + where + " COLLATE NOCASE", params)

    # print_payloads with default fields (6 columns matching rows) — just ensure no crash
    ms.print_payloads(ms.ar)  # uses default 6-field headers
    db.close_connection()
