"""Structured text of cantonal law from the cantons' own LexWork portals.

Seventeen cantons publish their collection with the same software, LexWork. Its front end reads

  /api/<lang>/texts_of_law/<number>/show_as_json

which returns the version in force as a tree (titles > articles > paragraphs), with every language
the canton publishes in the same answer.
"""
from __future__ import annotations

import gzip
import json
import re
import urllib.parse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

from . import convert, net

HOSTS = {
    "ag": "gesetzessammlungen.ag.ch",
    "ai": "ai.clex.ch",
    "ar": "ar.clex.ch",
    "bl": "bl.clex.ch",
    "bs": "www.gesetzessammlung.bs.ch",
    "fr": "bdlf.fr.ch",
    "gl": "gesetze.gl.ch",
    "lu": "srl.lu.ch",
    "nw": "gesetze.nw.ch",
    "ow": "gdb.ow.ch",
    "sg": "www.gesetzessammlung.sg.ch",
    "sh": "rechtsbuch.sh.ch",
    "so": "bgs.so.ch",
    "tg": "www.rechtsbuch.tg.ch",
    "ur": "rechtsbuch.ur.ch",
    "vs": "lex.vs.ch",
    "zg": "bgs.zg.ch",
}
FRENCH = {"fr", "vs"}
for _h in HOSTS.values():
    net.HOSTS.setdefault(_h, (1.05, ("/api/",)))


def version_url(ct: str, number: str, version_id: int | str) -> str:
    return act_url(ct, number).replace("/show_as_json", f"/versions/{version_id}/show_as_json")


def raw_path(ct: str, number: str) -> Path:
    return net.cache_dir() / "lexwork" / ct / (urllib.parse.quote(number.strip(), safe="") + ".json.gz")


def act_url(ct: str, number: str) -> str:
    lang = "fr" if ct in FRENCH else "de"
    return f"https://{HOSTS[ct]}/api/{lang}/texts_of_law/{urllib.parse.quote(number.strip())}/show_as_json"


def read_act(ct: str, number: str, refresh: bool = False) -> bytes | None:
    """The portal's answer for one act (cached, compressed), or None when it has no such act."""
    p = raw_path(ct, number)
    if p.exists() and not refresh:
        return gzip.decompress(p.read_bytes()) or None
    data = net.get(act_url(ct, number), accept="application/json", tries=3, timeout=60)
    if data is not None:
        json.loads(data)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_bytes(gzip.compress(data or b""))
    tmp.replace(p)
    return data


# ----------------------------------------------------------------------------- HTML fragments -> Markdown

class _Node:
    __slots__ = ("tag", "attrs", "kids")

    def __init__(self, tag: str, attrs: dict) -> None:
        self.tag, self.attrs, self.kids = tag, attrs, []

    def has(self, cls: str) -> bool:
        return cls in (self.attrs.get("class") or "").split()

    def find(self, tag: str = "", cls: str = "") -> "_Node | None":
        for k in self.kids:
            if isinstance(k, _Node):
                if (not tag or k.tag == tag) and (not cls or k.has(cls)):
                    return k
                got = k.find(tag, cls)
                if got:
                    return got
        return None


_VOID = {"br", "img", "hr", "col", "input", "wbr"}
_BLOCKS = {"p", "div", "table", "ul", "ol", "li", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "section", "dl", "dd", "dt"}


class _Tree(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = _Node("", {})
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        n = _Node(tag, dict(attrs))
        self.stack[-1].kids.append(n)
        if tag not in _VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].kids.append(_Node(tag, dict(attrs)))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, d):
        self.stack[-1].kids.append(d)


def _parse(html: str) -> _Node:
    t = _Tree()
    t.feed(html or "")
    t.close()
    return t.root


def _ws(s: str) -> str:
    return re.sub(r"[ \t\r\n\u00a0]+", " ", s).strip()


class _Doc:
    """Markdown in the same dialect as convert.akn_to_markdown: ###### articles, <sup>n</sup> paragraph
    numbers, "- a. ..." items, pipe tables, [^n] footnotes."""

    def __init__(self, lang: str) -> None:
        self.lang, self.out = lang, []
        self.notes: dict[str, int] = {}       # footnote id -> number, in reading order
        self.note_text: dict[str, str] = {}

    def of(self, d: dict | None) -> str:
        return (d or {}).get(self.lang) or ""

    def inline(self, n: "_Node | str", plain: bool = False) -> str:
        if isinstance(n, str):
            return re.sub(r"\s+", " ", n).replace("*", "\\*")
        if n.tag == "br":
            return "<br>"
        if n.tag == "img":
            return "[Bild]"
        if n.tag in ("script", "style"):
            return ""
        if n.tag == "a" and n.has("footnote"):
            ref = (n.attrs.get("href") or "").lstrip("#")
            return f"[^{self.notes.setdefault(ref, len(self.notes) + 1)}]"
        s = "".join(self.inline(k, plain) for k in n.kids)
        if n.tag in ("sup", "sub"):
            return f"<{n.tag}>{_ws(s)}</{n.tag}>" if _ws(s) else ""
        mark = {"strong": "**", "b": "**", "em": "*", "i": "*"}.get(n.tag)
        if mark and not plain and _ws(s) and _ws(s) != "\\*":
            return (" " if s[:1].isspace() else "") + mark + _ws(s) + mark + (" " if s[-1:].isspace() else "")
        return f" {s} " if n.tag in _BLOCKS else s

    def line(self, s: str) -> None:
        s = _ws(s).replace("<br> ", "<br>")
        s = re.sub(r"^(<br>)+|(<br>)+$", "", s)
        if s:
            self.out += [s, ""]

    def blocks(self, n: _Node, lead: str = "", indent: str = "") -> None:
        """The content of `n`: one line per block element; `lead` goes before the first line."""
        buf: list[str] = []

        def flush() -> None:
            nonlocal lead
            s = _ws("".join(buf)).replace("<br> ", "<br>")
            buf.clear()
            if s:
                self.out += [indent + lead + s, ""]
                lead = ""
        for k in n.kids:
            if isinstance(k, _Node) and k.tag == "table":
                flush()
                if lead:
                    self.out += [indent + lead.rstrip(), ""]
                    lead = ""
                self.table(k)
            elif isinstance(k, _Node) and k.tag in ("ul", "ol"):
                flush()
                for li in k.kids:
                    if isinstance(li, _Node):
                        self.out.append(indent + "- " + _ws(self.inline(li)))
                self.out.append("")
            elif isinstance(k, _Node) and (k.tag in _BLOCKS or self.holds_block(k)):
                flush()
                before = len(self.out)
                self.blocks(k, lead, indent)
                if len(self.out) > before:
                    lead = ""
            else:
                buf.append(self.inline(k))
        flush()
        if lead.strip():
            self.out += [indent + lead.rstrip(), ""]

    @staticmethod
    def holds_block(n: _Node) -> bool:
        return any(isinstance(k, _Node) and (k.tag in _BLOCKS or _Doc.holds_block(k)) for k in n.kids)

    def table(self, t: _Node) -> None:
        rows: list[list[str]] = []

        def walk(n: _Node) -> None:
            for k in n.kids:
                if isinstance(k, _Node):
                    if k.tag == "tr":
                        rows.append([])
                        for c in k.kids:
                            if isinstance(c, _Node) and c.tag in ("td", "th"):
                                span = c.attrs.get("colspan") or "1"
                                rows[-1].append(_ws(self.inline(c)).replace("|", "\\|"))
                                rows[-1] += [""] * (min(int(span), 40) - 1 if span.isdigit() else 0)
                    else:
                        walk(k)
        walk(t)
        rows = [r for r in rows if any(r)]
        if rows:
            w = max(map(len, rows))
            rows = [r + [""] * (w - len(r)) for r in rows]
            self.out += ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * w]
            self.out += ["| " + " | ".join(r) + " |" for r in rows[1:]] + [""]

    # ---- the tree ----
    def node(self, n: dict, depth: int = 0, level: int = 0) -> None:
        kind, html = n.get("type"), _parse(self.of(n.get("html_content")))
        deeper = 0
        if kind == "title":
            t = _ws(self.inline(html, plain=True)).replace("<br>", " ")
            if t:
                self.out += ["#" * min(depth + 1, 5) + " " + _ws(t), ""]
            depth += bool(t)
        elif kind == "article":
            t = _ws(self.inline(html, plain=True)).replace("<br>", " ")
            if t:
                self.out += ["###### " + _ws(t), ""]
        elif kind == "paragraph":
            div = html.find("div", "paragraph") or html
            num = next((k for k in div.kids if isinstance(k, _Node) and k.has("number")), None)
            lead = _ws(self.inline(num, plain=True)) if num else ""
            if num:
                div.kids.remove(num)
            self.blocks(div, f"<sup>{lead}</sup> " if lead else "")
        elif kind == "enumeration":
            deeper = 1
            num, text = html.find("td", "number"), html.find("td", "left_col")
            if num is None or text is None:
                self.blocks(html, "", "  " * level)
            else:
                self.blocks(text, "- " + " ".join(filter(None, [_ws(self.inline(num, plain=True))])) + " ", "  " * level)
        else:
            self.blocks(html)
        for c in n.get("children") or []:
            self.node(c, depth, level + deeper)
        self.blocks(_parse(self.of(n.get("html_content_post"))), "", "  " * level)

    def footnotes(self, html: str) -> None:
        def walk(n: _Node) -> None:
            for k in n.kids:
                if isinstance(k, _Node):
                    if k.tag == "li":
                        a = k.find("a", "footnote")
                        t = k.find("", "footnote_text")
                        if a and t:
                            self.note_text[a.attrs.get("id") or a.attrs.get("name") or ""] = _ws(self.inline(t))
                    else:
                        walk(k)
        walk(_parse(html))


def languages(js: dict) -> list[str]:
    """Languages the tree has text in."""
    found: set[str] = set()

    def walk(n: dict) -> None:
        for la, h in (n.get("html_content") or {}).items():
            if h and h.strip():
                found.add(la)
        for c in n.get("children") or []:
            walk(c)
    doc = js.get("document") or {}
    walk(doc.get("content") or {})
    for la, h in (doc.get("header") or {}).items():       # very short acts have all their text in the header
        if h and h.strip():
            found.add(la)
    return sorted(found)


def to_markdown(js: dict, lang: str) -> str:
    """The `json_content` of one version -> Markdown body in one language."""
    doc = js["document"]
    d = _Doc(lang)
    head = _parse(d.of(doc.get("header")))
    head.kids = [k for k in head.kids if not (isinstance(k, _Node) and k.has("header_text"))]   # subject keywords
    d.blocks(head)
    d.node(doc["content"])
    d.blocks(_parse(d.of(doc.get("footer"))))
    ann = doc.get("annex_documents") or {}
    if ann.get("children"):
        d.out += ["# " + (_ws(d.of(ann.get("text"))) or "Annex"), ""]
        for c in ann["children"]:
            a = _parse(d.of(c.get("html_content"))).find("a")
            name = _ws(d.of(c.get("text")))
            if name:
                d.out.append(f"- [{name}]({a.attrs['href']})" if a and a.attrs.get("href") else f"- {name}")
        d.out.append("")
    for t in js.get("modification_table") or []:
        root = _parse(d.of(t.get("html_content")))
        for k in root.kids:
            if isinstance(k, _Node) and k.tag == "h1":
                d.out += ["# " + _ws(d.inline(k, plain=True)), ""]
                k.kids = []
        d.blocks(root)
    d.footnotes(d.of(js.get("footnotes")))
    refs = sorted(d.notes.items(), key=lambda x: x[1])
    d.out += [""] + [f"[^{i}]: {d.note_text.get(ref, '')}".rstrip() for ref, i in refs]
    return convert.join_items(convert.tidy("\n".join(d.out)))


# ------------------------------------------------------------------------------------- matching a version

def start_date(v: dict) -> str:
    m = re.search(r"(\d\d)\.(\d\d)\.(\d{4})", v.get("version_dates_str") or "")
    return f"{m[3]}-{m[2]}-{m[1]}" if m else ""


STATE = re.compile(r"\((?:Stand|Fassung in Kraft|version entrée|Etat|État|état|stato|versiun)[^)]*\d{4}\)", re.I)


def same_state(plain: str, md: str) -> bool:
    """Both texts print the same "(Stand 1. August 2005)" line: the same version, whatever date LexFind gives."""
    def flat(t: str) -> str:
        return re.sub(r"\s+", " ", t)
    m = STATE.search(flat(md))
    return bool(m) and m[0] in flat(plain)


def word_list(text: str) -> list[str]:
    """Words without digits, notes, hyphenation and markup: what must agree between two copies of a text."""
    text = re.sub(r"(?s)\A---\n.*?\n---\n", "", text)
    text = re.sub(r"\]\(https?://[^)]*\)|</?\w+>|\[Bild\]|\u00ad", " ", text)
    text = re.sub(r"(?<=\w)[-\u2010]\s*\n\s*(?=[a-zà-ü])", "", text)
    return re.findall(r"[^\W\d_]{2,}", text.lower())


CHUNK = 8
# The words of amendment tables: pdftotext reads those column by column, the structured text row by row.
TABLE_WORDS = set("""abs art al cpv lit let bst bis ter titel titre titolo gs ags bl ro rof as sr beschluss änderung geändert
aufgehoben eingefügt erstfassung element erlass erlasstitel ingress inkrafttreten fundstelle anhang inhalt modifié modifiée
abrogé introduit révisé totalement contenu acte adoption élément touché type modification entrée vigueur source base section
structure änderungstyp ropl decisione elemento cambiamento rimando abrogazione modifica inserimento prima versione conclus
element midada abolì integraziun versiun decisiun änderungstabellen änderungstabelle schluss datum annexe""".split())


# Basel-Landschaft ends its PDFs with a page about the act (its numbers, the parliament's papers, a list of past
# changes). It is not part of the act, and the portal does not have it.
ABOUT = re.compile(r"(?m)^(?:Vademecum\s+)?Erlasstitel\s[^§]{1,600}?^SGS-Nr\.\s")
# what portals.ge_history says in words where the PDF has columns
ADOPTED = re.compile(r"\(adopté [\d.]+(?:, en vigueur [\d.]+)?\)|(?m:^\[\^\d+\]: Historique: .*$)")
# Vaud's PDFs: the line on top, and the notes "5 Modifié par la loi du 16.12.1996 entrée en vigueur le 01.03.1997"
# (the structured text says the same in other words, for each article)
VD_NOTES = re.compile(r"(?m)^Entrée en vigueur dès le [\d.]+ \(\w+\)$|^Document généré le ?: [\d.]+$"
                      r"|^(?:\d+\s+)?(?:Modifié|Introduit|Abrogé|Remplacé|Rétabli|Adopté)e?s? par .{0,60}?\d\d\.\d\d\.\d{4}(?:,? ?entrée?e?s? en vigueur[^\n]*)?$")
# Older PDFs say in footnotes what the portal says in its table of amendments: "§ 1 in der Fassung von Abschn. II,
# Ziff. 1 des GRB vom 17. 10. 2007 (wirksam seit 3. 2. 2008; Ratschlag Nr. 07.0135.01)." (Basel-Stadt), "Fassung
# gemäss Dekret vom 1. März 2005, in Kraft seit 1. Januar 2006 (AGS 2005 S. 434)." (Aargau). A note starts a line, has
# a word for the change and "vom <date>", and ends a line. What the pattern misses is told by its words (NOTE_WORDS).
AMENDMENT_NOTE = re.compile(r"(?m)^(?:\d+\)?\s*)?(?=§|Abs|Ziff|Titel|[Ll]it|Art|Satz|Fassung|Anhang|Abschn|Einleitung|Ingress|Kapitel|Eingef|Aufgeh"
                            r"|Beigef|Geänd|Gestr)[^\n]{0,70}?(?:Fassung|[Ee]ingefügt|[Bb]eigefügt|[Aa]ufgehoben|[Gg]eändert|[Gg]estrichen)\b"
                            r"(?:(?!\n\n)[^§]|§(?= ?\d+[^\n]{0,40} des )){0,160}?"
                            r"\bvom \d(?:(?!\n\n)[^§]){0,220}?(?:\.|\))(?=\s*(?:\n|$))")
NOTE_WORDS = TABLE_WORDS | set("""vom in der die das des dem den seit kraft wirksam fassung gemäss durch von und verordnung gesetz dekret grb rrb gb
ratschlag nr kommissionsbericht geschäftsnr geschäftsnummer abschn ziff satz neu beigefügt gestrichen publiziert am nachtrag ags kb
januar februar märz april mai juni juli august september oktober november dezember""".split())
MORE_LAW = re.compile(r"(?m)^(?:§ ?\d+[a-z]?|Anhang\b.{0,40}|Anhänge|Beilage\b.{0,40})$")
AMENDED = re.compile(r"(?m)^# (?:Änderungstab|Tableau des modif|Tabella delle modif|Tabella da)[^\n]*\n\n(?:\|[^\n]*\n?)+")


# "vom 15. Februar 19735)" in a PDF's text is the year 1973 with footnote mark 5.
MARKED_YEAR = re.compile(r"((?:Jan[a-zéu]*|F[eé][bv][a-zéu]*|M[äa]r[a-z]*|A[pv]r[a-z]*|Mai|mai|maggio|Jun[a-z]*|juin|Jul[a-z]*|juil[a-z]*"
                         r"|Aug[a-z]*|ao[uû]t|Sept[a-z]*|[OC][kct]t[a-z]*|Nov[a-z]*|D[eé][zc][a-z]*)\.?\s(?:1[6-9]|20)\d\d)\d{1,2}\b", re.I)


def act_only(plain: str) -> str:
    """The PDF's text without the closing page about the act, unless something that looks like law follows it."""
    plain = VD_NOTES.sub("", plain)
    m = ABOUT.search(plain)
    return plain[:m.start()] if m and not MORE_LAW.search(plain, m.start()) else plain


def without_amendment_notes(plain: str, md: str) -> str:
    return AMENDMENT_NOTE.sub("", plain) if "Änderungstab" in md else plain


HEAD = r"(?:Art\.?|§+|Artikel|Article|Articolo|Artitgel)\s*(\d+)"


def lost_articles(plain: str, md: str) -> int:
    """How many of the articles 1, 2, 3, ... that open a line of the PDF text are not headings in the structured
    text. Two are tolerated by the caller: a line can also open with a reference to another act."""
    plain, md = (re.sub(r"\bArticle premier\b", "Art. 1", t) for t in (plain, md))
    have, n = {int(x) for x in re.findall(r"(?m)^#+ .*?" + HEAD, md)}, 0
    plain = re.split(r"(?m)^(?:Änderungstab|Tableau des modif|Tabella d)", plain)[0]
    for m in re.finditer(r"(?m)^" + HEAD, plain):
        n += int(m[1]) == n + 1
    return sum(k not in have for k in range(1, n + 1))


def lost_words(plain: str, md: str) -> int:
    """How many words of the plain text are in passages that the structured text does not have."""
    return sum(n for _, n in lost_chunks(plain, md))


def lost_chunks(plain: str, md: str) -> list[tuple[int, int]]:
    """(position, words) of the passages of the plain text that the structured text does not have: chunks of
    CHUNK consecutive words of which fewer than half the neighbouring pairs occur in `md`. Page headers (lines
    that come back three times or more) and the vocabulary of amendment tables do not count."""
    plain = re.sub(r"(?s)\A---\n.*?\n---\n", "", plain)
    key = [re.sub(r"[\W\d_]+", " ", ln).strip().lower() for ln in plain.split("\n")]
    often = {k for k, n in Counter(key).items() if n >= 3 and len(k) > 12}
    a = word_list("\n".join(ln for ln, k in zip(plain.split("\n"), key) if k not in often))
    b = word_list(md)
    pairs, single = set(zip(b, b[1:])), set(b)
    known = NOTE_WORDS if "Änderungstab" in md else TABLE_WORDS
    lost = []
    for i in range(0, len(a), CHUNK):
        c = a[i:i + CHUNK]
        p = list(zip(c, c[1:]))
        if len(set(c) - known) < 4:
            continue
        if p and sum(x in pairs for x in p) < len(p) / 2 and sum(w in single for w in c) < len(c) - 1:
            lost.append((i // CHUNK, len(c)))
        elif p and sum(x in pairs for x in p) < len(p) / 4:
            lost.append((i // CHUNK, len(c)))
    return lost


def missing_words(plain: str, md: str) -> int:
    """How many words of the plain text the structured text does not have at all, wherever they stand. A table read
    in another order loses its neighbours (lost_words) but none of its words. Lines that come back three times or
    more are page headers and do not count."""
    lines = plain.split("\n")
    often = {k for k, n in Counter(lines).items() if n >= 3 and len(k) > 12}
    return sum((Counter(word_list("\n".join(ln for ln in lines if ln not in often))) - Counter(word_list(md))).values())


def figures(t: str) -> set[str]:
    """Figures above 100, without front matter, links and separators of thousands."""
    t = re.sub(r"(?s)\A---\n.*?\n---\n", "", t)
    t = re.sub(r"\]\(https?://[^)]*\)|\[\^\d+\]", " ", t)
    return {x for x in re.findall(r"\d+", re.sub(r"(?<=\d)['’\u2009\u00a0](?=\d{3})", "", t)) if int(x) > 100}


def lost_figures(plain: str, md: str) -> int:
    """How many different figures above 100 the plain text has and the structured text has not."""
    return len(figures(MARKED_YEAR.sub(r"\1", plain)) - figures(md))


def new_figures(plain: str, md: str) -> int:
    """How many different figures above 100 the structured text has and the plain text has not, also not with a
    footnote mark or a paragraph number glued to them ("191021)" is 1910 with note 21)."""
    runs = " ".join(re.findall(r"\d+", re.sub(r"(?<=\d)['’\u2009\u00a0 ](?=\d{3})", "", plain) + " " + plain))
    return sum(x not in runs for x in figures(ADOPTED.sub("", md)))


def known_share(plain: str, md: str) -> tuple[float, int]:
    """(share of the structured text's words found in the plain text, number not found). The portal adds tables of
    amendments that older PDFs do not print; those are left out."""
    x, y = Counter(word_list(plain)), Counter(word_list(ADOPTED.sub("", AMENDED.sub("", md))))
    n = sum(y.values())
    miss = n - sum((x & y).values())
    return 1 - miss / max(1, n), miss
