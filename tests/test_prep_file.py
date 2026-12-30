"""Tests for prep_file — prepare_file creates OUTPUT dir with zip, .sha256, .md5, .pass."""
import os
import shutil
from pathlib import Path

from prep_file import prepare_file


def _run(tmp_path: Path, filename: str = "sample.txt") -> Path:
    """Run prepare_file inside tmp_path and return the OUTPUT dir path."""
    sample_out = tmp_path / filename
    sample_out.write_text("hello world\n")

    _cwd = os.getcwd()
    try:
        os.chdir(str(tmp_path))
        prepare_file(sample_out)
        return tmp_path / "OUTPUT"
    finally:
        os.chdir(_cwd)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_prepare_file_creates_output_dir():
    """prepare_file creates an OUTPUT folder in the working directory."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        out_dir = _run(tmp)
        assert out_dir.exists()
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def test_prepare_file_creates_zip():
    """prepare_file produces a .zip file in OUTPUT/."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        out_dir = _run(tmp)
        zips = list(out_dir.glob("sample.txt.zip"))
        assert len(zips) == 1
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def test_prepare_file_creates_sha256():
    """prepare_file creates a .sha256 file whose content is exactly 64 hex chars."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        out_dir = _run(tmp)
        sha_files = list(out_dir.glob("sample.txt.sha256"))
        assert len(sha_files) == 1
        content = sha_files[0].read_text().strip()
        assert len(content) == 64
        int(content, 16)
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def test_prepare_file_creates_md5():
    """prepare_file creates a .md5 file with the correct hash."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        out_dir = _run(tmp)

        md_files = list(out_dir.glob("sample.txt.md5"))
        assert len(md_files) == 1
        content = md_files[0].read_text().strip()
        assert len(content) == 32
        int(content, 16)

        zip_path = out_dir / "sample.txt.zip"
        actual_md5 = __import__("hashlib").md5(zip_path.read_bytes()).hexdigest()
        assert content == actual_md5
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def test_prepare_file_creates_pass():
    """prepare_file creates a .pass file containing the password."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        out_dir = _run(tmp)
        pass_files = list(out_dir.glob("sample.txt.pass"))
        assert len(pass_files) == 1
        content = pass_files[0].read_text()
        assert "infected" in content
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def test_prepare_file_no_dot_sha():
    """prepare_file does NOT create a .sha file (only .sha256)."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        out_dir = _run(tmp)
        sha_files = list(out_dir.glob("sample.txt.sha"))
        assert len(sha_files) == 0, f"Unexpected .sha files: {sha_files}"
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)


def test_prepare_file_no_stray_output_in_repo():
    """Verify that prep_file does NOT leave OUTPUT/ in the repo root."""
    tmp = Path(__import__("tempfile").mkdtemp())
    try:
        _run(tmp)
        # After running prepare_file inside tmp, verify no stray OUTPUT/ in cwd
        assert not (Path(os.getcwd()) / "OUTPUT").exists(), "Stray OUTPUT/ in repo root!"
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)
