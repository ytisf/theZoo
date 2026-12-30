import os
import shutil
import tempfile
import zipfile
import pytest


@pytest.fixture()
def temp_db(tmp_path):
    """Create a temporary copy of conf/maldb.db and monkeypatch globals.vars.db_path.

    Restores the original path after each test so the real DB is never touched.
    """
    from imports import globals

    orig = globals.vars.db_path
    db_copy = str(tmp_path / "malware.db")
    shutil.copy2("conf/maldb.db", db_copy)
    globals.vars.db_path = db_copy
    yield db_copy
    globals.vars.db_path = orig


@pytest.fixture()
def sample_artifact_dir(tmp_path):
    """Create a temporary directory with sample artifact files (.sha256, .md5, .pass, .zip)."""
    (tmp_path / "sample").touch()  # tiny plain file

    sha256_content = "a" * 64 + "\n"
    (tmp_path / "sample.sha256").write_text(sha256_content)

    md5_content = "b" * 32 + "\n"
    (tmp_path / "sample.md5").write_text(md5_content)

    (tmp_path / "sample.pass").write_text("infected\n")

    zip_path = tmp_path / "sample.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("readme.txt", "hello")

    yield str(tmp_path)
    shutil.rmtree(str(tmp_path), ignore_errors=True)
