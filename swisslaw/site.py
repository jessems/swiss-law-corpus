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


def _bar(r: dict) -> str:
    segs = []
    for cls, name, v in (("a", "Native, in the corpus", r["native"]), ("b", "Native, located", r["located"]),
                         ("c", "PDF only", r["pdf"])):
        if v:
            share = 100 * v / r["files"]
            segs.append(f'<i class="{cls}" style="flex-grow:{v}" tabindex="0" data-tip="{e(_name(r["label"]))}|{_n(v)} files'
                        f'|{name}|{share:.0f} % of {_n(r["files"])}"></i>')
    return f'<div class="bar" role="img" aria-label="{e(r["label"])}: {_n(r["native"])} native in the corpus, ' \
           f'{_n(r["located"])} native located, {_n(r["pdf"])} PDF only">{"".join(segs)}</div>'


def source_rows(rs: list[dict], names: dict) -> str:
    out = []
    order = sorted(rs, key=lambda r: (r["src"] != "fedlex", r["label"]))
    for r in order:
        src = names.get(r["source"], "None usable yet")
        if r["src"] == "fedlex":
            src = "Fedlex XML, " + src
        fed = r["src"] == "fedlex"
        now, reach = sources.native_shares(r)
        out.append(
            f'<tr{" class=fed" if fed else ""} data-label="{e(r["label"])}" data-pdf="{r["pdf"]}" data-files="{r["files"]}" '
            f'data-native="{(r["native"] + r["located"]) / r["files"]:.5f}">'
            f'<th scope="row" title="{e(_name(r["label"]))}"><span class="dn">{_flag(r["label"], 22)}{e(r["label"])}</span></th><td class="n p">{now}</td><td class="n p">{reach}</td><td class="n">{_k(r["articles"] or 0)}</td><td class="n">{_n(r["files"])}</td>'
            f'<td class="b">{_bar(r)}</td><td class="n">{_n(r["native"])}</td><td class="n">{sources.approx(r)}</td>'
            f'<td class="n">{"" if r["exact"] else "~"}{_n(r["pdf"])}</td>'
            f'<td class="s">{e(src)}</td></tr>')
    return "".join(out)


def _source_list(meta: dict, rs: list[dict]) -> str:
    css = {"in the corpus": "in", "located": "loc", "helper": "help"}
    out = []
    for r, es in sources.by_domain(meta, rs):
        name = _name(r["label"])
        full = f"<small>{e(name)}</small>" if name != r["label"] else ""
        now, reach = sources.native_shares(r)
        full += f'<small class="nat">Native: <b>{now}</b> today<br><b>{reach}</b> with located</small>'
        head = (f'<th scope="rowgroup" rowspan="{len(es)}"><span class="dn">{_flag(r["label"], 28)}'
                f'<span>{e(r["label"])}{full}</span></span></th>')
        for n, s in enumerate(es):
            link = f'<a href="{e(s["url"])}">{e(s["name"])}</a>' if s["url"] else e(s["name"])
            status = "helper only" if s["status"] == "helper" else s["status"]
            out.append(f'{"<tbody>" if not n else ""}<tr>{head if not n else ""}<td class="nm">{link}</td>'
                       f'<td>{e(s["format"])}</td><td>{e(s["period"])}</td><td class="n">{s["files"]}</td>'
                       f'<td><span class="st {css.get(s["status"], "no")}">{e(status[0].upper() + status[1:])}</span></td>'
                       f'<td>{e(s["note"])}</td></tr>')
        out.append("</tbody>")
    return "".join(out)


def render() -> str:
    cov = json.loads((store.DATA / "coverage.json").read_text())
    meta = json.loads((store.DATA / "sources.json").read_text())
    rs = sources.rows()
    t = sources.total(rs)
    c = committed(cov)
    v = {f"c_{k}": x for k, x in c.items()}
    v.update(repo=REPO, date=e(cov["date"]), surveyed=e(meta["surveyed"]),
             rows=source_rows(rs, {s["id"]: s["name"] for s in meta["sources"]}), sources=_source_list(meta, rs),
             t_articles=_k(t["articles"]), t_files=_n(t["files"]), t_native=_n(t["native"]), t_located=_n(t["located"]),
             t_pdf=_n(t["pdf"]), w_native=str(t["native"]), w_located=str(t["located"]), w_pdf=str(t["pdf"]),
             p_native=f"{100 * t['native'] / t['files']:.0f}", p_located=f"{100 * t['located'] / t['files']:.0f}",
             p_pdf=f"{100 * t['pdf'] / t['files']:.0f}", p_reach=f"{100 * (t['native'] + t['located']) / t['files']:.0f}",
             n_text=_n(t["files"] - t["native"]), p_text=f"{100 * (t['files'] - t['native']) / t['files']:.0f}")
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
