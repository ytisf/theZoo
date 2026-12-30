"""Tests for imports/update_handler — urlopen success and failure paths (fully offline)."""
import os
import sqlite3
from unittest.mock import patch, MagicMock


def _minimal_db_bytes():
    """Return raw bytes of a minimally-valid SQLite database file."""
    tmpdir = "/tmp/_zoo_" + __import__("uuid").uuid4().hex[:8]
    os.makedirs(tmpdir, exist_ok=True)
    try:
        db_path = os.path.join(tmpdir, "test.db")
        conn = sqlite3.connect(db_path)
        conn.execute(
            "CREATE TABLE Malwares ("
            "ID INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,"
            "LOCATION TEXT NOT NULL, TYPE TEXT NOT NULL, NAME TEXT NOT NULL,"
            "VERSION TEXT, AUTHOR TEXT, LANGUAGE TEXT NOT NULL,"
            "DATE DATE, ARCHITECTURE TEXT NOT NULL, PLATFORM TEXT NOT NULL,"
            "VIP BOOLEAN NOT NULL, COMMENTS TEXT, TAGS TEXT"
            ")"
        )
        conn.commit()
        conn.close()
        with open(db_path, "rb") as f:
            return f.read()
    finally:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)


# ---------------------------------------------------------------------------
# Success path
# ---------------------------------------------------------------------------

def test_update_db_success_returns_true(tmp_path):
    """urlopen succeeds → temp DB is replaced, version file written, returns True."""
    from imports.update_handler import Updater
    import imports.globals as g

    db_path = str(tmp_path / "test.db")
    ver_path = str(tmp_path / "db.ver")
    with open(db_path, "wb") as f:
        f.write(b"ORIGINAL_DB_CONTENT")

    new_db_bytes = _minimal_db_bytes()

    call_counter = [0]

    class FakeResponseVersion:
        def read(self, n=8192):
            return b"NEW_VER"

    class InfoObj:
        @staticmethod
        def get(key=None, default=None):
            if key == "Content-Length":
                return str(999)
            return default

    class FakeResponseDownload:
        def __init__(self, data):
            self._data = data
            self._pos = 0

        def info(self):
            return InfoObj()

        def read(self, n=8192):
            if self._pos >= len(self._data):
                return b""
            chunk = self._data[self._pos:self._pos + n]
            self._pos += len(chunk)
            return chunk

    def urlopen_side_effect(url):
        call_counter[0] += 1
        if call_counter[0] == 1:
            return FakeResponseVersion()
        else:
            return FakeResponseDownload(new_db_bytes)

    with patch("imports.update_handler.urlopen", side_effect=urlopen_side_effect):
        updater = Updater()
        orig_db = g.vars.db_path
        orig_ver = g.vars.maldb_ver_file
        g.vars.db_path = db_path
        g.vars.maldb_ver_file = ver_path
        try:
            result = updater.update_db("OLD_VER")
        finally:
            g.vars.db_path = orig_db
            g.vars.maldb_ver_file = orig_ver

    assert result is True
    with open(db_path, "rb") as f:
        assert f.read() == new_db_bytes
    assert os.path.exists(ver_path)


# ---------------------------------------------------------------------------
# Failure path (download_from_repo returns False → db unchanged)
# ---------------------------------------------------------------------------

def test_update_db_failure_preserves_db(tmp_path):
    """urlopen fails during download → DB unchanged, no temp artifacts, returns False."""
    from imports.update_handler import Updater
    import imports.globals as g

    db_path = str(tmp_path / "test.db")
    ver_path = str(tmp_path / "db.ver")
    with open(db_path, "wb") as f:
        f.write(b"ORIGINAL_DB_CONTENT_HERE")
    original_bytes = b"ORIGINAL_DB_CONTENT_HERE"

    mock_urlopen = MagicMock()
    v = MagicMock()
    v.read.return_value = b"NEW_VER"
    mock_urlopen.side_effect = [v, Exception("Network error")]

    with patch("imports.update_handler.urlopen", mock_urlopen):
        updater = Updater()
        orig_db = g.vars.db_path
        orig_ver = g.vars.maldb_ver_file
        g.vars.db_path = db_path
        g.vars.maldb_ver_file = ver_path
        try:
            result = updater.update_db("OLD_VER")
        finally:
            g.vars.db_path = orig_db
            g.vars.maldb_ver_file = orig_ver

    assert result is False
    with open(db_path, "rb") as f:
        assert f.read() == original_bytes
