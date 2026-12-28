"""Where each domain's text comes from: native (structured) or PDF. Writes data/articles.json and SOURCES.md.

Native means the publisher's own structured file (XML, HTML, Word). What is already native in the corpus is
counted from data/versions/; what has been located but not downloaded comes from data/sources.json, which is
kept by hand and says how each number was obtained."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import threading

from . import store, sync

ARTICLE = re.compile(rb"(?m)^\s*(?:#+\s*)?(?:\*\*)?(?:Art\.?|Artikel|Article|Articolo|ART\.?|\xc2\xa7)"
                     rb"(?:[ \t]|\xc2\xa0)*(?:\d+|premier|unique)")


def label(src: str) -> str:
    return "Federal" if src == "fedlex" else src.replace("cantons/", "").upper()


def pct(a: int, b: int, digits: int = 0) -> str:
    """Percentage rounded DOWN, so that 100 % is only ever shown when nothing is missing."""
    if not b:
        return "–"
    n = 100 * a * 10 ** digits // b
    return f"{n / 10 ** digits:.{digits}f} %"


def count_articles() -> dict:
    """Article headings per source over every stored version and language (needs the texts: `laws` branch)."""
    out = {}
    for src in sync.all_sources():
        blobs = [r["blob"] for r in store.load_versions(src) if r.get("state") == "ok"]
        p = subprocess.Popen(["git", "-C", str(store.ROOT), "cat-file", "--batch"],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE)

        def feed(pipe=p.stdin, names=blobs):
            pipe.write("".join(b + "\n" for b in names).encode())
            pipe.close()
        threading.Thread(target=feed, daemon=True).start()
        n = 0
        for b in blobs:
            head = p.stdout.readline().split()
            if len(head) != 3:
                p.kill()
                raise RuntimeError(f"text {b} of {src} is not in this repository; fetch the laws branch first")
            n += len(ARTICLE.findall(p.stdout.read(int(head[2]))))
            p.stdout.read(1)
        p.wait()
        out[src] = n
    (store.DATA / "articles.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def current_ids(src: str, ok: list[dict]) -> set[int]:
    """id() of the rows that are law in force: for each act in force, the newest version that has taken effect."""
    today = dt.date.today().isoformat()
    in_force = {a["key"] for a in store.read_csv(store.catalog_path(src)) if a["in_force"] == "yes"}
    last: dict[str, str] = {}
    for r in ok:
        if r["key"] in in_force and r["date"] <= today:
            last[r["key"]] = max(last.get(r["key"], ""), r["date"])
    return {id(r) for r in ok if last.get(r["key"]) == r["date"]}


def _part(ok: list[dict], loc: dict, tagged: list[int] | None = None) -> dict:
    """`pdf` is everything without a native file; `tagged` is the part of it whose PDFs carry structure tags,
    projected from a sample [tagged, sampled] of exactly those files."""
    native = sum(r["format"] != "pdf" for r in ok)
    # a located file counts once: never more than what is still PDF
    extra = min(loc["files"], len(ok) - native)
    pdf = len(ok) - native - extra
    return {"files": len(ok), "native": native, "located": extra, "pdf": pdf, "how": loc["how"],
            "tagged": round(pdf * tagged[0] / tagged[1]) if tagged else 0}


def rows() -> list[dict]:
    """One row per domain: files, native in the corpus, native located, PDF only; split into `current` (law in
    force) and `past` (earlier versions and repealed acts)."""
    located = json.loads((store.DATA / "sources.json").read_text())["located"]
    f = store.DATA / "articles.json"
    articles = json.loads(f.read_text()) if f.exists() else {}
    none = {"files": 0, "how": "exact"}
    out = []
    for src in sync.all_sources():
        ok = [r for r in store.load_versions(src) if r.get("state") == "ok"]
        now = current_ids(src, ok)
        loc = located.get(src, {"source": "", "basis": ""})
        cur = _part([r for r in ok if id(r) in now], loc.get("current", none),
                    loc.get("tagged", {}).get("current"))
        past = _part([r for r in ok if id(r) not in now], loc.get("past", none))
        out.append({"src": src, "label": label(src), "articles": articles.get(src), "current": cur, "past": past,
                    **{k: cur[k] + past[k] for k in ("files", "native", "located", "pdf", "tagged")},
                    "source": loc["source"], "basis": loc["basis"], "other": loc.get("label", "")})
    return out


def total(rs: list[dict], part: str = "") -> dict:
    return {k: sum((r[part] if part else r)[k] or 0 for r in rs)
            for k in ("files", "native", "located", "pdf", "tagged") + (() if part else ("articles",))}


MARK = {"exact": "", "projected": "~", "upper": "up to "}


def approx(p: dict) -> str:
    return MARK[p["how"]] + f"{p['located']:,}" if p["located"] else "0"


def tagged_note(r: dict, t: dict) -> str:
    """What the sample says about structure tags inside this canton's PDFs."""
    said = []
    if "current" in t:
        said.append(f"{t['current'][0]} of {t['current'][1]} sampled PDFs in force that have no native file")
    if "past" in t:
        said.append(f"{t['past'][0]} of {t['past'][1]} sampled past PDFs")
    return "The corpus holds the text layer. Structure tags inside the PDF: " + ", ".join(said) + "." if said else ""


def by_domain(meta: dict, rs: list[dict]) -> list[tuple[dict, list[dict]]]:
    """Per domain, federal first: every source with format, period, files (in force, past), status and note."""
    src = {s["id"]: s for s in meta["sources"]}

    def entry(sid: str, files: tuple[str, str], note: str = "", url: str = "") -> dict:
        s = src[sid]
        return {"name": s["name"], "url": url or s["url"], "format": s["format"], "period": s["period"],
                "status": s["status"], "files": files, "note": note or s["note"]}
    out = []
    for r in sorted(rs, key=lambda r: (r["src"] != "fedlex", r["label"])):
        loc = meta["located"].get(r["src"], {})
        parts = (r["current"], r["past"])
        held = tuple(f"{p['files'] - p['native']:,}" for p in parts)
        found = tuple(approx(p) for p in parts)
        if r["src"] == "fedlex":
            es = [entry("fedlex-xml", tuple(f"{p['native']:,}" for p in parts)), entry("pdf-fedlex", held),
                  entry("fedlex-word", found, f"{r['basis']} {src['fedlex-word']['note']}"),
                  entry("as", ("", "")), entry("wayback", ("", ""))]
        else:
            es = [entry("pdf-lexfind", held, tagged_note(r, loc.get("tagged", {})))]
            if r["source"]:
                extra = " " + src["odat"]["note"] if r["source"] == "odat" else ""
                own = (found[0], "0") if any(any(x["files"]) for x in loc.get("more", [])) else found
                es.append(entry(r["source"], own, r["basis"] + extra, loc.get("url", "")))
            elif "portal" in loc:
                es.append({"period": "", "files": ("", ""), "note": r["basis"], **loc["portal"]})
            for x in loc.get("more", []):
                es.append(entry(x["source"], tuple(x["files"]), x.get("note", ""), x.get("url", "")))
        out.append((r, es))
    return out


def share(a: int, b: int) -> str:
    """Rounded percentage that shows 0 or 100 only when it is exactly that."""
    p = round(100 * a / b) if b else 0
    return f"{min(max(p, 1 if a else 0), 100 if a >= b else 99)} %"


def native_shares(p: dict) -> tuple[str, str]:
    """Share of files in native format: today, and once the located files are in."""
    return share(p["native"], p["files"]), MARK[p["how"]] + share(p["native"] + p["located"], p["files"])


def write_md() -> None:
    meta = json.loads((store.DATA / "sources.json").read_text())
    names = {s["id"]: s["name"] for s in meta["sources"]}
    rs = rows()
    out = ["# Sources", "", "Generated by `python3 -m swisslaw coverage`; do not edit. "
           f"Native sources surveyed {meta['surveyed']} ([data/sources.json](data/sources.json)).", "",
           "*Native* is the publisher's own structured file (XML, HTML, Word), or a copy of it kept by others. *Located* means we know where it is "
           "but have not downloaded it. A file is one version of one act in one language. *In force* is the version "
           "of each act that applies today; *past* is every earlier version and every repealed act. *Tagged* PDFs carry "
           "paragraphs, tables, footnotes and often headings as marks inside the file; they are counted for law in force "
           "only and never as native.", ""]
    for title, part in (("Law in force", "current"), ("Past law", "past")):
        out += [f"## {title}", "",
                "| Domain | Files | Native today | Native with located files | Native, in the corpus | Native, located | "
                "PDF only | of which tagged | Native source |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for r in rs:
            p = r[part]
            src = (names.get(r["source"]) or r["other"] or "none") if p["located"] else "none"
            if r["src"] == "fedlex":
                src = "Fedlex XML" + ("; " + src if p["located"] else "")
            out.append(f"| {r['label']} | {p['files']:,} | {' | '.join(native_shares(p))} | {p['native']:,} | {approx(p)} | "
                       f"{'' if p['how'] == 'exact' else '~'}{p['pdf']:,} | "
                       f"{'~' + format(p['tagged'], ',') if p['tagged'] else ''} | {src} |")
        t = total(rs, part)
        out += [f"| **Total** | {t['files']:,} | {share(t['native'], t['files'])} | "
                f"~{share(t['native'] + t['located'], t['files'])} | {t['native']:,} | ~{t['located']:,} | ~{t['pdf']:,} | "
                f"{'~' + format(t['tagged'], ',') if t['tagged'] else ''} | |", ""]
    out += ["## Every source, by domain", "", "Located files would replace PDFs already held, so the rows of a "
            "domain overlap.", "", "| Domain | Source | Format | Period | Files in force | Past files | Status | Note |",
            "|---|---|---|---|---:|---:|---|---|"]
    for r, es in by_domain(meta, rs):
        for n, s in enumerate(es):
            name = f"[{s['name']}]({s['url']})" if s["url"] else s["name"]
            out.append(f"| {'**' + r['label'] + '**' if not n else ''} | {name} | {s['format']} | {s['period']} | "
                       f"{s['files'][0]} | {s['files'][1]} | {s['status']} | {s['note']} |")
    (store.ROOT / "SOURCES.md").write_text("\n".join(out) + "\n")
