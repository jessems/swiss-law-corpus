"""Replace a version's plain PDF text by a structured one, when it is provably the same text.

For each act in force whose text still comes from the PDF text layer, two sources are tried in order:

1. the canton's portal, if it has structured text and we can reach it: LexWork (swisslaw/lexwork.py), or the
   pages of Vaud, Geneva, Neuchâtel and Ticino (swisslaw/portals.py);
   For Zurich, which publishes PDFs only, the independent edition ODAT takes the place of a portal (swisslaw/odat.py);
2. the structure tags inside the PDF itself (swisslaw/tagged.py; swisslaw/jura.py for Jura's two-column files).
   Schwyz publishes PDFs only, most of them without tags; there the layout of the page is read (swisslaw/schwyz.py).

The structured text is accepted only if its words agree with the PDF's text layer in both directions
(MAX_LOST, MIN_KNOWN) and, for the portal, if it is the version of the same date
(LexFind's date, or the date printed in both) and brings no figures that the PDF does not have. Otherwise the plain text stays.
Every attempt is recorded in data/native/<source>.csv, so an act is not asked for again until it has a new version.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from . import convert, jura, lexwork, net, odat, portals, schwyz, sources, store, sync, tagged

COLS = ["key", "version", "lang", "result", "lost", "known", "checked"]
MAX_LOST = 24        # words of the PDF that may be in passages missing from the structured text: up to three
                     # short runs, which are tables read in another order
MAX_LOST_ANNEX = 8   # ... when the portal lists annexes as separate files, which the PDF may contain
MAX_FIGURES = 3      # ... and then at most this many figures above 100 may be missing (tables of numbers)
MIN_KNOWN = 0.97     # share of the structured text's words that the PDF must contain
FEW = 6              # ... or at most this many unknown words, for very short acts
RETRY_DAYS = 90      # a portal can be behind LexFind: ask again while the version is this new
MAX_GONE = 5         # Schwyz: words of the PDF that are nowhere in our text (glued words, figures of page headers)
MAX_NEW_FIGURES = 2  # figures above 100 on a portal page that its PDF does not have: more is another version
TAGGED = {"be", "gr", "ju"}  # no portal text (JU), or none that answers us (BE, GR): only the PDF's own tags
STRUCTURED = {"lexwork": "LexWork", "portal-html": "portal page", "odat": "ODAT edition", "pdf-tagged": "tagged PDF",
              "pdf-layout": "layout of the PDF"}


def report_path(src: str):
    return store.DATA / "native" / f"{src}.csv"


def judge(plain: str, md: str, annexes: bool = False, portal: bool = False, body: str = "") -> tuple[bool, int, float]:
    """`body`: the part of `md` that the PDF must have, if not all of it.
    `portal`: the text comes from the publisher's own structure, so its order is right, and passages the PDF
    text has in another order (tables read by column) are only lost if their words are missing."""
    plain = lexwork.without_amendment_notes(lexwork.act_only(plain), md)
    lost = lexwork.lost_words(plain, md)
    if portal and lost > (MAX_LOST_ANNEX if annexes else MAX_LOST):
        lost = min(lost, lexwork.missing_words(plain, md))
    known, unknown = lexwork.known_share(plain, body or md)
    if lexwork.lost_articles(plain, md) > 2:
        return False, lost, known
    if annexes and (lost > MAX_LOST_ANNEX or lexwork.lost_figures(plain, md) > MAX_FIGURES):
        return False, lost, known
    return lost <= MAX_LOST and (known >= MIN_KNOWN or unknown <= FEW), lost, known


def from_portal(ct: str, act: dict, row: dict, plain: str) -> tuple[str, str, bytes, float, float, str]:
    """(result, markdown, raw bytes, lost, known, url); result is 'lexwork' when accepted."""
    def version(raw: bytes | None) -> dict:
        return ((json.loads(raw).get("text_of_law") or {}).get("selected_version") or {}) if raw else {}
    cached = lexwork.raw_path(ct, act["number"]).exists()
    raw = lexwork.read_act(ct, act["number"])
    v = version(raw)
    if cached and v and lexwork.start_date(v) < row["date"]:
        raw = lexwork.read_act(ct, act["number"], refresh=True)
        v = version(raw)
    url = lexwork.version_url(ct, act["number"], v.get("id", ""))
    js = (v or {}).get("json_content") or {}
    if not ((js.get("document") or {}).get("content")):
        return "portal: no structured text", "", b"", 0, 0, url
    if row["lang"] not in lexwork.languages(js):
        return "portal: not in this language", "", b"", 0, 0, url
    md = lexwork.to_markdown(js, row["lang"])
    ok, lost, known = judge(plain, md, bool((js["document"].get("annex_documents") or {}).get("children")), portal=True)
    if lexwork.start_date(v) != row["date"] and not lexwork.same_state(plain, md):
        return "portal: other date", "", b"", lost, known, url
    return ("lexwork" if ok else "portal: words differ"), md, raw, lost, known, url


def from_page(ct: str, act: dict, row: dict, plain: str) -> tuple[str, str, bytes, float, float, str]:
    """The same for the portals that publish one HTML page per act. A page that does not fit may be an old copy:
    it is asked for once more."""
    url = portals.page_url(ct, act)
    if not url:
        return "portal: no page", "", b"", 0, 0, ""
    cached = portals.raw_path(ct, act["number"]).exists()
    for refresh in (False, True)[:1 + cached]:
        raw = portals.read_page(ct, act, url, row["date"], refresh)
        if raw is None:
            if refresh:
                break                        # no answer now: keep what the copy said
            return "", "", b"", 0, 0, url    # not reachable: no result, so it is tried again at the next sync
        md = portals.to_markdown(ct, raw)
        if len(lexwork.word_list(md)) < 20:
            got = "portal: no structured text", "", raw, 0, 0, url
            continue
        annexes = any(x in md for x in ("/annexes/",))
        ok, lost, known = judge(plain, md, annexes, portal=True)
        a, b = portals.state(plain), portals.state(md)
        if ok and (a and b and a != b or lexwork.new_figures(plain, portals.law_only(ct, md)) > MAX_NEW_FIGURES):
            got = "portal: other date", "", raw, lost, known, url
        elif ok:
            return "portal-html", md, raw, lost, known, url
        else:
            got = "portal: words differ", "", raw, lost, known, url
    return got


def scattered(plain: str, md: str, known: float) -> bool:
    """In a long text the halves of split words that could not be joined add up to more than MAX_LOST. They are spread
    over the text; a missing passage is not. So: hardly any words lost, and never two chunks in a row."""
    at = [i for i, _ in lexwork.lost_chunks(plain, md)]
    return (known >= 0.985 and len(at) * lexwork.CHUNK <= 0.015 * len(lexwork.word_list(plain))
            and all(b - a > 1 for a, b in zip(at, at[1:])) and lexwork.lost_articles(plain, md) <= 2)


def from_odat(act: dict, row: dict, plain: str) -> tuple[str, str, bytes, float, float, str]:
    """The same for Zurich's text in the ODAT edition: the issue of the collection that the PDF names, or nothing."""
    issues = odat.laws()
    if not issues:
        return "", "", b"", 0, 0, ""         # no list now: try again at the next sync
    if act["number"] not in issues:
        return "portal: no page", "", b"", 0, 0, ""
    version = odat.pick(issues[act["number"]], odat.issue(plain))
    if not version:
        return "portal: other date", "", b"", 0, 0, ""
    raw, url = odat.read_page(act["number"], version), odat.page_url(act["number"], version)
    if raw is None:
        return "", "", b"", 0, 0, url
    md = odat.to_markdown(raw)
    plain = odat.mend(plain, md)
    ok, lost, known = judge(plain, md, portal=True)
    ok = ok or scattered(plain, md, known)
    if ok and lexwork.new_figures(plain, md) > MAX_NEW_FIGURES:
        return "portal: other date", "", raw, lost, known, url
    return ("odat" if ok else "portal: words differ"), md, raw, lost, known, url


def from_tags(ct: str, pdf: bytes, plain: str) -> tuple[str, str, float, float]:
    try:
        md = (jura if ct == "ju" else tagged).pdf_to_markdown(pdf, plain)
    except tagged.NotTagged as e:
        return f"pdf: {'no tags' if 'no structure' in str(e) else 'articles not tagged'}", "", 0, 0
    except Exception as e:  # noqa: BLE001 - a slow or broken file keeps its plain text
        return f"pdf: {type(e).__name__}", "", 0, 0
    ok, lost, known = judge(plain, md)
    return ("pdf-tagged" if ok else "pdf: words differ"), md, lost, known


def from_layout(pdf: bytes, plain: str) -> tuple[str, str, float, float]:
    """The same for Schwyz, from the layout of the page. Text and structure come from one file, so no word may be gone."""
    try:
        md = schwyz.pdf_to_markdown(pdf, plain)
    except schwyz.NotReadable as e:
        return f"pdf: {e}", "", 0, 0
    except Exception as e:  # noqa: BLE001 - a slow or broken file keeps its plain text
        return f"pdf: {type(e).__name__}", "", 0, 0
    ok, lost, known = judge(plain, md, portal="|---" in md)      # tables are read row by row, not in the order of the file
    ok = ok and len(schwyz.gone(plain, md)) <= MAX_GONE
    return ("pdf-layout" if ok else "pdf: words differ"), md, lost, known


def read_pdf(ct: str, row: dict) -> bytes | None:
    p = net.cache_dir() / "pdf" / f"{ct}-{row['version']}-{row['lang']}.pdf"
    if p.exists():
        return p.read_bytes()
    return net.get(row["url"], accept="application/pdf,*/*", tries=3)


def document(ct: str, act: dict, row: dict, fmt: str, url: str, body: str) -> bytes:
    from . import lexfind
    return store.document({
        "jurisdiction": ct.upper(), "number": act.get("number", ""), "title": row.get("title") or act.get("title", ""),
        "lang": row["lang"], "version": row["date"], "source": url,
        "lexfind": f"{lexfind.HOST}/fe/de/tol/{row['key'].split('/')[-1]}", "format": fmt,
        **({"license": odat.LICENSE} if fmt == "odat" else {})}, body)


def upgrade(src: str, deadline: float, limit: int | None = None, tags: bool = True, again: bool = False) -> dict:
    """Try to give every act in force of one canton a structured text. Returns counts per result."""
    ct = src.split("/")[-1]
    if ct not in lexwork.HOSTS and ct not in portals.HOSTS and ct not in TAGGED and ct not in ("zh", "sz"):
        return {}
    rows = store.load_versions(src)
    ok = [r for r in rows if r.get("state") == "ok"]
    now = sources.current_ids(src, ok)
    seen = {(r["key"], r["version"], r["lang"]): r for r in store.read_csv(report_path(src))}
    acts = {a["key"]: a for a in store.read_csv(store.catalog_path(src))}
    recent = (dt.date.today() - dt.timedelta(days=RETRY_DAYS)).isoformat()

    def tried(r: dict) -> bool:
        s = seen.get((r["key"], r["version"], r["lang"]))
        return bool(s) and not ("other date" in s["result"] and r["date"] >= recent)
    todo = [r for r in ok if id(r) in now and r["format"] == "pdf" and (again or not tried(r))]
    todo = todo[:limit]
    blobs, lock, stats = store.BlobWriter(), threading.Lock(), {}

    def one(r: dict) -> None:
        if time.time() > deadline or sync.STOP.is_set():
            return
        act = acts.get(r["key"], {})
        plain = store.read_blob(r["blob"]).decode("utf-8", errors="replace")
        result, md, raw, lost, known, url = "", "", b"", 0.0, 0.0, r["url"]
        if ct in lexwork.HOSTS:
            result, md, raw, lost, known, url = from_portal(ct, act, r, plain)
        elif ct in portals.HOSTS:
            result, md, raw, lost, known, url = from_page(ct, act, r, plain)
        elif ct == "zh":
            result, md, raw, lost, known, url = from_odat(act, r, plain)
        if ct in portals.HOSTS or ct == "zh":
            if not result:
                with lock:
                    stats["no answer"] = stats.get("no answer", 0) + 1
                return
        before = seen.get((r["key"], r["version"], r["lang"]), {}).get("result", "")
        if result not in ("", *STRUCTURED) and "pdf: no tags" in before:
            result += "; pdf: no tags"       # the file of a version does not change
        elif result not in STRUCTURED and tags:
            pdf = read_pdf(ct, r)
            if pdf is None:
                return                       # not reachable now: try again at the next sync
            res, md, k, n = from_layout(pdf, plain) if ct == "sz" else from_tags(ct, pdf, plain)
            if res in STRUCTURED or not result:
                result, raw, lost, known, url = res, pdf, k, n, r["url"]
            else:
                result += "; " + res
        if result in STRUCTURED:
            blob = blobs.write(document(ct, act, r, result, url, md))
        with lock:
            stats[result] = stats.get(result, 0) + 1
            seen[r["key"], r["version"], r["lang"]] = {
                "key": r["key"], "version": r["version"], "lang": r["lang"], "result": result, "lost": lost,
                "known": f"{known:.3f}", "checked": dt.date.today().isoformat()}
            if result in STRUCTURED:
                r.update(format=result, url=url, blob=blob, sha256=hashlib.sha256(raw).hexdigest())

    def safe(r: dict) -> None:
        try:
            one(r)
        except Exception as e:  # noqa: BLE001 - one bad act must not stop the run
            with lock:
                k = f"error {type(e).__name__}"
                stats[k] = stats.get(k, 0) + 1
                print(src, r["key"], repr(e)[:160], flush=True)
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(safe, todo))
    finally:
        blobs.close()
        store.save_versions(src, rows)
        store.write_csv(report_path(src), list(seen.values()), COLS, key=lambda r: (r["key"], r["version"], r["lang"]))
    return {"todo": len(todo), **stats}
