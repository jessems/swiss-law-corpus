"""Who marked the articles in each domain's texts. Writes data/articles.json and SOURCES.md.

Every file is in one of four categories (CATEGORIES), counted from data/versions/. What is available elsewhere with
official structure but not imported yet comes from data/sources.json, which is kept by hand and says how each number
was obtained."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import threading
from collections import Counter

from . import store, subjects, sync

ARTICLE = re.compile(rb"(?m)^\s*(?:#+\s*)?(?:\*\*)?(?:Art\.?|Artikel|Article|Articolo|ART\.?|\xc2\xa7)"
                     rb"(?:[ \t]|\xc2\xa0)*(?:\d+|premier|unique)")


# key in the rows below -> (name shown, meaning)
CATEGORIES = {
    "native": ("Official structure", "the Confederation or the canton publishes the text with its articles and paragraphs marked"),
    "recovered": ("Recovered from official PDF", "we rebuilt the articles from the tags or the page layout of the official PDF"),
    "third": ("Third-party structure", "an independent edition marked the articles; its words were checked against the official PDF"),
    "pdf": ("Text only", "the words of the PDF, with no articles marked"),
}
AVAILABLE = "Available, not yet imported"
FORMAT = {"pdf": "pdf", "pdf-tagged": "recovered", "pdf-layout": "recovered", "odat": "third"}      # every other format is the publisher's own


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


KEYS = ("files", "native", "read", "recovered", "third", "located", "pdf", "tagged")


def _part(ok: list[dict], loc: dict, tagged: list[int] | None = None) -> dict:
    """The files per category. `read` is `recovered` and `third` together; `located` is the part of the text-only files
    that is available elsewhere, and `pdf` the rest; `tagged` is the part of `pdf` whose files carry tags we have not read, projected from a sample
    [tagged, sampled] of exactly those files."""
    n = Counter(FORMAT.get(r["format"], "native") for r in ok)
    native, read = n["native"], n["recovered"] + n["third"]
    # a located file counts once: never more than what is still plain PDF text
    extra = min(loc["files"], len(ok) - native - read)
    pdf = len(ok) - native - read - extra
    return {"files": len(ok), "native": native, "read": read, "recovered": n["recovered"], "third": n["third"], "located": extra, "pdf": pdf, "how": loc["how"],
            "tagged": round(pdf * tagged[0] / tagged[1]) if tagged else 0}


REPO = "https://github.com/jessems/swiss-law-corpus"


def texts_url(src: str) -> str:
    """Where the extracted texts of a domain are: the `laws` branch holds the latest version of every act not repealed."""
    return f"{REPO}/tree/laws/{'federal' if src == 'fedlex' else src}"


def examples(src: str, current: list[dict]) -> dict[str, dict]:
    """Per `format`, one text in force to look at: the act with the most recorded versions."""
    acts = {a["key"]: a for a in store.read_csv(store.catalog_path(src))}
    n = Counter(r["key"] for r in store.load_versions(src))
    best: dict[str, dict] = {}
    for r in sorted(current, key=lambda r: (-n[r["key"]], r["key"], r["lang"])):
        if r["format"] not in best and acts.get(r["key"], {}).get("path"):
            a = acts[r["key"]]
            best[r["format"]] = {"name": f"{a.get('sr') or a.get('number') or ''} ({r['lang']})".strip(),
                                 "url": f"{REPO}/blob/laws/{a['path']}/{r['lang']}.md"}
    return best


def acts_in_force(src: str, ok: list[dict], now: set[int]) -> list[dict]:
    """Every act in force in the order of the collection: its place (chapter, part), its texts [(lang, format)] and
    how many versions of it are in the corpus."""
    texts: dict[str, list] = {}
    dates: dict[str, set] = {}
    for r in ok:
        dates.setdefault(r["key"], set()).add(r["date"])
        if id(r) in now:
            texts.setdefault(r["key"], []).append((r["lang"], r["format"]))
    place = subjects.placer(src)
    out = [{"at": place(a), "number": a.get("sr") or a.get("number") or "", "title": a.get("title") or a.get("title_de")
            or a.get("title_fr") or a.get("title_it") or "", "path": a["path"], "texts": sorted(texts.get(a["key"], [])),
            "versions": len(dates.get(a["key"], ()))}
           for a in store.read_csv(store.catalog_path(src)) if a["in_force"] == "yes"]

    def order(a: dict) -> tuple:
        last = (a["at"][0] < 0, a["at"])
        return last, [(not x.isdigit(), int(x) if x.isdigit() else 0, x) for x in re.findall(r"\d+|[^\d]+", a["number"])], a["title"]
    return sorted(out, key=order)


def rows() -> list[dict]:
    """One row per domain: files per category; split into `current` (law in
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
        out.append({"acts": acts_in_force(src, ok, now), "src": src, "label": label(src), "articles": articles.get(src), "texts": texts_url(src),
                    "examples": examples(src, [r for r in ok if id(r) in now]), "current": cur, "past": past,
                    **{k: cur[k] + past[k] for k in KEYS},
                    "source": loc["source"], "basis": loc["basis"], "other": loc.get("label", "")})
    return out


def total(rs: list[dict], part: str = "") -> dict:
    return {k: sum((r[part] if part else r)[k] or 0 for r in rs)
            for k in KEYS + (() if part else ("articles",))}


MARK = {"exact": "", "projected": "~", "upper": "up to "}


def approx(p: dict) -> str:
    return MARK[p["how"]] + f"{p['located']:,}" if p["located"] else "0"


def checked_note(src: str) -> str:
    """What the import of structured text found, from data/native/ (law in force) and data/past/."""
    rs = [r for folder in ("native", "past") for r in store.read_csv(store.DATA / folder / f"{src}.csv")]
    n = {k: sum(k in r["result"].split(";")[0] for r in rs) for k in ("no structured text", "words differ", "other date")}
    said = [f"{v:,} {t}" for v, t in ((n["no structured text"], "that have no marked articles there"),
                                      (n["words differ"], "where it lacks text the PDF has, mostly annexes, or the wording differs"),
                                      (n["other date"], "where it has no version of that date")) if v]
    return "Each text was accepted only after a word check against the PDF." + (
        " Not taken from this source: " + ", ".join(said) + "." if said else "")


def tagged_note(r: dict, t: dict) -> str:
    """What the sample says about structure tags inside this canton's PDFs."""
    said = []
    if "current" in t:
        said.append(f"{t['current'][0]} of {t['current'][1]} sampled PDFs in force that are text only")
    if "past" in t:
        said.append(f"{t['past'][0]} of {t['past'][1]} sampled past PDFs")
    return "Text only. PDFs that carry tags: " + ", ".join(said) + "." if said else ""


def by_domain(meta: dict, rs: list[dict]) -> list[tuple[dict, list[dict]]]:
    """Per domain, federal first: every source with format, period, files (in force, past), status and note."""
    src = {s["id"]: s for s in meta["sources"]}

    def entry(sid: str, files: tuple[str, str], note: str = "", url: str = "") -> dict:
        s = src[sid]
        return {"id": sid, "name": s["name"], "url": url or s["url"], "format": s["format"], "period": s["period"],
                "status": s["status"], "files": files, "note": note or s["note"]}
    out = []
    for r in sorted(rs, key=lambda r: (r["src"] != "fedlex", r["label"])):
        loc = meta["located"].get(r["src"], {})
        parts = (r["current"], r["past"])
        held = tuple(f"{p['files'] - p['native'] - p['read']:,}" for p in parts)
        found = tuple(approx(p) for p in parts)
        if r["src"] == "fedlex":
            es = [entry("fedlex-xml", tuple(f"{p['native']:,}" for p in parts)), entry("pdf-fedlex", held),
                  entry("fedlex-word", found, f"{r['basis']} {src['fedlex-word']['note']}"),
                  entry("as", ("", "")), entry("wayback", ("", ""))]
        else:
            es = [entry("pdf-lexfind", held, tagged_note(r, loc.get("tagged", {})))]
            if any(p["read"] for p in parts) and r["source"] == "odat":
                es.append({**entry("odat", tuple(f"{p['read']:,}" for p in parts), src["odat"]["note"] + " " + checked_note(r["src"]) + " " + r["basis"])})
            elif any(p["read"] for p in parts):
                es.append(entry("pdf-layout" if r["src"] == "cantons/sz" else "pdf-tags", tuple(f"{p['read']:,}" for p in parts)))
            if any(p["native"] for p in parts):          # imported: what is in the corpus, and what is still to come
                es.append({**entry(r["source"], tuple(f"{p['native']:,}" for p in parts), checked_note(r["src"]),
                                   loc.get("url", "")), "status": "in the corpus"})
                if r["past"]["located"] and not any(x["files"][1] for x in loc.get("more", [])):
                    es.append({**entry(r["source"], ("", found[1]), r["basis"], loc.get("url", "")), "status": "available"})
            elif r["source"] and r["source"] != "odat":
                own = (found[0], "0") if any(any(x["files"]) for x in loc.get("more", [])) else found
                es.append(entry(r["source"], own, r["basis"], loc.get("url", "")))
            elif "portal" in loc:
                es.append({"period": "", "files": ("", ""), "note": r["basis"], **loc["portal"]})
            for x in loc.get("more", []):
                es.append(entry(x["source"], tuple(x["files"]), x.get("note", ""), x.get("url", "")))
        kinds = {"fedlex-xml": ("akn",), "pdf-fedlex": ("pdf",), "pdf-lexfind": ("pdf",), "pdf-tags": ("pdf-tagged",), "pdf-layout": ("pdf-layout",), "odat": ("odat",)}
        for x in es:                                     # a text to look at, where the source is in the corpus
            of = kinds.get(x.get("id", ""), ("lexwork", "portal-html")) if x["status"] == "in the corpus" else ()
            x["example"] = next((r["examples"][k] for k in of if k in r["examples"]), None)
        out.append((r, es))
    return out


def share(a: int, b: int) -> str:
    """Rounded percentage that shows 0 or 100 only when it is exactly that."""
    p = round(100 * a / b) if b else 0
    return f"{min(max(p, 1 if a else 0), 100 if a >= b else 99)} %"


def native_shares(p: dict) -> tuple[str, str, str]:
    """Share of files: official structure; articles marked by anyone; official structure once the available files
    are imported."""
    mark = MARK[p["how"]] if p["located"] else ""
    return (share(p["native"], p["files"]), share(p["native"] + p["read"], p["files"]),
            mark + share(p["native"] + p["located"], p["files"]))


def write_md() -> None:
    meta = json.loads((store.DATA / "sources.json").read_text())
    names = {s["id"]: s["name"] for s in meta["sources"]}
    rs = rows()
    out = ["# Sources", "", "Generated by `python3 -m swisslaw coverage`; do not edit. "
           f"Sources surveyed {meta['surveyed']} ([data/sources.json](data/sources.json)).", "",
           "Every file belongs to one category, named after who marked its articles:", ""]
    out += [f"* **{name}**: {what}." for name, what in CATEGORIES.values()]
    out += ["", "*Articles marked* is the first three together. *" + AVAILABLE + "* is a status, not a category: files that are "
            "text only today, but for which we know a version with official structure, or a copy of one. A file is one "
            "version of one act in one language. *In force* is the version of each act that applies today; *past* is "
            "every earlier version and every repealed act.", ""]
    for title, part in (("Law in force", "current"), ("Past law", "past")):
        out += [f"## {title}", "",
                "| Domain | Files | Articles marked | Official structure | Recovered from official PDF | Third-party structure | "
                "Text only | of which available, not yet imported | of which PDFs with unread tags | "
                "Official structure once imported | Source of official structure |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]

        def cells(p: dict) -> str:
            now, marked, reach = native_shares(p)
            return (f"{p['files']:,} | {marked} | {p['native']:,} ({now}) | {p['recovered']:,} | {p['third']:,} | "
                    f"{p['files'] - p['native'] - p['read']:,} | {{}} | {'~' + format(p['tagged'], ',') if p['tagged'] else ''} | {{}}")
        for r in rs:
            p = r[part]
            src = (names.get(r["source"]) or r["other"] or "none") if p["located"] or p["native"] else "none"
            more = [names[x["source"]] for x in meta["located"].get(r["src"], {}).get("more", []) if x["files"][1]]
            if part == "past" and more and not p["native"]:
                src = "; ".join(more)
            if r["src"] == "fedlex":
                src = "Fedlex XML" + ("; " + src if p["located"] else "")
            out.append(f"| {r['label']} | {cells(p).format(approx(p), native_shares(p)[2])} | {src} |")
        t = total(rs, part)
        some = "~" if t["located"] else ""
        out += [f"| **Total** | {cells({**t, 'how': 'projected'}).format(some + format(t['located'], ','), native_shares({**t, 'how': 'projected'})[2])} | |", ""]
    out += ["## Every source, by domain", "", "The first column links to the extracted texts (branch `laws`), the column *Example* to one of them. "
            "Available files would replace text we already hold, so the rows of a "
            "domain overlap.", "", "| Domain | Source | Format | Period | Files in force | Past files | Status | Example | Note |",
            "|---|---|---|---|---:|---:|---|---|---|"]
    for r, es in by_domain(meta, rs):
        for n, s in enumerate(es):
            name = f"[{s['name']}]({s['url']})" if s["url"] else s["name"]
            ex = f"[{s['example']['name']}]({s['example']['url']})" if s["example"] else ""
            out.append(f"| {f"**[{r['label']}]({r['texts']})**" if not n else ''} | {name} | {s['format']} | {s['period']} | "
                       f"{s['files'][0]} | {s['files'][1]} | {s['status']} | {ex} | {s['note']} |")
    (store.ROOT / "SOURCES.md").write_text("\n".join(out) + "\n")
