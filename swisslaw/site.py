"""The dashboard (GitHub Pages): one static page built from the tables in data/."""
from __future__ import annotations

import json
import shutil
from html import escape as e
from pathlib import Path

from . import sources, store

REPO = "https://github.com/jessems/swiss-law-corpus"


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


def _bar(r: dict, part: str, word: str) -> str:
    p, name = r[part], _name(r["label"])
    segs = []
    for cls, what, v in (("a", "Native, in the corpus", p["native"]), ("b", "Native, located", p["located"]),
                         ("c", "PDF only", p["pdf"])):
        if v:
            segs.append(f'<i class="{cls}" style="flex-grow:{v}" tabindex="0" data-tip="{e(name)}, {word}|{_n(v)} files'
                        f'|{what}|{sources.share(v, p["files"])} of {_n(p["files"])}"></i>')
    return f'<div class="bar" role="img" aria-label="{e(name)}, {word}: {_n(p["native"])} native in the corpus, ' \
           f'{_n(p["located"])} native located, {_n(p["pdf"])} PDF only">{"".join(segs)}</div>'


def source_rows(rs: list[dict], names: dict) -> str:
    out = []
    for r in sorted(rs, key=lambda r: (r["src"] != "fedlex", r["label"])):
        fed = r["src"] == "fedlex"
        src = "Fedlex XML, Word files" if fed else names.get(r["source"], "None usable yet")
        cur = r["current"]
        cells = ""
        for part, word in PARTS:
            now, reach = sources.native_shares(r[part])
            cells += (f'<td class="n g">{_n(r[part]["files"])}</td><td class="n p">{now}</td><td class="n p">{reach}</td>'
                      f'<td class="b {part}">{_bar(r, part, word)}</td>')
        out.append(
            f'<tr{" class=fed" if fed else ""} data-label="{e(r["label"])}" data-pdf="{cur["pdf"]}" data-files="{r["files"]}" '
            f'data-native="{(cur["native"] + cur["located"]) / cur["files"]:.5f}">'
            f'<th scope="row" title="{e(_name(r["label"]))}"><span class="dn">{_flag(r["label"], 22)}{e(r["label"])}</span></th>'
            f'{cells}<td class="s">{e(src)}</td></tr>')
    return "".join(out)


def _whole(t: dict, title: str, note: str) -> str:
    n = t["files"]
    segs = "".join(
        f'<i class="{cls}" style="flex:{v} 1 0" tabindex="0" data-tip="{title}|{mark}{_n(v)} files|{what}">{sources.share(v, n)}</i>'
        for cls, what, mark, v in (("a", "Native, in the corpus", "", t["native"]), ("b0", "Native, located", "~", t["located"]),
                                   ("c0", "PDF only", "~", t["pdf"])) if v)
    return (f'<div class="w"><p><b>{title}</b> <span>{note} {_n(n)} files.</span></p>'
            f'<div class="whole" role="img" aria-label="{title}: {_n(t["native"])} files native in the corpus, about '
            f'{_n(t["located"])} native located, about {_n(t["pdf"])} PDF only">{segs}</div></div>')


def _source_list(meta: dict, rs: list[dict]) -> str:
    css = {"in the corpus": "in", "located": "loc", "helper": "help"}
    out = []
    for r, es in sources.by_domain(meta, rs):
        name = _name(r["label"])
        full = f"<small>{e(name)}</small>" if name != r["label"] else ""
        cur, past = (sources.native_shares(r[p])[1] for p, _ in PARTS)
        full += f'<small class="nat">Native, with located:<br><b>{cur}</b> in force<br><b>{past}</b> past</small>'
        head = (f'<th scope="rowgroup" rowspan="{len(es)}"><span class="dn">{_flag(r["label"], 28)}'
                f'<span>{e(r["label"])}{full}</span></span></th>')
        for n, s in enumerate(es):
            link = f'<a href="{e(s["url"])}">{e(s["name"])}</a>' if s["url"] else e(s["name"])
            status = "helper only" if s["status"] == "helper" else s["status"]
            out.append(f'{"<tbody>" if not n else ""}<tr>{head if not n else ""}<td class="nm">{link}</td>'
                       f'<td>{e(s["format"])}</td><td>{e(s["period"])}</td><td class="n">{s["files"][0]}</td><td class="n">{s["files"][1]}</td>'
                       f'<td><span class="st {css.get(s["status"], "no")}">{e(status[0].upper() + status[1:])}</span></td>'
                       f'<td>{e(s["note"])}</td></tr>')
        out.append("</tbody>")
    return "".join(out)


def render() -> str:
    cov = json.loads((store.DATA / "coverage.json").read_text())
    meta = json.loads((store.DATA / "sources.json").read_text())
    rs = sources.rows()
    t, cur, past = sources.total(rs), sources.total(rs, "current"), sources.total(rs, "past")
    c = committed(cov)
    v = {f"c_{k}": x for k, x in c.items()}
    v.update(repo=REPO, date=e(cov["date"]), surveyed=e(meta["surveyed"]),
             rows=source_rows(rs, {s["id"]: s["name"] for s in meta["sources"]}), sources=_source_list(meta, rs),
             t_articles=_k(t["articles"]), n_text=_n(t["files"] - t["native"]),
             p_text=sources.share(t["files"] - t["native"], t["files"]).replace(" %", ""),
             whole=_whole(cur, "Law in force", "The version of each act that applies today.")
             + _whole(past, "Past law", "Every earlier version, and every repealed act."),
             cur_pdf=_n(cur["pdf"]), gap4=", ".join(
                 f"{_name(r['label'])} {_n(r['current']['pdf'])}"
                 for r in sorted(rs, key=lambda r: -r["current"]["pdf"])[:4]))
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
