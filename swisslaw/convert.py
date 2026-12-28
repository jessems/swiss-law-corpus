"""Source formats -> Markdown body text.

* Akoma Ntoso 3.0 (Fedlex XML)  -> structured Markdown: headings for divisions and articles,
  <sup>n</sup> paragraph numbers, list items, pipe tables, footnotes as [^n].
* PDF (older Fedlex versions, all LexFind versions) -> the text layer via `pdftotext`, cleaned up
  only where that is safe: no page-break characters, no trailing blanks, at most one empty line.

Inputs are untrusted downloads: XML is parsed with the standard library parser (no external
entities are resolved), PDFs are handed to poppler's pdftotext with a timeout and never executed.
Standard library only (plus the pdftotext binary).
"""
from __future__ import annotations

import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "{http://docs.oasis-open.org/legaldocml/ns/akn/3.0}"

DIVISIONS = {"book", "part", "title", "subtitle", "chapter", "subchapter", "section", "subsection",
             "level", "division", "transitional", "proviso", "subdivision", "hcontainer"}
SKIP = {"meta"}
INLINE_FMT = {"b": "**", "i": "*", "u": "", "s": "~~"}


def _ws(s: str) -> str:
    return re.sub(r"[ \t\r\n\u00a0]+", " ", s)


class _Akn:
    def __init__(self) -> None:
        self.out: list[str] = []
        self.notes: list[str] = []
        self.plain = False

    # ---- inline text of an element (footnotes become [^n] markers) ----
    def inline(self, el: ET.Element) -> str:
        parts = [el.text or ""]
        for ch in el:
            tag = ch.tag.replace(NS, "")
            if tag == "authorialNote":
                self.notes.append(self.note_text(ch))
                parts.append(f"[^{len(self.notes)}]")
            elif tag == "br":
                parts.append("<br>")
            elif tag == "sup":
                parts.append(f"<sup>{_ws(self.inline(ch)).strip()}</sup>")
            elif tag == "sub":
                parts.append(f"<sub>{_ws(self.inline(ch)).strip()}</sub>")
            elif tag in INLINE_FMT:
                t = _ws(self.inline(ch))
                m = "" if self.plain else INLINE_FMT[tag]
                parts.append(f"{m}{t.strip()}{m}" if t.strip() and m else t)
            elif tag == "img":
                parts.append("[Bild]")
            else:
                parts.append(self.inline(ch))
            parts.append(ch.tail or "")
        return "".join(parts)

    def note_text(self, el: ET.Element) -> str:
        texts = []
        for p in el.iter():
            if p.tag.replace(NS, "") == "p":
                texts.append(_ws(self.inline_plain(p)).strip())
        return " ".join(t for t in texts if t) or _ws("".join(el.itertext())).strip()

    def inline_plain(self, el: ET.Element) -> str:
        return "".join(el.itertext())

    def line(self, s: str) -> None:
        s = _ws(s).replace("<br> ", "<br>").strip()
        if s:
            self.out.append(s)
            self.out.append("")

    # ---- block structure ----
    def heading_of(self, el: ET.Element) -> str:
        bits = []
        self.plain = True
        try:
            for tag in ("num", "heading", "subheading"):
                for ch in el.findall(NS + tag):
                    t = _ws(self.inline(ch)).strip()
                    if t:
                        bits.append(t)
        finally:
            self.plain = False
        return " ".join(bits)

    def block(self, el: ET.Element, depth: int) -> None:
        tag = el.tag.replace(NS, "")
        if tag in SKIP:
            return
        if tag in DIVISIONS:
            h = self.heading_of(el)
            if h:
                self.out += ["#" * min(depth + 1, 5) + " " + h, ""]
            for ch in el:
                if ch.tag.replace(NS, "") not in ("num", "heading", "subheading"):
                    self.block(ch, depth + 1)
            return
        if tag == "article":
            h = self.heading_of(el)
            self.out += ["###### " + (h or "Art."), ""]
            for ch in el:
                if ch.tag.replace(NS, "") not in ("num", "heading", "subheading"):
                    self.block(ch, depth + 1)
            return
        if tag == "paragraph":
            num = el.find(NS + "num")
            prefix = f"<sup>{_ws(self.inline(num)).strip()}</sup> " if num is not None and _ws(self.inline(num)).strip() else ""
            first = True
            for ch in el:
                ct = ch.tag.replace(NS, "")
                if ct == "num":
                    continue
                if first and ct == "content" and len(ch) and ch[0].tag.replace(NS, "") == "p":
                    self.line(prefix + self.inline(ch[0]))
                    for rest in list(ch)[1:]:
                        self.block(rest, depth)
                else:
                    if first and prefix:
                        self.line(prefix)
                    self.block(ch, depth)
                first = False
            if first and prefix:
                self.line(prefix)
            return
        if tag == "blockList":
            self.blocklist(el, 0)
            return
        if tag == "table":
            self.table(el)
            return
        if tag in ("p", "docTitle", "docNumber", "listIntroduction", "listWrapUp", "subheading", "heading",
                   "num", "docDate", "docProponent", "longTitle", "shortTitle"):
            if tag == "heading":
                t = _ws(self.inline(el)).strip()
                if t:
                    self.out += ["##### " + t, ""]
                return
            self.line(self.inline(el))
            return
        if tag == "authorialNote":
            return
        # containers: walk children; loose text becomes a paragraph
        if (el.text or "").strip():
            self.line(el.text)
        for ch in el:
            self.block(ch, depth)
            if (ch.tail or "").strip():
                self.line(ch.tail)

    def blocklist(self, el: ET.Element, level: int) -> None:
        ind = "  " * level
        for ch in el:
            ct = ch.tag.replace(NS, "")
            if ct in ("listIntroduction", "listWrapUp"):
                self.line(ind + self.inline(ch)) if level == 0 else self.out.append(ind + _ws(self.inline(ch)).strip())
                continue
            if ct != "item":
                self.block(ch, 0)
                continue
            num = ch.find(NS + "num")
            label = _ws(self.inline(num)).strip() if num is not None else ""
            text_bits, nested = [], []
            for sub in ch:
                st = sub.tag.replace(NS, "")
                if st == "num":
                    continue
                if st == "blockList":
                    nested.append(sub)
                elif st == "p":
                    text_bits.append(_ws(self.inline(sub)).strip())
                else:
                    text_bits.append(_ws(self.inline(sub)).strip())
            item = ind + "- " + " ".join(b for b in [label] + text_bits if b)
            self.out.append(item.rstrip())
            for n in nested:
                self.blocklist(n, level + 1)
        if level == 0:
            self.out.append("")

    def table(self, el: ET.Element) -> None:
        rows = []
        for tr in el.iter(NS + "tr"):
            cells = []
            for c in tr:
                if c.tag.replace(NS, "") in ("td", "th"):
                    t = " ".join(_ws(self.inline(p)).strip() for p in c) if len(c) else _ws(self.inline(c)).strip()
                    cells.append(t.replace("|", "\\|").strip())
            rows.append(cells)
        rows = [r for r in rows if any(r)]
        if not rows:
            return
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        self.out.append("| " + " | ".join(rows[0]) + " |")
        self.out.append("|" + "---|" * width)
        for r in rows[1:]:
            self.out.append("| " + " | ".join(r) + " |")
        self.out.append("")


def akn_meta(xml: bytes, lang: str) -> dict:
    """Title, short title and SR number of an AKN document (for the given language)."""
    root = ET.fromstring(xml)
    meta = {}
    for n in root.iter(NS + "FRBRname"):
        if n.get("{http://www.w3.org/XML/1998/namespace}lang") == lang:
            meta["title"] = _ws(n.get("value") or "").strip()
            meta["short"] = _ws(n.get("shortForm") or "").strip()
    num = root.find(f".//{NS}FRBRWork/{NS}FRBRnumber")
    if num is not None:
        meta["number"] = num.get("value") or ""
    return meta


def akn_to_markdown(xml: bytes) -> str:
    root = ET.fromstring(xml)
    act = root[0] if len(root) else root
    c = _Akn()
    for ch in act:
        c.block(ch, 0)
    # annexes / attachments
    body = "\n".join(c.out)
    if c.notes:
        body += "\n\n" + "\n".join(f"[^{i}]: {t}" for i, t in enumerate(c.notes, 1))
    return tidy(body)


def tidy(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\f", "\n")
    lines = [ln.rstrip() for ln in text.split("\n")]
    out: list[str] = []
    for ln in lines:
        if ln == "" and (not out or out[-1] == ""):
            continue
        out.append(ln)
    return "\n".join(out).strip("\n") + "\n"


def join_items(text: str) -> str:
    """No empty line between two items of a list."""
    return re.sub(r"(?m)(^ *- .*)\n\n(?= *- )", r"\1\n", text)


def pdf_to_text(pdf: bytes, timeout: int = 300) -> str:
    """The text layer of a PDF (reading order, no layout emulation)."""
    with tempfile.TemporaryDirectory(prefix="swisslaw-pdf-") as d:
        src = Path(d) / "in.pdf"
        src.write_bytes(pdf)
        r = subprocess.run(["pdftotext", "-enc", "UTF-8", "-q", str(src), "-"], capture_output=True, timeout=timeout)
        if r.returncode != 0:
            raise ValueError(f"pdftotext exit {r.returncode}")
        return tidy(r.stdout.decode("utf-8", errors="replace"))


def sniff(data: bytes) -> str:
    head = data[:2048].lstrip()
    if data[:5] == b"%PDF-":
        return "pdf"
    if b"<akomaNtoso" in data[:5000]:
        return "akn"
    if head[:1] == b"<":
        return "html" if b"<html" in head.lower() else "xml"
    return "unknown"


_BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section", "article", "ul", "ol",
          "dt", "dd", "blockquote", "pre", "hr"}


def html_to_text(data: bytes) -> str:
    """Plain text of an HTML page: block elements become line breaks, scripts and styles are dropped."""
    from html.parser import HTMLParser

    class P(HTMLParser):
        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.parts: list[str] = []
            self.skip = 0

        def handle_starttag(self, tag, attrs):
            if tag in ("script", "style", "head"):
                self.skip += 1
            elif tag in _BLOCK:
                self.parts.append("\n\n" if tag not in ("br", "li", "tr") else "\n")
            elif tag in ("td", "th"):
                self.parts.append(" | ")

        def handle_endtag(self, tag):
            if tag in ("script", "style", "head"):
                self.skip = max(0, self.skip - 1)
            elif tag in _BLOCK:
                self.parts.append("\n")

        def handle_data(self, d):
            if not self.skip:
                self.parts.append(re.sub(r"[ \t\r\n\u00a0]+", " ", d))

    p = P()
    p.feed(data.decode("utf-8", errors="replace"))
    return tidy("\n".join(ln.strip() for ln in "".join(p.parts).split("\n")))
