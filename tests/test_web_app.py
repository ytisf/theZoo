"""The dashboard must find sample files, follow row selection and name itself."""
import sqlite3
from types import SimpleNamespace

import pytest

pytest.importorskip("streamlit")

import theZoo_streamlit as app  # noqa: E402


def _event(rows):
    return SimpleNamespace(selection=SimpleNamespace(rows=rows))


def test_selected_row():
    page = [("a",), ("b",)]
    assert app._selected_row(_event([1]), page) == ("b",)
    assert app._selected_row(_event([]), page) is None
    assert app._selected_row(_event([5]), page) is None


def test_finds_files_inside_sample_folder(tmp_path):
    folder = tmp_path / "Some.Sample"
    folder.mkdir()
    for suffix in (".zip", ".pass", ".sha256", ".md5"):
        (folder / ("Some.Sample" + suffix)).write_text("x")
        assert app._sample_file(str(folder), suffix) == folder / ("Some.Sample" + suffix)


def test_falls_back_only_when_unambiguous(tmp_path):
    (tmp_path / "other.zip").write_text("x")
    assert app._sample_file(str(tmp_path), ".zip") == tmp_path / "other.zip"
    (tmp_path / "second.zip").write_text("x")
    assert app._sample_file(str(tmp_path), ".zip") is None


def test_real_database_entries_resolve():
    with sqlite3.connect("file:conf/maldb.db?mode=ro", uri=True) as db:
        locations = [r[0] for r in db.execute("SELECT LOCATION FROM Malwares")]
    present = [loc for loc in locations if (app.REPO_ROOT / loc).is_dir()]
    found = [loc for loc in present if app._sample_file(loc, ".zip")]
    assert present
    assert len(found) >= len(present) - 1  # one sample ships as a split archive


def test_banner_spells_thezoo():
    # figlet "standard" rendering of "theZoo"
    assert "| |_| |__   __|__  /___   ___" in app.BANNER
    assert "| __| '_ \\ / _ \\/ // _ \\ / _ \\" in app.BANNER


def test_filters_and_search_combine():
    rows = [{"NAME": "ZeuS", "TYPE": "botnet"}, {"NAME": "Zeus", "TYPE": "trojan"}]
    assert app._filtered(rows, "zeus", {"TYPE": ["trojan"]}) == [rows[1]]
    assert app._filtered(rows, "", {"TYPE": []}) == rows
