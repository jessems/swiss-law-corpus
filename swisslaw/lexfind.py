"""Cantonal law: every version of every act of the 26 cantons, from LexFind.

LexFind (https://www.lexfind.ch), run by the Institut du Fédéralisme of the University of Fribourg
with the cantons, indexes each canton's systematic collection and keeps a copy (PDF) of every
version it has seen, with the dates that version was in force. Its robots.txt allows all paths.
We read the JSON behind its own front end:

  /api/fe/de/entities                                         the cantons and their ids
  /api/fe/de/entities/<id>/systematics[?tols_for_systematics[]=<node>...]
                                                              the systematic tree, then the acts in it
  /api/fe/de/texts-of-law/<id>/with-version-groups            one act: its versions and their files
  /api/fe/de/entities/<id>/recent-changes                     the canton's latest changes (paginated)
  /tolv/<version id>/<lang>                                   the file of one version in one language

A canton's catalog is refreshed in full every FULL_REFRESH_DAYS; in between, only the acts that
appear in the canton's recent changes are read again.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import time
from collections import defaultdict
from pathlib import Path

from . import convert, net, store, subjects

HOST = "https://www.lexfind.ch"
CANTONS = ["ZH", "BE", "LU", "UR", "SZ", "OW", "NW", "GL", "ZG", "FR", "SO", "BS", "BL", "SH", "AR", "AI",
           "SG", "GR", "AG", "TG", "TI", "VD", "VS", "NE", "GE", "JU"]
NODE_BATCH = 120
FULL_REFRESH_DAYS = 28
CATALOG_COLS = ["key", "number", "title", "in_force", "repealed", "languages", "path"]


def source(ct: str) -> str:
    return f"cantons/{ct.lower()}"


def cache() -> Path:
    return net.cache_dir() / "lexfind"


def get_json(url: str):
    data = net.get(url, accept="application/json")
    if data is None:
        raise RuntimeError(f"LexFind request failed: {url}")
    return json.loads(data)


def entities() -> dict[str, int]:
    p = cache() / "entities.json"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(get_json(f"{HOST}/api/fe/de/entities")))
    return {e["abbreviation"]: e["id"] for e in json.loads(p.read_text())}


def dmy(s: str | None) -> str:
    m = re.fullmatch(r"(\d\d)\.(\d\d)\.(\d{4})", (s or "").strip())
    return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else ""


# ------------------------------------------------------------------------------------------- catalog

def list_acts(ct: str) -> dict[int, dict]:
    """Every act LexFind lists for the canton (in force or not): id -> {number, title, is_active}."""
    eid = entities()[ct]
    tree = get_json(f"{HOST}/api/fe/de/entities/{eid}/systematics")
    nodes = sorted(int(k) for k in tree if k)
    tols: dict[int, dict] = {}
    placed: dict[int, tuple[str, str]] = {}
    for i in range(0, len(nodes), NODE_BATCH):
        q = "&".join(f"tols_for_systematics[]={n}" for n in nodes[i:i + NODE_BATCH])
        part = get_json(f"{HOST}/api/fe/de/entities/{eid}/systematics?active_only=false&{q}")
        for node, v in part.items():
            for t in v.get("tols") or []:
                tols[int(t["id"])] = t
                placed[int(t["id"])] = (t.get("systematic_number") or "", node)
    subjects.save_canton(ct, tree, placed)
    return tols


def tol_path(tid: int) -> Path:
    return cache() / "tol" / f"{tid}.json"


def read_tol(tid: int, refresh: bool) -> dict | None:
    p = tol_path(tid)
    if p.exists() and not refresh:
        return json.loads(p.read_text())
    seed = os.environ.get("SWISSLAW_LEXFIND_SEED")
    if not p.exists() and not refresh and seed and (Path(seed) / "tol" / f"{tid}.json").exists():
        data = (Path(seed) / "tol" / f"{tid}.json").read_bytes()
    else:
        data = net.get(f"{HOST}/api/fe/de/texts-of-law/{tid}/with-version-groups", accept="application/json")
        if data is None:
            return json.loads(p.read_text()) if p.exists() else None
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return json.loads(data)


def recent_changes(ct: str, since: str) -> set[int]:
    """Ids of the acts changed on or after `since` (YYYY-MM-DD), from the canton's change feed."""
    eid = entities()[ct]
    url = f"{HOST}/api/fe/de/entities/{eid}/recent-changes?filter_formless=false"
    ids: set[int] = set()
    for _ in range(200):
        page = get_json(url)
        oldest = "9999"
        for c in page.get("recent_changes") or []:
            d = dmy(c.get("change_date"))
            oldest = min(oldest, d or "0000")
            if d >= since and c.get("text_of_law"):
                ids.add(int(c["text_of_law"]["id"]))
        nxt = page.get("next_batch")
        if not nxt or oldest < since:
            break
        url = nxt if nxt.startswith("http") else HOST + (nxt if nxt.startswith("/") else "/api/fe/de/" + nxt)
    return ids


def versions_of(rec: dict) -> list[dict]:
    """One entry per distinct start date: the version LexFind found last for that date."""
    by_date: dict[str, dict] = {}
    for fam in rec.get("families") or []:
        for grp in fam:
            for v in grp:
                d = dmy(v.get("version_active_since"))
                if not d:
                    continue
                if d not in by_date or int(v["id"]) > int(by_date[d]["id"]):
                    by_date[d] = v
    return [by_date[d] for d in sorted(by_date)]


def repeal_date(rec: dict) -> str:
    if rec.get("is_active"):
        return ""
    vs = [v for fam in rec.get("families") or [] for grp in fam for v in grp]
    ends = [dmy(v.get("version_inactive_since")) for v in vs] + \
           [dmy(v.get("info_badge_date")) for v in vs if v.get("info_badge") == "abrogated"]
    ends = [e for e in ends if e]
    return max(ends) if ends else ""


def safe(number: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", number.strip()) or "_"


def assign_paths(ct: str, acts: list[dict]) -> None:
    """cantons/<ct>/<number>/<lang>.md; acts sharing a number get a subfolder named after their LexFind id."""
    count = defaultdict(int)
    for a in acts:
        count[safe(a["number"])] += 1
    for a in acts:
        n = safe(a["number"])
        a["path"] = f"cantons/{ct.lower()}/{n}" + (f"/lexfind-{a['key'].split('/')[-1]}" if count[n] > 1 else "")


def update_catalog(ct: str, full: bool = False) -> dict:
    """Full refresh: list every act and read every act record. Incremental: read again only the acts
    in the canton's change feed since the last sync; every other act keeps its recorded rows."""
    src = source(ct)
    state = store.load_state().get(src, {})
    last_full = state.get("last_full", "")
    today = dt.date.today()
    full = full or not last_full or (today - dt.date.fromisoformat(last_full)).days >= FULL_REFRESH_DAYS
    cat_path = store.catalog_path(src)
    old_cat = {a["key"]: a for a in store.read_csv(cat_path)}
    listed: dict[int, dict] = {}
    if full:
        listed = list_acts(ct)
        ids = set(listed)
        refresh = ids if last_full else set()       # first run: cached or seeded records are fine
    else:
        since = (dt.date.fromisoformat(state.get("last_sync") or last_full) - dt.timedelta(days=7)).isoformat()
        ids = refresh = recent_changes(ct, since)
    acts = dict(old_cat) if not full else {}
    rows = []
    for tid in sorted(ids):
        rec = read_tol(tid, refresh=tid in refresh)
        if rec is None:
            if f"{ct.lower()}/{tid}" in old_cat:
                acts[f"{ct.lower()}/{tid}"] = old_cat[f"{ct.lower()}/{tid}"]
            continue
        key = f"{ct.lower()}/{tid}"
        number = (rec.get("systematic_number") or listed.get(tid, {}).get("systematic_number") or "").strip()
        vs = versions_of(rec)
        title = re.sub(r"\s+", " ", (vs[-1].get("title") if vs else "") or listed.get(tid, {}).get("title") or "").strip()
        langs = sorted({u["language"] for v in vs for u in v.get("dtah_urls") or []})
        acts[key] = {"key": key, "number": number, "title": title, "in_force": "yes" if rec.get("is_active") else "no",
                     "repealed": repeal_date(rec), "languages": " ".join(langs)}
        for v in vs:
            for u in v.get("dtah_urls") or []:
                rows.append({"key": key, "version": str(v["id"]), "date": dmy(v["version_active_since"]),
                             "lang": u["language"], "title": re.sub(r"\s+", " ", v.get("title") or "").strip(),
                             "url": HOST + u["url"], "format": ""})
    if full and old_cat and len(acts) < 0.8 * len(old_cat):
        raise RuntimeError(f"{ct}: catalog shrank from {len(old_cat)} to {len(acts)} acts; not saved")
    act_list = list(acts.values())
    assign_paths(ct, act_list)
    store.write_csv(cat_path, act_list, CATALOG_COLS, key=lambda a: a["key"])
    reread = {r["key"] for r in rows}
    old = {(r["key"], r["version"], r["lang"]): r for r in store.load_versions(src)}
    out, added = [], 0
    for r in rows:
        o = old.pop((r["key"], r["version"], r["lang"]), None)
        if o is None:
            r["state"] = "pending"
            added += 1
            out.append(r)
        else:
            out.append(o)
    # acts not read again keep their rows; a fetched version that vanished from a re-read act is kept too
    # (its text existed and is in the history), unfetched ones are dropped
    out += [r for r in old.values() if (r["key"] not in reread and r["key"] in acts) or r.get("state") == "ok"]
    store.save_versions(src, out)
    st = store.load_state()
    if full:
        st.setdefault(src, {})["last_full"] = today.isoformat()
    store.save_state(st)
    return {"acts": len(act_list), "versions": len(out), "new_versions": added, "full": full, "reread": len(refresh)}


# --------------------------------------------------------------------------------------------- fetch

def fetch_one(row: dict, act: dict, blobs: store.BlobWriter) -> None:
    data = net.get(row["url"], accept="application/pdf,*/*")
    row["fetched"] = dt.date.today().isoformat()
    if data is None:
        row["state"] = "failed"
        return
    kind = convert.sniff(data)
    try:
        if kind == "pdf":
            body = convert.pdf_to_text(data)
        elif kind in ("html", "xml"):
            body = convert.html_to_text(data)
        else:
            row["state"] = "failed"
            return
    except Exception:  # noqa: BLE001
        row["state"] = "failed"
        return
    if not body.strip():
        row["state"] = "absent"      # a scan without a text layer: nothing to put in the corpus
        row["format"] = kind
        return
    ct = row["key"].split("/")[0].upper()
    doc = store.document({
        "jurisdiction": ct, "number": act.get("number", ""), "title": row.get("title") or act.get("title", ""),
        "lang": row["lang"], "version": row["date"], "source": row["url"],
        "lexfind": f"{HOST}/fe/de/tol/{row['key'].split('/')[-1]}", "format": kind}, body)
    row.update(state="ok", format=kind, blob=blobs.write(doc), sha256=hashlib.sha256(data).hexdigest())


def catalog_by_key(ct: str) -> dict[str, dict]:
    return {a["key"]: a for a in store.read_csv(store.catalog_path(source(ct)))}
