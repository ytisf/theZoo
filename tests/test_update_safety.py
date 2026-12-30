"""The updater must request repository URLs and never lose the live database."""
import io
from unittest.mock import patch

import pytest

from imports import globals as g
from imports.update_handler import Updater

BASE = "https://github.com/ytisf/theZoo/raw/master/"


class _Response(io.BytesIO):
    def __init__(self, data, length=None):
        super().__init__(data)
        self.length = len(data) if length is None else length

    def info(self):
        return {"Content-Length": str(self.length)}


@pytest.fixture()
def live(tmp_path, temp_db, monkeypatch):
    ver = tmp_path / "db.ver"
    ver.write_text("OLD")
    monkeypatch.setattr(g.vars, "maldb_ver_file", str(ver))
    with open(temp_db, "rb") as f:
        return tmp_path, temp_db, f.read(), ver


def _update(*responses):
    with patch("imports.update_handler.urlopen", side_effect=list(responses)) as opened:
        result = Updater().update_db("OLD")
    return result, [c.args[0] for c in opened.call_args_list]


def _assert_untouched(live):
    tmp_path, db, original, ver = live
    with open(db, "rb") as f:
        assert f.read() == original
    assert ver.read_text() == "OLD"
    assert not list(tmp_path.glob("*.db.tmp"))


def test_urls_use_repository_paths(live):
    _, urls = _update(_Response(b"NEW"), _Response(live[2]))
    assert urls == [BASE + "conf/db.ver", BASE + "conf/maldb.db"]


def test_failed_swap_keeps_database(live):
    with patch("os.replace", side_effect=OSError("cross-device link")):
        result, _ = _update(_Response(b"NEW"), _Response(b"new database"))
    assert result is False
    _assert_untouched(live)


def test_truncated_download_keeps_database(live):
    result, _ = _update(_Response(b"NEW"), _Response(b"half", length=4096))
    assert result is False
    _assert_untouched(live)
