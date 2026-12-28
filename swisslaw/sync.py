"""Sync: refresh a source's catalog, fetch the versions not yet recorded, record what changed.

Each source has its own schedule (data/schedule.json: run every N days). `sync --due` runs the
sources whose turn it is, within a time budget, so one scheduled job can work through the backlog
over several runs: progress is saved every SAVE_EVERY fetches and at the end.
"""
from __future__ import annotations

import datetime as dt
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import fedlex, lexfind, native, store

SAVE_EVERY = 200
MAX_TRIES = 3
WORKERS = 4
STOP = threading.Event()   # set on SIGTERM/SIGINT: finish the requests in flight, save, exit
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

    def one(r: dict) -> str:
        if time.time() > deadline or STOP.is_set():
            return "skipped"
        r["tries"] = str(int(r.get("tries") or 0) + 1)
        try:
            fetch_one(r, cat.get(r["key"], {}), blobs)
        except Exception:  # noqa: BLE001 - one bad file must not stop the run
            r["state"] = "failed"
        if r["state"] == "ok":
            r["tries"] = ""
        return r["state"]

    # Several requests may be in flight, but net.py starts at most one per second per host:
    # the workers only hide the time a response takes to arrive and to be converted.
    try:
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            for i, state in enumerate(pool.map(one, todo), 1):
                stats[state] = stats.get(state, 0) + 1
                if i % SAVE_EVERY == 0:
                    store.save_versions(src, rows)
                    print(f"{src}: {i}/{len(todo)} done", flush=True)
    finally:
        blobs.close()
        store.save_versions(src, rows)
    stats.pop("skipped", None)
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
        better = native.upgrade(src, deadline, limit) if src != fedlex.SOURCE else {}
        finished = limit is None and got["todo"] == got["ok"] + got["failed"] + got["absent"]
        st = store.load_state()
        s = st.setdefault(src, {})
        if finished:
            s["last_sync"] = dt.date.today().isoformat()
        s["last_run"] = dt.date.today().isoformat()
        store.save_state(st)
        if cat.get("new_versions") or got.get("ok") or got.get("failed"):
            log_change(src, cat, got)
        report[src] = {"catalog": cat, "fetch": got, "structured": better, "finished": finished}
        print(src, json.dumps(report[src]), flush=True)
    return report
