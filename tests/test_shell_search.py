"""The shell's `search` command matches the way the command-line flags do."""
import pytest

from imports.manysearches import MuchSearch
from imports.terminal_handler import Controller


@pytest.fixture()
def search(temp_db):
    return MuchSearch()


@pytest.mark.parametrize("words,flags", [
    (["zeus"], {"search": ["zeus"]}),
    (["zeus", "trojan"], {"search": ["zeus"], "types": ["trojan"]}),
    (["ZEUS", "Botnet"], {"search": ["zeus"], "types": ["botnet"]}),
    (["c"], {"languages": ["c"]}),
    (["c++", "worm"], {"languages": ["cpp"], "types": ["worm"]}),
    (["tool"], {"types": ["tool"]}),
    (["worm", "trojan"], {"types": ["worm", "trojan"]}),
])
def test_words_match_like_flags(search, words, flags):
    assert search.find_words(words) == search.find(**flags)


def test_architecture_and_platform_words(search):
    rows = search.find_words(["x64", "win32"])
    assert rows and {(r[3], r[4]) for r in rows} == {("x64", "win32")}


@pytest.mark.parametrize("command,expected", [
    ("search zeus botnet", "Total records found"),
    ("search  zeus   trojan", "No malware matched"),
    ("search", "Usage: search"),
])
def test_shell_command(temp_db, capsys, command, expected):
    Controller().actOnCommand(command)
    assert expected in capsys.readouterr().out
