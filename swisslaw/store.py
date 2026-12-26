"""Catalog and version tables, and the git object store for law texts.

Layout of the `main` branch (all tables are CSV, UTF-8, sorted, one header line, "\\n" line ends):

    data/catalog/<source>.csv    one row per act: key, number, title, status, repealed, path, ...
                                 (<source> is `fedlex` or `cantons/<ct>`)
    data/versions/<source>.csv   one row per act version and language (VERSION_COLS)
    data/changes/<source>.csv    one row per sync that changed something (date, counts)
    data/state.json              when each source was last synced (drives the schedule)

A version row records where a text came from and the git blob holding the converted Markdown.
The blobs live in this repository's object database and are reachable from the generated `laws`
branch (swisslaw/history.py). Rows are only fetched once their date has come, so every blob a
row names is in the `laws` branch after the next build; a fresh clone has all of them.
"""
from __future__ import annotations

import csv
import io
import json
import os
import subprocess
import threading
from pathlib import Path

ROOT = Path(os.environ.get("SWISSLAW_ROOT", Path(__file__).resolve().parent.parent))
DATA = ROOT / "data"

VERSION_COLS = ["key", "version", "date", "lang", "title", "url", "format", "state", "blob", "sha256", "fetched", "tries"]
# state: ok (blob holds the text) | absent (the source has no text in this language for this version)
#        | failed (fetch or conversion failed; retried at the next sync) | pending (not fetched yet)


def read_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict], cols: list[str], key=None) -> None:
    rows = sorted(rows, key=key) if key else rows
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow({c: r.get(c, "") for c in cols})
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(buf.getvalue(), encoding="utf-8")
    tmp.replace(path)


def catalog_path(source: str) -> Path:
    return DATA / "catalog" / f"{source}.csv"


def version_sort(r: dict):
    return (r["key"], r["date"], r["version"], r["lang"])


def load_versions(source: str) -> list[dict]:
    return read_csv(DATA / "versions" / f"{source}.csv")


def save_versions(source: str, rows: list[dict]) -> None:
    write_csv(DATA / "versions" / f"{source}.csv", rows, VERSION_COLS, key=version_sort)


def load_state() -> dict:
    p = DATA / "state.json"
    return json.loads(p.read_text()) if p.exists() else {}


def save_state(state: dict) -> None:
    p = DATA / "state.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n")


# --------------------------------------------------------------------------------------- git blobs

def git(*args: str, input: bytes | None = None, check: bool = True) -> bytes:
    r = subprocess.run(["git", "-C", str(ROOT), *args], input=input, capture_output=True, check=False)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.decode(errors='replace')[:500]}")
    return r.stdout


class BlobWriter:
    """Writes blobs through one long-running `git hash-object -w --stdin-paths` process."""

    def __init__(self) -> None:
        self.tmp = ROOT / ".cache" / "blob.tmp"
        self.tmp.parent.mkdir(parents=True, exist_ok=True)
        self.tmp = self.tmp.with_suffix(f".{os.getpid()}.tmp")
        self.lock = threading.Lock()
        self.p = subprocess.Popen(["git", "-C", str(ROOT), "hash-object", "-w", "--no-filters", "--stdin-paths"],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def write(self, data: bytes) -> str:
        with self.lock:
            self.tmp.write_bytes(data)
            self.p.stdin.write((str(self.tmp) + "\n").encode())
            self.p.stdin.flush()
            return self.p.stdout.readline().decode().strip()

    def close(self) -> None:
        if self.p.poll() is None:
            self.p.stdin.close()
            self.p.wait()
        self.p.stdout.close()


def missing_blobs(shas: list[str]) -> set[str]:
    """The shas that are not in the object database."""
    if not shas:
        return set()
    out = git("cat-file", "--batch-check", input=("\n".join(shas) + "\n").encode()).decode()
    return {line.split()[0] for line in out.splitlines() if line.endswith(" missing")}


def read_blob(sha: str) -> bytes:
    return git("cat-file", "blob", sha)


# --------------------------------------------------------------------------------------- markdown

def yaml_str(v: str) -> str:
    return json.dumps(v, ensure_ascii=False)   # a JSON string is a valid YAML double-quoted scalar


def document(meta: dict, body: str) -> bytes:
    """Markdown with a YAML front matter. Only facts that never change for this version go into
    `meta` (no "in force until", no current status), so a recorded blob never needs rewriting."""
    lines = ["---"] + [f"{k}: {yaml_str(str(v))}" for k, v in meta.items() if v not in (None, "")] + ["---", ""]
    body = body.strip("\n") + "\n"
    return ("\n".join(lines) + "\n" + body).encode("utf-8")
