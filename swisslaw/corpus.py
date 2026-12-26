"""Read the corpus: the act catalog, the versions of an act, and its text on a given day.

For projects that import this package (lean-swiss-law does, as a git submodule):

    from swisslaw import corpus
    corpus.find("CH", "101")                     # catalog row of the Federal Constitution
    corpus.versions("ZH", "131.1")               # [(date, version, langs), ...] oldest first
    corpus.text("CH", "101", "de")               # Markdown of today's version
    corpus.text("BE", "101.1", "fr", on="2015-06-30")

Texts are read from the `laws` branch of the repository at SWISSLAW_ROOT (default: this checkout).
Fetch it with `git fetch origin laws:laws` once; nothing here touches the network.
"""
from __future__ import annotations

import datetime as dt
from functools import lru_cache

from . import fedlex, lexfind, store

BRANCH = "laws"


def _source(jurisdiction: str) -> str:
    j = jurisdiction.upper()
    if j in ("CH", "FEDERAL", "BUND"):
        return fedlex.SOURCE
    if j not in lexfind.CANTONS:
        raise KeyError(f"unknown jurisdiction {jurisdiction!r}")
    return lexfind.source(j)


@lru_cache(maxsize=None)
def catalog(jurisdiction: str) -> tuple[dict, ...]:
    return tuple(store.read_csv(store.catalog_path(_source(jurisdiction))))


def find(jurisdiction: str, number: str) -> list[dict]:
    """Catalog rows with this SR / systematic number (several when an old and a new act share it),
    the act in force first."""
    col = "sr" if _source(jurisdiction) == fedlex.SOURCE else "number"
    rows = [a for a in catalog(jurisdiction) if a.get(col) == number]
    return sorted(rows, key=lambda a: a.get("in_force") != "yes")


@lru_cache(maxsize=None)
def _versions(source: str) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in store.load_versions(source):
        out.setdefault(r["key"], []).append(r)
    return out


def versions(jurisdiction: str, number: str) -> list[tuple[str, str, tuple[str, ...]]]:
    """(date the version applies from, version id, languages with text) of the act in force with
    this number (else the most recent one), oldest first."""
    acts = find(jurisdiction, number)
    if not acts:
        return []
    by: dict[tuple, set] = {}
    for r in _versions(_source(jurisdiction)).get(acts[0]["key"], []):
        if r.get("state") == "ok":
            by.setdefault((r["date"], r["version"]), set()).add(r["lang"])
    return [(d, v, tuple(sorted(ls))) for (d, v), ls in sorted(by.items())]


def commit_on(day: str) -> str | None:
    """The last commit of the `laws` branch dated on or before `day` (YYYY-MM-DD)."""
    until = (dt.date.fromisoformat(day) + dt.timedelta(days=1)).isoformat()
    out = store.git("rev-list", "-1", f"--before={until}T00:00:00+0100", BRANCH, check=False).decode().strip()
    return out or None


def text(jurisdiction: str, number: str, lang: str, on: str | None = None) -> str | None:
    """The Markdown of the act (front matter included) in `lang`, as it stood on `on` (default: the
    tip of the branch, i.e. the latest version recorded). None if there is no such text."""
    acts = find(jurisdiction, number)
    if not acts:
        return None
    rev = commit_on(on) if on else BRANCH
    if rev is None:
        return None
    for a in acts:
        data = store.git("show", f"{rev}:{a['path']}/{lang}.md", check=False)
        if data:
            return data.decode("utf-8")
    return None
