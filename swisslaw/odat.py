"""Structured text of Zurich's law from odat.ch, an independent edition.

The canton publishes its law as PDF only. ODAT (Forma Legis, https://www.odat.ch) offers the same acts as HTML in
which every heading, article, margin title, paragraph, list item, table and footnote is marked, for general use under
CC BY 4.0 where protection exists. It is not an official publication and does not say how the structure was made, so
its text counts as structured, never as native, and like every other source it is accepted only when its words agree
with the canton's PDF.

Zurich's PDFs print the number of the issue of the collection they belong to in the page footer ("1. 4. 26 - 132").
ODAT files each version under that number, so the version is matched exactly.
"""
from __future__ import annotations

import gzip
import json
import re
import time
from collections import Counter
from pathlib import Path

from . import net
from .lexwork import _Node, _parse, _ws
from .portals import _Page

API, PAGES = "api.odat.ch", "zh.odat.ch"
LIST = f"https://{API}/api/v1/datasets/laws?collection=zh&language=de"
LIST_MAX_AGE = 6 * 86400
LICENSE = "CC BY 4.0, Forma Legis (odat.ch); converted to Markdown"
net.HOSTS.setdefault(API, (1.05, ("/api/v1/datasets/laws",)))
net.HOSTS.setdefault(PAGES, (1.05, ("/cc/",)))

FOOTER = re.compile(r"(?m)^\s*\d{1,2}\. ?\d{1,2}\. ?\d\d ?[-–] ?(\d{1,3}[a-z]?)\s*$")
_laws: dict[str, list[str]] = {}


def issue(plain: str) -> str:
    """The issue number a Zurich PDF prints in its footers, as three digits; '' when it prints none."""
    top = Counter(FOOTER.findall(plain)).most_common(1)
    return top[0][0].zfill(3) if top else ""


def laws() -> dict[str, list[str]]:
    """Number of an act -> the issues ODAT has a text for, newest first. {} when the list cannot be had."""
    if not _laws:
        p = net.cache_dir() / "odat" / "laws.json"
        if not p.exists() or time.time() - p.stat().st_mtime > LIST_MAX_AGE:
            data = net.get(LIST, accept="application/json", tries=3)
            if data:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
        if p.exists():
            for e in json.loads(p.read_bytes())["entries"]:
                _laws[e["identity"]["refno_law"]] = [v["reference"]["refno_version"] for v in e["versions"]
                                                     if v["text_available"]]
    return _laws


def pick(issues: list[str], printed: str) -> str:
    """The issue whose text belongs to a PDF. An act that was never reissued has only the issue 000; there, and
    where the PDF prints no number, the only text there is may be compared. A neighbouring issue never is."""
    if printed in issues:
        return printed
    return issues[0] if len(issues) == 1 and (issues[0] == "000" or not printed) else ""


def page_url(number: str, version: str) -> str:
    return f"https://{PAGES}/cc/{number}-{version}.html"


def raw_path(number: str, version: str) -> Path:
    return net.cache_dir() / "odat" / f"{number}-{version}.html.gz"


def read_page(number: str, version: str) -> bytes | None:
    p = raw_path(number, version)
    if p.exists():
        return gzip.decompress(p.read_bytes())
    data = net.get(page_url(number, version), accept="text/html", tries=3, timeout=60)
    if data:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(gzip.compress(data, mtime=0))
    return data


class _Odat(_Page):
    @staticmethod
    def note_ref(n: _Node) -> str:
        m = re.search(r"#(seq-\d+-ftn-\d+)$", n.attrs.get("href") or "") if n.tag == "a" else None
        return m[1] if m else ""

    def note(self, p: _Node) -> None:
        body = p.find("span", "footnote-content")
        self.note_text[p.attrs.get("id", "")] = re.sub(r"\s+([.,;:)])", r"\1", self.text(body)).replace("( ", "(") if body else ""

    def provision(self, box: _Node) -> None:
        head = box.find("div", "provision-header")
        names, number = [], ""
        for k in (head.find("span", "ph-content") or head).kids if head else []:
            if isinstance(k, _Node) and k.has("provision"):
                number = self.text(k)
            elif isinstance(k, _Node) and k.has("marginalia"):
                names.append(self.text(k).replace("*", ""))
            elif isinstance(k, _Node) and not k.has("marginalia-sep"):
                number += self.text(k)                       # the mark of a note
        m = re.match(r"(§+|Art\.?|Artikel)\s*(\d+)\s*((?:bis|ter|quater|quinquies|[a-z])?)\b\.?\s*(.*)$", number)
        label = f"{m[1]} {m[2]}{m[3]}{m[4]}" if m else number
        self.flush()
        self.put("###### " + _ws(f"{label} {' – '.join(names)}"))
        self.walk([k for k in box.kids if k is not head])

    def walk(self, kids: list, lead: str = "") -> None:
        """`lead`: the number of the paragraph that the next line of text opens."""
        for k in kids:
            if not isinstance(k, _Node):
                if k.strip():
                    self.put(lead + self.text(k))
                    lead = ""
                continue
            h = re.fullmatch(r"h([1-6])", k.tag)
            if k.tag in ("hr", "summary", "script", "style", "svg", "aside", "dialog") or k.attrs.get("id") == "annex-info":
                continue
            if k.has("act-title"):
                self.put(self.text(k))
            elif h:
                self.heading(self.text(k), int(h[1]))
            elif k.has("provision-container"):
                self.provision(k)
            elif k.has("subprovision"):
                n = re.sub(r"<[^>]*>", "", self.text(k))
                mark = re.match(r"\w+", n)
                lead = f"<sup>{mark[0]}</sup>{n[mark.end():]} " if mark else ""
            elif k.has("footnote"):
                self.note(k)
            elif k.has("marginalia-container"):
                self.put(f"*{self.text(k).replace('*', '')}*")
            elif k.has("enum-para"):
                if lead:
                    self.put(lead.rstrip())
                    lead = ""
                level = 2 if k.has("third-level") else 1 if k.has("second-level") else 0
                name, body = k.find("span", "enum-enumerator"), k.find("span", "enum-content")
                label = self.text(name) if name else ""
                self.put("  " * level + "- " + ("" if label in "-–−•" else label + " ") + (self.text(body) if body else ""))
            elif k.tag == "table":
                self.table(k)
            elif k.tag == "p":
                s = self.text(k)
                if s:
                    self.put(lead + s)
                    lead = ""
            else:
                self.walk(k.kids, lead)
                lead = ""
        if lead:
            self.put(lead.rstrip())


SPLIT = re.compile(r"([^\W\d_]+)[-\u2010](?=\s|$)")
WORD = re.compile(r"[^\W\d_]+")
NEAR = 5        # lines in which the other half of a split word is looked for


def mend(plain: str, md: str) -> str:
    """The PDF's text with split words put together again. Zurich prints the titles of articles in the margin, and the
    text layer runs them into the lines beside them: "Transportunter- 2. Verbilligung", next line "nehmungen ...".
    Two halves are joined only when they stand in near lines and make a word of the structured text, first of all
    with the word that opens a line."""
    vocabulary, lines = set(WORD.findall(md.lower())), plain.split("\n")

    def other_half(i: int, at: int, half: str) -> tuple[int, re.Match] | None:
        near = [(i, m) for m in WORD.finditer(lines[i], at)]
        for j in range(i + 1, min(i + NEAR, len(lines))):
            near += [(j, m) for m in WORD.finditer(lines[j])]
        fits = [(j, m) for j, m in near if len(half + m[0]) > 5 and (half + m[0]).lower() in vocabulary and m[0][0].islower()]
        return min(fits, key=lambda x: (lines[x[0]][:x[1].start()].strip() != "", x[0]), default=None)
    for i in range(len(lines)):
        at = 0
        while a := SPLIT.search(lines[i], at):
            at = a.end()
            hit = other_half(i, at, a[1])
            if hit:
                j, b = hit
                lines[j] = lines[j][:b.start()] + lines[j][b.end():]
                lines[i] = lines[i][:a.start()] + a[1] + b[0] + lines[i][a.end():]
                at = a.start() + len(a[1] + b[0])
    return "\n".join(lines)


def to_markdown(raw: bytes) -> str:
    t = raw.decode("utf-8", errors="replace")
    i = t.find("id=source-text")
    if i < 0:
        return ""
    end = re.search(r"<aside class=.?toc-sidebar|</main>", t[i:])
    d, root = _Odat(), _parse(t[t.rfind("<", 0, i):i + end.start() if end else len(t)])
    d.walk(root.kids)
    return d.markdown()
