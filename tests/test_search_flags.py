"""Command-line search flags filter exactly and combine with each other."""
import sys
from unittest.mock import patch

import pytest

from imports.manysearches import MuchSearch


@pytest.fixture()
def search(temp_db):
    return MuchSearch()


def test_search_and_type_both_apply(search):
    zeus = search.find(search=["zeus"])
    assert zeus and all("zeus" in r[5].lower() for r in zeus)
    assert search.find(search=["zeus"], types=["botnet"]) == zeus
    assert search.find(search=["zeus"], types=["trojan"]) == []


def test_language_matches_whole_entries(search):
    found = {r[2].lower() for r in search.find(languages=["c"])}
    assert "c" in found
    assert not found & {"c#", "cpp", "c++"}
    assert "c++" in {r[2].lower() for r in search.find(languages=["cpp"])}


def test_every_type_in_database_is_searchable(search):
    assert {r[1] for r in search.find(types=["tool"])} == {"tool"}


def test_repeated_flags(search):
    trojans, worms = search.find(types=["trojan"]), search.find(types=["worm"])
    assert len(search.find(types=["trojan", "worm"])) == len(trojans) + len(worms)
    assert len(search.find(search=["zeus", "vm"])) < len(search.find(search=["zeus"]))


def test_freestyle_narrows_other_flags(search):
    both = search.find(types=["trojan"], freestyle=["win32"])
    assert both and len(both) < len(search.find(types=["trojan"]))
    assert search.find(types=["trojan"], freestyle=["nothing-matches-this"]) == []


def test_command_line_combines_flags(temp_db, capsys, monkeypatch):
    import theZoo

    monkeypatch.setattr(sys, "argv", ["theZoo.py", "-s", "zeus", "-t", "trojan"])
    with patch("imports.eula_handler.EULA.check_eula_file", return_value=1):
        with pytest.raises(SystemExit):
            theZoo.main()
    assert "No malware matched" in capsys.readouterr().out
