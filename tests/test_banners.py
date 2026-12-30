"""The five CLI banners must render exactly as they did before the overhaul."""
import hashlib
import random
import runpy

import pytest

GLOBALS = "imports/globals.py"
# SHA-256 of each banner as rendered at commit 0ae941b
EXPECTED = {
    1: "58d52e2fe7594d4af4856a3b6d6288bad8456b6fed95bd467612c6fe8e850792",
    2: "6567da5ca67311f714fa1490fbb84db3119df374e076e8a94d5bc3a37ec10ac5",
    3: "003e9ce1fcf01f0dfd7bbeb0550f566896e8f4b681df3c4317c971026af8a287",
    4: "8969d3ed2bf650c5f721a15f096ac38aa354bc5198ddbead82d64d89f3866dd1",
    5: "0fdea880a11a06fba6c74c727ee86d83cb7219a7755b32382f30bdee74eb341a",
}


def _render(screen, monkeypatch):
    monkeypatch.setattr(random, "randrange", lambda *args: screen)
    cls = runpy.run_path(GLOBALS)["vars"]
    # Version and DB version change between releases; the art must not.
    return cls.maldb_banner.replace(cls.db_ver, "<db>").replace(cls.version, "<version>")


@pytest.mark.parametrize("screen,digest", sorted(EXPECTED.items()))
def test_banner_unchanged(screen, digest, monkeypatch):
    banner = _render(screen, monkeypatch)
    assert hashlib.sha256(banner.encode()).hexdigest() == digest
