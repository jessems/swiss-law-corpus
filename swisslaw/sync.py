"""Sync: refresh a source's catalog, fetch the versions not yet recorded, record what changed.

Each source has its own schedule (data/schedule.json: run every N days). `sync --due` runs the
sources whose turn it is, within a time budget, so one scheduled job can work through the backlog
over several runs: progress is saved every SAVE_EVERY fetches and at the end.
"""
from __future__ import annotations

import datetime as dt
import json
import time

from . import fedlex, lexfind, store

SAVE_EVERY = 200
MAX_TRIES = 3
DEFAULT_SCHEDULE = {"fedlex": {"every_days": 1}} | {lexfind.source(ct): {"every_days": 7} for ct in lexfind.CANTONS}


def all_sources() -> list[str]:
    return [fedlex.SOURCE] + [lexfind.source(ct) for ct in lexfind.CANTONS]


def schedule() -> dict:
    p = store.DATA / "schedule.json"
    return json.loads(p.read_text()) if p.exists() else DEFAULT_SCHEDULE


def due(today: dt.date | None = None) -> list[str]:
    today = today or dt.date.today()
    st = store.load_state()
    out = []
    for src, cfg in schedule().items():
        last = st.get(src, {}).get("last_sync")
        if not last or (today - dt.date.fromisoformat(last)).days >= int(cfg.get("every_days", 7)):
            out.append(src)
    return out


def update_catalog(src: str, full: bool = False) -> dict:
    if src == fedlex.SOURCE:
        return fedlex.update_catalog()
    return lexfind.update_catalog(src.split("/")[1].upper(), full=full)


def fetch_order(rows: list[dict]) -> list[dict]:
    """The latest version of each act and language first (today's law), then older ones, newest first."""
    latest: dict[tuple, str] = {}
    for r in rows:
        k = (r["key"], r["lang"])
        latest[k] = max(latest.get(k, ""), r["date"])
    rows = sorted(rows, key=lambda r: (r["date"], r["key"], r["lang"]), reverse=True)
    return sorted(rows, key=lambda r: r["date"] != latest[(r["key"], r["lang"])])


def fetch(src: str, deadline: float, limit: int | None = None) -> dict:
    rows = store.load_versions(src)
    if src == fedlex.SOURCE:
        cat, fetch_one = fedlex.catalog_by_key(), fedlex.fetch_one
    else:
        cat, fetch_one = lexfind.catalog_by_key(src.split("/")[1].upper()), lexfind.fetch_one
    today = dt.date.today().isoformat()
    todo = [r for r in rows if r.get("state") in ("pending", "failed", "") and r["date"] and r["date"] <= today
            and int(r.get("tries") or 0) < MAX_TRIES]
    todo = fetch_order(todo)
    if limit is not None:
        todo = todo[:limit]
    blobs = store.BlobWriter()
    stats = {"todo": len(todo), "ok": 0, "failed": 0, "absent": 0}
    try:
        for i, r in enumerate(todo, 1):
            if time.time() > deadline:
                break
            r["tries"] = str(int(r.get("tries") or 0) + 1)
            fetch_one(r, cat.get(r["key"], {}), blobs)
            if r["state"] == "ok":
                r["tries"] = ""
            stats[r["state"]] = stats.get(r["state"], 0) + 1
            if i % SAVE_EVERY == 0:
                store.save_versions(src, rows)
                print(f"{src}: {i}/{len(todo)} fetched", flush=True)
    finally:
        blobs.close()
        store.save_versions(src, rows)
    return stats


def log_change(src: str, cat: dict, got: dict) -> None:
    p = store.DATA / "changes" / f"{src}.csv"
    rows = store.read_csv(p)
    rows.append({"date": dt.date.today().isoformat(), "acts": cat.get("acts", ""), "versions": cat.get("versions", ""),
                 "new_versions": cat.get("new_versions", ""), "fetched_ok": got.get("ok", 0),
                 "failed": got.get("failed", 0), "absent": got.get("absent", 0)})
    store.write_csv(p, rows, ["date", "acts", "versions", "new_versions", "fetched_ok", "failed", "absent"])


def sync(srcs: list[str], budget_minutes: float, catalog: bool = True, full: bool = False,
         limit: int | None = None) -> dict:
    deadline = time.time() + budget_minutes * 60
    report = {}
    for src in srcs:
        if time.time() > deadline:
            break
        cat = update_catalog(src, full=full) if catalog else {}
        got = fetch(src, deadline, limit)
        finished = limit is None and got["todo"] == got["ok"] + got["failed"] + got["absent"]
        st = store.load_state()
        s = st.setdefault(src, {})
        if finished:
            s["last_sync"] = dt.date.today().isoformat()
        s["last_run"] = dt.date.today().isoformat()
        store.save_state(st)
        if cat.get("new_versions") or got.get("ok") or got.get("failed"):
            log_change(src, cat, got)
        report[src] = {"catalog": cat, "fetch": got, "finished": finished}
        print(src, json.dumps(report[src]), flush=True)
    return report
