"""How each jurisdiction orders its laws: the chapters of its systematic collection, and which act is in which.

data/subjects/<source>.json   {"chapters": [{"id", "title", "parts": [[id, title], ...]}, ...], "acts": {key: [chapter, part]}}
                              Official titles. Cantons: the tree LexFind shows, saved at every full catalog refresh.
                              Federal: the Fedlex taxonomy (`python3 -m swisslaw subjects`).
data/subjects/english.json    our short English names of the cantonal chapters, by source and chapter id (kept by hand)

An act's number starts with the id of its chapter and part, so its place follows from the number. `acts` holds only
the exceptions (all of Lucerne, whose volumes are not part of the number; a few elsewhere).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import store

NONE = (-1, -1)


def path(src: str) -> Path:
    return store.DATA / "subjects" / f"{src}.json"


def norm(number: str) -> str:
    return re.sub(r"[\s_]+", " ", number or "").strip().rstrip(".")


def _index(chapters: list[dict]) -> dict[str, tuple[int, int]]:
    ids = {}
    for c, ch in enumerate(chapters):
        for p, (pid, _) in enumerate(ch["parts"]):
            ids.setdefault(norm(pid), (c, p))
        ids[norm(ch["id"])] = (c, -1)
    return ids


def by_number(ids: dict[str, tuple[int, int]], number: str) -> tuple[int, int]:
    """(chapter, part) whose id is the longest beginning of the number."""
    x = norm(number)
    return next((ids[norm(x[:i])] for i in range(len(x), 0, -1) if norm(x[:i]) in ids), NONE)


def load(src: str) -> dict:
    p = path(src)
    return json.loads(p.read_text()) if p.exists() else {"chapters": [], "acts": {}}


def placer(src: str, tree: dict | None = None):
    """A function act -> (chapter, part); -1 where unknown."""
    tree = tree or load(src)
    ids, special = _index(tree["chapters"]), tree["acts"]

    def place(act: dict) -> tuple[int, int]:
        at = special.get(act["key"])
        return tuple(at) if at else by_number(ids, act.get("sr") or act.get("number") or "")
    return place


def english(src: str) -> dict[str, str]:
    return json.loads((store.DATA / "subjects" / "english.json").read_text()).get(src, {})


def save(src: str, chapters: list[dict], acts: dict | None = None) -> None:
    p = path(src)
    p.parent.mkdir(parents=True, exist_ok=True)
    def lines(xs) -> str:
        return ",\n".join(xs)
    p.write_text('{"chapters": [\n' + lines(json.dumps(c, ensure_ascii=False) for c in chapters) + '\n],\n"acts": {\n'
                 + lines(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in sorted((acts or {}).items())) + "\n}}\n")


def save_canton(ct: str, tree: dict, placed: dict[int, tuple[str, int]]) -> None:
    """From LexFind's tree {node id: {identifier, title, parent, children}} and {act id: (number, node id)}."""
    def title(n: dict) -> str:
        t = re.sub(r"\s+", " ", n["title"] or "").strip()
        return t.capitalize() if t.isupper() else t
    chapters, where = [], {}

    def mark(node: str, at: tuple[int, int]) -> None:
        where[node] = at
        for c in tree[node].get("children") or []:
            mark(str(c), at)
    for c, root in enumerate(tree.get("", {}).get("children") or []):
        node = tree[str(root)]
        kids = [str(k) for k in node.get("children") or []]
        chapters.append({"id": node["identifier"], "title": title(node),
                         "parts": [[tree[k]["identifier"], title(tree[k])] for k in kids]})
        where[str(root)] = (c, -1)
        for p, k in enumerate(kids):
            mark(k, (c, p))
    if not chapters:
        return
    ids = _index(chapters)
    acts = {f"{ct.lower()}/{tid}": list(where[str(node)]) for tid, (number, node) in placed.items()
            if str(node) in where and by_number(ids, number) != where[str(node)]}
    save(f"cantons/{ct.lower()}", chapters, acts)


def save_federal(rows: list[dict]) -> None:
    """From the Fedlex taxonomy: rows of notation n, label l, language g. English where Fedlex has it, else German."""
    t: dict[str, dict[str, str]] = {}
    for r in rows:
        t.setdefault(r["n"], {})[r["g"]] = r["l"].strip()
    name = {n: v.get("en") or v["de"] for n, v in t.items() if "en" in v or "de" in v}
    top = sorted((n for n in name if re.fullmatch(r"(0\.)?\d", n)), key=lambda n: (n.startswith("0."), n))
    save("fedlex", [{"id": n, "title": name[n], "parts": [[m, name[m]] for m in sorted(name) if len(m) == len(n) + 1 and m.startswith(n)]}
                    for n in top])
