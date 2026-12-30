"""Nothing published should name a sample source or carry Finder files."""
import sqlite3
import subprocess


def test_database_names_no_sample_sources():
    with sqlite3.connect("file:conf/maldb.db?mode=ro", uri=True) as db:
        text = " ".join(str(v) for row in db.execute("SELECT * FROM Malwares")
                        for v in row).lower()
    for source in ("otx", "alienvault", "virustotal", "malwarebazaar"):
        assert source not in text


def test_no_ds_store_tracked():
    tracked = subprocess.check_output(["git", "ls-files"], text=True)
    assert ".DS_Store" not in tracked


def test_ds_store_ignored_at_any_depth():
    subprocess.check_call(["git", "check-ignore", "-q", "any/depth/.DS_Store"])
