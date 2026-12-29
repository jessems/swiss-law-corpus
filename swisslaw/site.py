"""The dashboard (GitHub Pages): one static page built from the tables in data/."""
from __future__ import annotations

import json
import shutil
from html import escape as e
from pathlib import Path

from . import sources, store

REPO = sources.REPO


NAMES = dict(
    ag="Aargau", ai="Appenzell Innerrhoden", ar="Appenzell Ausserrhoden", be="Bern", bl="Basel-Landschaft",
    bs="Basel-Stadt", fr="Fribourg", ge="Geneva", gl="Glarus", gr="Graubünden", ju="Jura", lu="Lucerne",
    ne="Neuchâtel", nw="Nidwalden", ow="Obwalden", sg="St. Gallen", sh="Schaffhausen", so="Solothurn",
    sz="Schwyz", tg="Thurgau", ti="Ticino", ur="Uri", vd="Vaud", vs="Valais", zg="Zug", zh="Zurich")


def _name(label: str) -> str:
    return NAMES.get(label.lower(), label)


def _flag(label: str, size: int) -> str:
    code = "ch" if label == "Federal" else label.lower()
    return f'<img class="flag" src="flags/{code}.svg" alt="" width="{size}" height="{size}">'


def _n(x: int) -> str:
    return f"{x:,}"


def _k(x: int) -> str:
    return f"{x / 1e6:.2f}M" if x >= 1e6 else f"{round(x / 1000):,}K" if x >= 1000 else str(x)


def committed(cov: dict) -> dict:
    t = cov["total"]
    tiles, gaps = [], []
    for src, s in cov["sources"].items():
        miss = s["versions"] - s["versions_with_text"]
        tiles.append((src != "fedlex", sources.label(src), s, miss))
        if s["files_absent"] or s["files_failed"] or s["files_pending"]:
            gaps.append((sources.label(src), s))
    tiles.sort(key=lambda x: (x[0], x[1]))
    html = "".join(
        f'<li class="tile{" wide" if not c else ""}" tabindex="0" data-tip="{e(_name(name))}|{_n(s["versions_with_text"])} of '
        f'{_n(s["versions"])} versions|{_n(s["acts_in_force_with_text"])} of {_n(s["acts_in_force"])} acts in force|last sync '
        f'{e(s["last_sync"])}">{_flag(name, 40)}<b>{e(name)}</b><span>{sources.pct(s["versions_with_text"], s["versions"], 1)}</span>'
        f'<i class="meter"><i style="width:{100 * s["versions_with_text"] / max(s["versions"], 1):.2f}%"></i></i></li>'
        for c, name, s, miss in tiles)
    parts = []
    for key, text in (("files_absent", "scans without a text layer"), ("files_failed", "failed downloads"),
                      ("files_pending", "waiting for the next sync")):
        if t[key]:
            where = ", ".join(f"{lab} {s[key]}" for lab, s in gaps if s[key])
            parts.append(f"{_n(t[key])} {text} ({where})")
    gap = ("Still missing: " + "; ".join(parts) + ".") if parts else "Nothing is missing."
    return {"pct": sources.pct(t["versions_with_text"], t["versions"], 2), "tiles": html, "gap": e(gap),
            "have": _n(t["versions_with_text"]), "want": _n(t["versions"]), "acts": _n(t["acts_with_text"]),
            "inforce": sources.pct(t["acts_in_force_with_text"], t["acts_in_force"], 1),
            "inforce_n": _n(t["acts_in_force"]), "files": _n(t["files_ok"]), "future": _n(t["future_versions"])}


PARTS = (("current", "in force"), ("past", "past"))


SHOWN = (("a", "native"), ("d", "recovered"), ("t", "third"))      # colour class, category; text only comes last


def _spoken(p: dict) -> str:
    return ", ".join([f"{sources.CATEGORIES[k][0]} {_n(p[k])}" for _, k in SHOWN]
                     + [f"text only {_n(p['located'] + p['pdf'])}, of which available elsewhere about {_n(p['located'])}"])


def _bar(r: dict, part: str, word: str) -> str:
    p, name = r[part], _name(r["label"])
    segs = []
    for cls, what, v in (*((c, sources.CATEGORIES[k][0], p[k]) for c, k in SHOWN),
                         ("b", "Text only; " + sources.AVAILABLE.lower(), p["located"]), ("c", "Text only", p["pdf"])):
        if v:
            segs.append(f'<i class="{cls}" style="flex-grow:{v}" tabindex="0" data-tip="{e(name)}, {word}|{_n(v)} files'
                        f'|{what}|{sources.share(v, p["files"])} of {_n(p["files"])}"></i>')
    return f'<div class="bar" role="img" aria-label="{e(name)}, {word}: {_spoken(p)}">{"".join(segs)}</div>'


def _details(r: dict, entries: list[dict]) -> str:
    """The sources of one domain, shown when its row is opened."""
    css = {"in the corpus": "in", "available": "loc", "helper": "help"}
    out = []
    for s in entries:
        name = f'<a href="{e(s["url"])}">{e(s["name"])}</a>' if s["url"] else e(s["name"])
        meta = ", ".join(x for x in (s["format"], s["period"]) if x)
        status = "helper only" if s["status"] == "helper" else s["status"]
        files = (f'<b>{s["files"][0]}</b> in force<br><b>{s["files"][1]}</b> past<br>' if any(s["files"]) else "")
        if s["example"]:
            files += f'<a href="{e(s["example"]["url"])}">Example: {e(s["example"]["name"])}</a>'
        out.append(f'<li><div>{name}<small>{e(meta)}</small></div><div class="st {css.get(s["status"], "no")}">'
                   f'{e(status[0].upper() + status[1:])}</div><div class="fl">{files}</div><p>{e(s["note"])}</p></li>')
    title = (f'<h4>{e(_name(r["label"]))}</h4>' if r["src"] != "fedlex" else '') + \
        f'<a class="all" href="{e(r["texts"])}">All extracted texts on GitHub</a>'
    return f'{title}<ul class="srcs">{"".join(out)}</ul>'


def source_rows(rs: list[dict], meta: dict) -> str:
    """One <tbody> per domain: a summary row, and a row with its sources that opens on demand."""
    names = {s["id"]: s["name"] for s in meta["sources"]}
    out = []
    for r, entries in sources.by_domain(meta, rs):
        fed = r["src"] == "fedlex"
        src = ("Fedlex XML, Word files" if fed else ("ODAT (independent edition)" if r["source"] == "odat" else "Tags in the PDF") if r["current"]["read"] > r["current"]["native"]
               else names.get(r["source"]) or r["other"] or "None usable yet")
        cur, did = r["current"], "src-" + r["label"].lower()
        cells = ""
        for part, word in PARTS:
            now, structured, reach = sources.native_shares(r[part])
            cells += (f'<td class="n g">{_n(r[part]["files"])}</td><td class="n p">{now}</td>'
                      f'<td class="n p">{structured if part == "current" else reach}</td>'
                      f'<td class="b {part}">{_bar(r, part, word)}</td>')
        out.append(
            f'<tbody{" class=fed" if fed else ""} data-label="{e(r["label"])}" data-pdf="{_left(r)}" data-files="{r["files"]}" '
            f'data-native="{(cur["native"] + cur["read"]) / cur["files"]:.5f}"><tr class="sum">'
            f'<th scope="row"><button type="button" class="dn" aria-expanded="true" aria-controls="{did}" '
            f'title="{e(_name(r["label"]))}: show sources">{_flag(r["label"], 22)}{e(r["label"])}</button></th>'
            f'{cells}<td class="s">{e(src)}</td>'
            f'<td class="x"><a href="{e(r["texts"])}" aria-label="Extracted texts, {e(_name(r["label"]))}">Browse</a></td></tr>'
            f'<tr class="det" id="{did}"><td colspan="11"><div class="box">{_details(r, entries)}</div></td></tr></tbody>')
    return "".join(out)


def _whole(t: dict, title: str, note: str) -> str:
    n = t["files"]
    segs = "".join(
        f'<i class="{cls}" style="flex:{v} 1 0" tabindex="0" data-tip="{title}|{mark}{_n(v)} files|{what}|{sources.share(v, n)}">{sources.share(v, n) if v / n > .04 else ""}</i>'
        for cls, what, mark, v in (*((c, sources.CATEGORIES[k][0], "", t[k]) for c, k in SHOWN),
                                   ("b0", "Text only; " + sources.AVAILABLE.lower(), "~", t["located"]),
                                   ("c0", "Text only", "~" if t["located"] else "", t["pdf"])) if v)
    return (f'<div class="w"><p><b>{title}</b> <span>{note} {_n(n)} files.</span></p>'
            f'<div class="whole" role="img" aria-label="{title}: {_spoken(t)}">{segs}</div></div>')


def _left(r: dict) -> int:
    """Files of law in force that are text only."""
    return r["current"]["files"] - r["current"]["native"] - r["current"]["read"]


def render() -> str:
    cov = json.loads((store.DATA / "coverage.json").read_text())
    meta = json.loads((store.DATA / "sources.json").read_text())
    rs = sources.rows()
    t, cur, past = sources.total(rs), sources.total(rs, "current"), sources.total(rs, "past")
    c = committed(cov)
    v = {f"c_{k}": x for k, x in c.items()}
    v.update(repo=REPO, date=e(cov["date"]), surveyed=e(meta["surveyed"]),
             rows=source_rows(rs, meta),
             t_articles=_k(t["articles"]), n_text=_n(t["files"] - t["native"] - t["read"]),
             p_text=sources.share(t["files"] - t["native"] - t["read"], t["files"]).replace(" %", ""),
             whole=_whole(cur, "Law in force", "The version of each act that applies today.")
             + _whole(past, "Past law", "Every earlier version, and every repealed act."),
             cur_struct=sources.share(cur["native"] + cur["read"], cur["files"]).replace(" ", "&nbsp;"),
             cur_left=_n(cur["files"] - cur["native"] - cur["read"]), cur_tagged=_n(cur["tagged"]),
             cur_avail=(f"For about {_n(cur['located'])} of them a version with official structure is available."
                        if cur["located"] else "We know no complete version of them with official structure."),
             gap4=", ".join(f"{_name(r['label'])} {_n(_left(r))}" for r in sorted(rs, key=lambda r: -_left(r))[:6]))
    for k, p in (("cur", cur), ("past", past)):
        v.update({f"{k}_files": _n(p["files"]), f"{k}_now": sources.share(p["native"], p["files"]).replace(" ", "&nbsp;"),
                  f"{k}_reach": sources.share(p["native"] + p["located"], p["files"]).replace(" ", "&nbsp;")})
    page = (store.ROOT / "site" / "template.html").read_text()
    for k, x in v.items():
        page = page.replace("{{" + k + "}}", x)
    if "{{" in page:
        raise ValueError("unfilled placeholder: " + page[page.index("{{"):][:40])
    return page


def write(out: str) -> str:
    d = Path(out)
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(render())
    shutil.copytree(store.ROOT / "site" / "flags", d / "flags", dirs_exist_ok=True)
    return str(d / "index.html")
