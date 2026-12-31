"""Structured text for past law: earlier versions of acts in force, and repealed acts.

The same exchange as in swisslaw/native.py, with the same word check against the version's own PDF; what is new is
finding the right version:

* LexWork lists every version of an act with its first and last day, also for most repealed acts;
* Vaud's portal lists the versions of an act with their dates;
* ODAT files each version under the issue number that Zurich's PDFs print;
* for Schwyz the layout of the version's own PDF is read (swisslaw/schwyz.py), so there is no version to look for.

A version is taken when it starts on LexFind's date or on the date printed in the PDF. A version that only covers
LexFind's date is taken when both texts print the same state ("Stand 1. Januar 2015"). Texts that print different dates are
never exchanged. Everything else stays plain text.
Every attempt is recorded in data/past/<source>.csv. PDF tags are not tried here: that needs every PDF again.
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import re
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import lexfind, lexwork, native, net, odat, portals, sources, store, sync

MONTHS = {m: i for i, names in enumerate((
    "januar janvier gennaio", "februar février fevrier febbraio", "märz mars marzo", "april avril aprile", "mai maggio",
    "juni juin giugno", "juli juillet luglio", "august août aout agosto", "september septembre settembre",
    "oktober octobre ottobre", "november novembre", "dezember décembre decembre dicembre"), 1) for m in names.split()}
IN_FORCE_FROM = re.compile(r"Entrée en vigueur dès le (\d\d)\.(\d\d)\.(\d{4})")


class NoAnswer(Exception):
    """The portal did not answer: nothing is recorded, and the version is asked for again next time."""


def report_path(src: str) -> Path:
    return store.DATA / "past" / f"{src}.csv"


def printed_date(ct: str, plain: str) -> str:
    """The day from which the PDF says its text applies, as YYYY-MM-DD; '' when it does not say."""
    flat = re.sub(r"\s+", " ", plain)
    if ct == "vd":
        m = IN_FORCE_FROM.search(flat)
        return f"{m[3]}-{m[2]}-{m[1]}" if m else ""
    s = lexwork.STATE.search(flat)
    if not s:
        return ""
    if m := re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", s[0]):
        return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    m = re.search(r"(\d{1,2})(?:\.|er|°)? ([a-zäéû]+) (\d{4})", s[0], re.I)
    month = MONTHS.get(m[2].lower()) if m else None
    return f"{m[3]}-{month:02d}-{int(m[1]):02d}" if month else ""


def choose(versions: list[tuple[str, str, str]], date: str, printed: str) -> tuple[str, bool]:
    """(id, sure) of the version that belongs to a PDF. `versions`: (first day, last day or '', id). `sure` is False
    when the version only covers the date; then the caller compares the printed states."""
    for day in (date, printed):
        for start, _, vid in versions:
            if day and start == day:
                return vid, True
    for start, end, vid in versions:
        if start and start < date and (not end or date <= end):
            return vid, False
    return "", False


def _cached(p: Path, url: str, accept: str) -> bytes | None:
    """The body of `url`, kept compressed at `p`. None when there is no such page, which is kept as an empty file."""
    if p.exists():
        return gzip.decompress(p.read_bytes()) or None
    data = net.get(url, accept=accept, tries=3, timeout=60)
    if data is None and net.last_status(url) not in (401, 403, 404, 410):
        raise NoAnswer(url)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f".{threading.get_ident()}.tmp")
    tmp.write_bytes(gzip.compress(data or b"", mtime=0))
    tmp.replace(p)
    return data


# --------------------------------------------------------------------------------------------- LexWork

def lexwork_versions(ct: str, number: str) -> list[dict]:
    raw = _cached(lexwork.raw_path(ct, number), lexwork.act_url(ct, number), "application/json")
    t = json.loads(raw)["text_of_law"] if raw else {}
    return [v for v in [t.get("selected_version"), *(t.get("old_versions") or [])] if v]


def span(v: dict) -> tuple[str, str]:
    """First and last day of a LexWork version: "Version in Kraft von: 01.09.2024 bis: 31.12.2025 (...)"."""
    days = re.findall(r"(\d\d)\.(\d\d)\.(\d{4})", (v.get("version_dates_str") or "").split("(")[0])
    iso = [f"{y}-{m}-{d}" for d, m, y in days]
    return (iso + ["", ""])[0], (iso + ["", ""])[1]


def from_lexwork(ct: str, act: dict, row: dict, plain: str) -> tuple[str, str, bytes, float, float, str]:
    versions = lexwork_versions(ct, act["number"])
    if not versions:
        return "portal: no such act", "", b"", 0, 0, ""
    vid, sure = choose([(*span(v), str(v["id"])) for v in versions], row["date"], printed_date(ct, plain))
    if not vid:
        return "portal: other date", "", b"", 0, 0, ""
    url = lexwork.version_url(ct, act["number"], vid)
    if not next(v for v in versions if str(v["id"]) == vid).get("structured_document_id"):
        return "portal: no structured text", "", b"", 0, 0, url
    raw = _cached(net.cache_dir() / "lexwork" / ct / "versions" / f"{vid}.json.gz", url, "application/json")
    v = (json.loads(raw).get("text_of_law") or {}).get("selected_version") or {} if raw else {}
    js = v.get("json_content") or {}
    if not (js.get("document") or {}).get("content") or str(v.get("id")) != vid:
        return "portal: no structured text", "", b"", 0, 0, url
    if row["lang"] not in lexwork.languages(js):
        return "portal: not in this language", "", b"", 0, 0, url
    md = lexwork.to_markdown(js, row["lang"])
    ok, lost, known = native.judge(plain, md, bool((js["document"].get("annex_documents") or {}).get("children")), portal=True)
    ours, theirs = printed_date(ct, plain), printed_date(ct, md)
    if not sure and not lexwork.same_state(plain, md) or ours and theirs and ours != theirs:
        return "portal: other date", "", b"", lost, known, url
    return ("lexwork" if ok else "portal: words differ"), md, raw, lost, known, url


# ----------------------------------------------------------------------------------------------- Vaud

VD_TABLE = re.compile(r"(?mi)^.*(?:tableau|historique) des modifications.*$")
VD_COMMENTS = re.compile(r"(?mi)^.*tableau des commentaires.*$")
VD_ANNEX = re.compile(r"(?mi)^\s*(?:annexe|appendice)")
VD_TABLE_WORDS = re.compile(r"\b(?:tableau|historique|des|modifications?|modif|en|bloc|le|ev|ra|fao|empl|mpl|exposé|motifs|[ap]m|\dème|\der|ère|ème|er|"
                            r"débats?|art|articles?|alinéas?|al|let|vigueur|etat|au|du|lien|vers|arborescence|systématique|actes?|liés|introduction|"
                            r"abrogation|abrogé|commentaires?|entrée|bgc|rsv|blv)\b", re.I)


def without_vd_table(plain: str) -> str:
    """Vaud's older PDFs end with pages that list the amendments ("modif. en bloc le 23.02.1972 (RA/FAO 1972 65) ...").
    The structured text says the same in notes, in other words. Only the words of that table are taken out, so an
    annex that follows it is still missed when the structured text does not have it. The list of the editors' comments
    that comes last is left out, unless a line after it opens an annex."""
    c = VD_COMMENTS.search(plain)
    if c and not VD_ANNEX.search(plain, c.end()):
        plain = plain[:c.start()]
    m = VD_TABLE.search(plain)
    return plain[:m.start()] + VD_TABLE_WORDS.sub(" ", plain[m.start():]) if m else plain


def from_vaud(ct: str, act: dict, row: dict, plain: str) -> tuple[str, str, bytes, float, float, str]:
    page = portals.page_url(ct, act)
    if not page:
        return "portal: no page", "", b"", 0, 0, ""
    p = urllib.parse.urlparse(page)
    cote, aid = p.path.split("/")[-1], urllib.parse.parse_qs(p.query)["id"][0]
    base = f"https://{portals.HOSTS[ct]}/pub/blv-publication/api/actes/"
    folder = net.cache_dir() / "portal" / ct / "versions"
    got = _cached(folder / f"list-{aid}.json.gz", f"{base}CONSOLIDE?id={aid}&cote={cote}", "application/json")
    versions = json.loads(got or b"[]")
    vid, sure = choose([(lexfind.dmy(v.get("versionDateMiseEnVigueur")) or "", lexfind.dmy(v.get("nextDateMiseEnVigueur")) or "",
                         v["htmlId"]) for v in versions if v.get("htmlId")], row["date"], printed_date(ct, plain))
    if not vid:
        return "portal: other date" if versions else "portal: no page", "", b"", 0, 0, page
    url = f"{base}{vid}/html"
    raw = _cached(folder / f"{vid}.html.gz", url, "text/html")
    md = portals.to_markdown(ct, raw) if raw else ""
    if len(lexwork.word_list(md)) < 20:
        return "portal: no structured text", "", b"", 0, 0, url
    # the notes are the editors' and refer to other acts; older PDFs do not print them
    ok, lost, known = native.judge(without_vd_table(plain), md, "/annexes/" in md, portal=True, body=portals.law_only(ct, md))
    a, b = portals.state(plain), portals.state(md)
    if a and b and a != b or not sure and not (a and a == b) \
            or ok and lexwork.new_figures(plain, portals.law_only(ct, md)) > native.MAX_NEW_FIGURES:
        return "portal: other date", "", b"", lost, known, url
    return ("portal-html" if ok else "portal: words differ"), md, raw, lost, known, url


# ------------------------------------------------------------------------------------------------ all

def from_schwyz(act: dict, row: dict, plain: str) -> tuple[str, str, bytes, float, float, str]:
    pdf = native.read_pdf("sz", row)
    if pdf is None:
        raise NoAnswer(row["url"])
    result, md, lost, known = native.from_layout(pdf, plain)
    return result, md, pdf, lost, known, row["url"]


def finder(ct: str):
    if ct in lexwork.HOSTS:
        return lambda act, row, plain: from_lexwork(ct, act, row, plain)
    if ct == "vd":
        return lambda act, row, plain: from_vaud(ct, act, row, plain)
    if ct == "zh":
        return native.from_odat
    if ct == "sz":
        return from_schwyz
    return None


def upgrade(src: str, deadline: float, limit: int | None = None, again: bool = False) -> dict:
    """Try to give every past version of one canton that is plain PDF text a structured one."""
    ct = src.split("/")[-1]
    find = finder(ct)
    if not find:
        return {}
    rows = store.load_versions(src)
    ok = [r for r in rows if r.get("state") == "ok"]
    now, today = sources.current_ids(src, ok), dt.date.today().isoformat()
    seen = {(r["key"], r["version"], r["lang"]): r for r in store.read_csv(report_path(src))}
    acts = {a["key"]: a for a in store.read_csv(store.catalog_path(src))}
    todo = [r for r in ok if id(r) not in now and r["format"] == "pdf" and r["date"] <= today
            and (again or (r["key"], r["version"], r["lang"]) not in seen)][:limit]
    blobs, lock, stats = store.BlobWriter(), threading.Lock(), {}

    def one(r: dict) -> None:
        if time.time() > deadline or sync.STOP.is_set():
            return
        act = acts[r["key"]]
        try:
            plain = store.read_blob(r["blob"]).decode("utf-8", errors="replace")
            result, md, raw, lost, known, url = find(act, r, plain)
        except NoAnswer:
            result = ""
        except Exception as e:  # noqa: BLE001 - one bad file must not stop the run
            print(src, r["key"], r["version"], repr(e)[:160], flush=True)
            result = ""
        blob = blobs.write(native.document(ct, act, r, result, url, md)) if result in native.STRUCTURED else ""
        with lock:
            stats[result or "no answer"] = stats.get(result or "no answer", 0) + 1
            if result:
                seen[r["key"], r["version"], r["lang"]] = {
                    "key": r["key"], "version": r["version"], "lang": r["lang"], "result": result, "lost": lost,
                    "known": f"{known:.3f}", "checked": today}
            if blob:
                r.update(format=result, url=url, blob=blob, sha256=hashlib.sha256(raw).hexdigest())
            if sum(stats.values()) % 200 == 0:
                print(src, f"{sum(stats.values())}/{len(todo)}", json.dumps(stats), flush=True)
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(one, todo))
    finally:
        blobs.close()
        store.save_versions(src, rows)
        store.write_csv(report_path(src), list(seen.values()), native.COLS,
                        key=lambda r: (r["key"], r["version"], r["lang"]))
    return {"todo": len(todo), **stats}
