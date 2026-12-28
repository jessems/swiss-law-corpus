"""Where each domain's text comes from: native (structured) or PDF. Writes data/articles.json and SOURCES.md.

Native means the publisher's own structured file (XML, HTML, Word). What is already native in the corpus is
counted from data/versions/; what has been located but not downloaded comes from data/sources.json, which is
kept by hand and says how each number was obtained."""
from __future__ import annotations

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


def rows() -> list[dict]:
    """One row per domain: files, native in the corpus, native located, PDF only."""
    located = json.loads((store.DATA / "sources.json").read_text())["located"]
    f = store.DATA / "articles.json"
    articles = json.loads(f.read_text()) if f.exists() else {}
    out = []
    for src in sync.all_sources():
        ok = [r for r in store.load_versions(src) if r.get("state") == "ok"]
        native = sum(r["format"] != "pdf" for r in ok)
        loc = located.get(src, {"source": "", "files": 0, "exact": True, "basis": ""})
        # a located file counts once: never more than what is still PDF
        extra = min(loc["files"], len(ok) - native)
        out.append({"src": src, "label": label(src), "articles": articles.get(src), "files": len(ok),
                    "native": native, "located": extra, "pdf": len(ok) - native - extra, "exact": loc["exact"],
                    "upper": loc.get("upper", False), "source": loc["source"], "basis": loc["basis"]})
    return out


def total(rs: list[dict]) -> dict:
    return {k: sum(r[k] or 0 for r in rs) for k in ("articles", "files", "native", "located", "pdf")}


def approx(r: dict) -> str:
    return ("up to " if r["upper"] else "" if r["exact"] else "~") + f"{r['located']:,}" if r["located"] else "0"


def by_domain(meta: dict, rs: list[dict]) -> list[tuple[dict, list[dict]]]:
    """Per domain, federal first: every source with its format, period, number of files, status and note."""
    src = {s["id"]: s for s in meta["sources"]}

    def entry(sid: str, files: str, note: str = "", url: str = "") -> dict:
        s = src[sid]
        return {"name": s["name"], "url": url or s["url"], "format": s["format"], "period": s["period"],
                "status": s["status"], "files": files, "note": note or s["note"]}
    out = []
    for r in sorted(rs, key=lambda r: (r["src"] != "fedlex", r["label"])):
        loc = meta["located"].get(r["src"], {})
        held = f"{r['files'] - r['native']:,}"
        if r["src"] == "fedlex":
            es = [entry("fedlex-xml", f"{r['native']:,}"), entry("pdf-fedlex", held),
                  entry("fedlex-word", approx(r), f"{r['basis']} {src['fedlex-word']['note']}"),
                  entry("as", ""), entry("wayback", "")]
        else:
            es = [entry("pdf-lexfind", held)]
            if r["source"]:
                extra = " " + src["odat"]["note"] if r["source"] == "odat" else ""
                es.append(entry(r["source"], approx(r), r["basis"] + extra, loc.get("url", "")))
            elif "portal" in loc:
                es.append({"period": "", "files": "", "note": r["basis"], **loc["portal"]})
        out.append((r, es))
    return out


def share(a: int, b: int) -> str:
    """Rounded percentage that shows 0 or 100 only when it is exactly that."""
    p = round(100 * a / b) if b else 0
    return f"{min(max(p, 1 if a else 0), 100 if a >= b else 99)} %"


def native_shares(r: dict) -> tuple[str, str]:
    """Share of a domain's files in native format: today, and once the located files are in."""
    mark = "" if r["exact"] else "up to " if r["upper"] else "~"
    return share(r["native"], r["files"]), mark + share(r["native"] + r["located"], r["files"])


def write_md() -> None:
    meta = json.loads((store.DATA / "sources.json").read_text())
    names = {s["id"]: s["name"] for s in meta["sources"]}
    rs = rows()
    t = total(rs)
    out = ["# Sources", "", "Generated by `python3 -m swisslaw coverage`; do not edit. "
           f"Native sources surveyed {meta['surveyed']} ([data/sources.json](data/sources.json)).", "",
           "*Native* is the publisher's own structured file (XML, HTML, Word). *Located* means we know where it is "
           "but have not downloaded it. A file is one version of one act in one language. Articles are headings "
           "counted over all versions and languages, so they are approximate and repeat.", "",
           "| Domain | Articles | Files | Native today | Native with located files | Native, in the corpus | Native, located | PDF only | Native source |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r in rs:
        src = names.get(r["source"], "none")
        if r["src"] == "fedlex":
            src = "Fedlex XML; " + src
        out.append(f"| {r['label']} | {r['articles'] or 0:,} | {r['files']:,} | "
                   f"{' | '.join(native_shares(r))} | {r['native']:,} | {approx(r)} | "
                   f"{'' if r['exact'] else '~'}{r['pdf']:,} | {src} |")
    out.append(f"| **Total** | {t['articles']:,} | {t['files']:,} | {share(t['native'], t['files'])} | "
               f"~{share(t['native'] + t['located'], t['files'])} | {t['native']:,} ({100 * t['native'] / t['files']:.0f} %) | "
               f"~{t['located']:,} ({100 * t['located'] / t['files']:.0f} %) | ~{t['pdf']:,} ({100 * t['pdf'] / t['files']:.0f} %) | |")
    out += ["", "## Every source, by domain", "", "Located files would replace PDFs already held, so the rows of a "
            "domain overlap.", "", "| Domain | Source | Format | Period | Files | Status | Note |",
            "|---|---|---|---|---:|---|---|"]
    for r, es in by_domain(meta, rs):
        for n, s in enumerate(es):
            name = f"[{s['name']}]({s['url']})" if s["url"] else s["name"]
            out.append(f"| {'**' + r['label'] + '**' if not n else ''} | {name} | {s['format']} | {s['period']} | "
                       f"{s['files']} | {s['status']} | {s['note']} |")
    (store.ROOT / "SOURCES.md").write_text("\n".join(out) + "\n")
