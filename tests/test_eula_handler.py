"""Tests for imports/eula_handler — check_eula_file returns 1 when file exists, 0 otherwise."""
import os
from pathlib import Path


def test_check_eula_file_returns_1_when_exists(tmp_path):
    """EULA().check_eula_file() returns 1 when the eula file exists."""
    from imports.eula_handler import EULA
    from imports import globals as glib

    orig_eula = glib.vars.eula_file
    new_eula = str(tmp_path / "eula.txt")
    # Create the marker file
    Path(new_eula).write_text("accepted\n")

    try:
        glib.vars.eula_file = new_eula
        eula = EULA()
        result = eula.check_eula_file()
        assert result == 1
    finally:
        glib.vars.eula_file = orig_eula


def test_check_eula_file_returns_0_when_missing(tmp_path):
    """EULA().check_eula_file() returns 0 when the eula file does not exist."""
    from imports.eula_handler import EULA
    from imports import globals as glib

    orig_eula = glib.vars.eula_file
    new_eula = str(tmp_path / "eula_missing.txt")
    # Do NOT create the file — it should not exist

    try:
        glib.vars.eula_file = new_eula
        eula = EULA()
        result = eula.check_eula_file()
        assert result == 0
    finally:
        glib.vars.eula_file = orig_eula


def test_check_eula_no_side_effects(tmp_path):
    """check_eula_file does not create or modify files other than the eula marker."""
    from imports.eula_handler import EULA
    from imports import globals as glib

    orig_eula = glib.vars.eula_file
    new_eula = str(tmp_path / "eula_check.txt")
    tmp_path.joinpath("other.txt").write_text("keep me\n")

    try:
        glib.vars.eula_file = new_eula
        eula = EULA()
        result = eula.check_eula_file()
        assert result == 0  # file doesn't exist

        # Verify no side effects on other files
        assert tmp_path.joinpath("other.txt").read_text() == "keep me\n"
    finally:
        glib.vars.eula_file = orig_eula
