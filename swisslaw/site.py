"""The dashboard (GitHub Pages): one static page built from the tables in data/."""
from __future__ import annotations

import json
import shutil
from html import escape as e
from pathlib import Path

from . import sources, store, subjects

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


CLASS = {"native": "a", "recovered": "d", "third": "t", "pdf": "c"}
MADE = {"akn": "XML published by Fedlex", "lexwork": "Structured web text (HTML) published by the canton",
        "portal-html": "Structured web pages (HTML) published by the canton",
        "pdf-tagged": "Official PDF whose tags mark headings and paragraphs",
        "pdf-layout": "Official PDF whose page layout shows headings and paragraphs",
        "odat": "Web pages (HTML) of ODAT, words checked against the official PDF", "pdf": "Words extracted from the official PDF"}


def _made(r: dict, key: str) -> str:
    """What the texts of one category are made from in this domain."""
    return next((MADE[f] for f in r["examples"] if sources.FORMAT.get(f, "native") == key),
                MADE["akn"] if key == "native" and r["src"] == "fedlex" else {"native": MADE["lexwork"], "pdf": MADE["pdf"]}.get(key, ""))


def _types(r: dict) -> str:
    """How the two bars of a domain are built up: one line per type of data."""
    cur, past = r["current"], r["past"]
    left = [p["located"] + p["pdf"] for p in (cur, past)]
    out = []
    for key, (name, _) in sources.CATEGORIES.items():
        n = left if key == "pdf" else [cur[key], past[key]]
        if not any(n):
            continue
        ex = next((x for f, x in r["examples"].items() if sources.FORMAT.get(f, "native") == key), None)
        one = (f'<button type="button" class="only" data-only="{CLASS[key]}" title="Show only these laws below">{_n(n[0])}</button>'
               if n[0] else "0")
        note = ""
        if key == "pdf" and any(p["located"] for p in (cur, past)):
            note = " For " + " and ".join(f"{sources.approx(p)} {w}" for p, w in ((cur, "in force"), (past, "past")) if p["located"]) \
                + " files a version with official structure exists elsewhere; not yet imported (striped)."
        out.append(f'<tr><th scope="row"><i class="{CLASS[key]}0"></i>{e(name)}<small>{e(_made(r, key))}.{e(note)}</small></th>'
                   f'<td class="n">{one}<small>{sources.share(n[0], cur["files"])}</small></td>'
                   f'<td class="n">{_n(n[1])}<small>{sources.share(n[1], past["files"])}</small></td>'
                   f'<td>{f"""<a href="{e(ex["url"])}">{e(ex["name"])}</a>""" if ex else ""}</td></tr>')
    return ('<table class="types"><thead><tr><th scope="col">Type of data</th><th scope="col" class="n">In force</th>'
            '<th scope="col" class="n">Past</th><th scope="col">See a text</th></tr></thead><tbody>' + "".join(out) + "</tbody></table>")


def _tally(acts: list[dict]) -> dict[str, int]:
    n = dict.fromkeys(CLASS, 0)
    for a in acts:
        for _, f in a["texts"]:
            n[sources.FORMAT.get(f, "native")] += 1
    return n


def _chapters(r: dict) -> str:
    """One line per chapter of the collection: name, a bar as long as the chapter is large, and room for its acts."""
    tree, en = subjects.load(r["src"])["chapters"], subjects.english(r["src"])
    groups: dict[int, list[dict]] = {}
    for a in r["acts"]:
        groups.setdefault(a["at"][0], []).append(a)
    tallies = {c: _tally(acts) for c, acts in groups.items()}
    most = max(sum(t.values()) for t in tallies.values()) or 1
    out, intl = [], False
    for c in [*range(len(tree)), -1]:
        if c not in groups:
            continue
        ch = tree[c] if c >= 0 else {"id": "–", "title": "No number in the collection"}
        if r["src"] == "fedlex" and (c == 0 or ch["id"].startswith("0.") and not intl):
            intl = c > 0
            out.append(f'<h6>{"International law (treaties)" if intl else "National law"}</h6>')
        name, t = en.get(ch["id"], ch["title"]), tallies[c]
        n = sum(t.values())
        segs = "".join(f'<i class="{CLASS[k]}" style="flex-grow:{v}"></i>' for k, v in t.items() if v)
        tip = "|".join([name, f"{_n(n)} files, {_n(len(groups[c]))} acts"] + [f"{sources.CATEGORIES[k][0]}: {_n(v)}" for k, v in t.items() if v])
        out.append(f'<details class="ch" data-c="{c}"><summary data-tip="{e(tip)}"><span class="no">{e(ch["id"].replace("Band ", ""))}</span>'
                   f'<span class="nm">{e(name)}{f"<small>{e(ch['title'])}</small>" if name != ch["title"] else ""}</span>'
                   f'<span class="bar"><span style="width:{100 * n / most:.1f}%">{segs}</span></span>'
                   f'<span class="n ct">{_n(n)}</span></summary><div class="acts"></div></details>')
    return "".join(out)


def _details(r: dict, entries: list[dict]) -> str:
    """One domain, opened: how its bars are built up, its laws by subject, and where the texts come from."""
    css = {"in the corpus": "in", "available": "loc", "helper": "help"}
    src = []
    for s in entries:
        name = f'<a href="{e(s["url"])}">{e(s["name"])}</a>' if s["url"] else e(s["name"])
        meta = ", ".join(x for x in (s["format"], s["period"]) if x)
        status = "helper only" if s["status"] == "helper" else s["status"]
        files = (f'<b>{s["files"][0]}</b> in force<br><b>{s["files"][1]}</b> past' if any(s["files"]) else "")
        src.append(f'<li><div>{name}<small>{e(meta)}</small></div><div class="st {css.get(s["status"], "no")}">'
                   f'{e(status[0].upper() + status[1:])}</div><div class="fl">{files}</div><p>{e(s["note"])}</p></li>')
    name, code = _name(r["label"]), r["label"].lower()
    kinds = "".join(f'<option value="{CLASS[k]}">{sources.CATEGORIES[k][0]}</option>' for k, v in _tally(r["acts"]).items() if v)
    langs = len({la for a in r["acts"] for la, _ in a["texts"]})
    return (f'<div class="top"><h4>{e(name)}</h4><a href="{e(r["texts"])}">All texts on GitHub</a></div>'
            f'<div class="pair">{_whole(r["current"], "In force", "")}{_whole(r["past"], "Past", "")}</div>{_types(r)}'
            f'<div class="top"><h5>Laws in force by subject</h5><div class="find"><input type="search" placeholder="Number or title" '
            f'aria-label="Find a law in force, {e(name)}"><select aria-label="Type of data, {e(name)}"><option value="">All types of data</option>'
            f'{kinds}</select></div></div><p class="note">{_n(len(r["acts"]))} laws'
            f'{f" in up to {langs} languages, one file per language" if langs > 1 else ""}. The longer the bar, the more files. '
            f'Open a subject to see its laws and go to their texts.</p>'
            f'<div class="chs" data-acts="acts/{code}.json">{_chapters(r)}</div><p class="none" hidden>No law matches.</p>'
            f'<details class="from"><summary>Sources and checks</summary><ul class="srcs">{"".join(src)}</ul></details>')


def act_list(r: dict) -> dict:
    """The acts in force of one domain, as the page loads them: [chapter, part, number, title, path, texts, versions]."""
    parts = [[f"{pid} {title}" for pid, title in ch["parts"]] for ch in subjects.load(r["src"])["chapters"]]
    return {"parts": parts, "acts": [[*a["at"], a["number"], a["title"], a["path"],
                                      " ".join(f"{la}:{CLASS[sources.FORMAT.get(f, 'native')]}" for la, f in dict(a["texts"]).items()), a["versions"]]
                                     for a in r["acts"]]}


def source_rows(rs: list[dict], meta: dict) -> str:
    """One <tbody> per domain: a summary row, and a row with its sources that opens on demand."""
    out = []
    for r, entries in sources.by_domain(meta, rs):
        fed = r["src"] == "fedlex"
        cur, did = r["current"], "src-" + r["label"].lower()
        have = {k: cur[k] for k in CLASS} | {"pdf": cur["pdf"] + cur["located"]}
        main = max(have, key=have.get)                   # the type of data most of the law in force has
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
            f'title="{e(_name(r["label"]))}: show details">{_flag(r["label"], 22)}{e(r["label"])}</button></th>'
            f'{cells}<td class="s"><i class="{CLASS[main]}0"></i>{e(sources.CATEGORIES[main][0])}</td>'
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
    if not n:
        return ""
    return (f'<div class="w"><p><b>{title}</b> <span>{note} {_n(n)} files.</span></p>'
            f'<div class="whole" role="img" aria-label="{title}: {_spoken(t)}">{segs}</div></div>')


def _left(r: dict) -> int:
    """Files of law in force that are text only."""
    return r["current"]["files"] - r["current"]["native"] - r["current"]["read"]


def render(rs: list[dict] | None = None) -> str:
    cov = json.loads((store.DATA / "coverage.json").read_text())
    meta = json.loads((store.DATA / "sources.json").read_text())
    rs = rs or sources.rows()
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
    rs = sources.rows()
    (d / "index.html").write_text(render(rs))
    (d / "acts").mkdir(exist_ok=True)
    for r in rs:
        (d / "acts" / f"{r['label'].lower()}.json").write_text(json.dumps(act_list(r), ensure_ascii=False, separators=(",", ":")))
    shutil.copytree(store.ROOT / "site" / "flags", d / "flags", dirs_exist_ok=True)
    return str(d / "index.html")
