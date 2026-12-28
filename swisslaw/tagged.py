"""Structured text from tagged PDFs.

Word and LibreOffice can store a document's structure inside the PDF: headings, paragraphs, tables, footnotes,
raised characters and which hyphens are only line breaks. LexWork writes its PDFs that way, so for cantons whose
portal we cannot reach the file itself tells where articles, paragraphs and list items begin. Page headers and
page numbers are not part of the tagged content.

Poppler's `pdfinfo -struct-text` prints the structure; this module turns it into the same Markdown dialect as
convert.akn_to_markdown. Nothing is inferred from font or position. LexWork tags article headings as H6. Acts that
were typeset elsewhere tag them as ordinary paragraphs; those become headings when a paragraph starts with
"Art. 1" and the numbers then run on without a gap. Otherwise the file is refused, and the caller keeps the plain
text layer.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from . import convert

ELEMENT = re.compile(r"([A-Z][A-Za-z0-9]*)(?: <[^>]*>)?(?: \((?:block|inline)\))?:?$")
LABEL = re.compile(r"(?:[a-zA-Z]{1,3}|[ivxl]+|\d{1,3}(?:\.\d{1,2})*)(?:<sup>\w+</sup>)?(?:bis|ter|quater|quinquies)?[.)]+|[–•*-]")
BARE = re.compile(r"[a-z]{1,2}(?:bis|ter)?|\d{1,2}")      # Bern writes "a" and "1" without a point
ARTICLE = re.compile(r"(?:Art\.?|§+|Artikel|Article|Articolo|Artitgel)\s*(?:\d|premier|unique|unico)")


class NotTagged(ValueError):
    """The PDF has no structure we can use."""


class El:
    __slots__ = ("tag", "attrs", "kids")

    def __init__(self, tag: str) -> None:
        self.tag, self.attrs, self.kids = tag, {}, []

    def num(self, name: str) -> float:
        try:
            return float(self.attrs.get(name, 0))
        except ValueError:
            return 0.0

    def walk(self):
        yield self
        for k in self.kids:
            if isinstance(k, El):
                yield from k.walk()


def parse(listing: str) -> El:
    """The indented listing of `pdfinfo -struct-text` -> a tree."""
    root = El("Root")
    stack: list[tuple[int, El]] = [(-1, root)]
    text: list[str] | None = None            # a string that runs over several lines
    for raw in listing.split("\n"):
        if text is not None:
            text.append(raw)
            if raw.endswith('"'):
                stack[-1][1].kids.append(" ".join(text)[:-1])
                text = None
            continue
        ln = raw.strip(" ")
        if not ln:
            continue
        ind = len(raw) - len(raw.lstrip(" "))
        if ln[0] == "/":
            k, _, v = ln[1:].partition(" ")
            stack[-1][1].attrs.setdefault(k, v)
            continue
        while stack[-1][0] >= ind:
            stack.pop()
        if ln[0] == '"':
            if len(ln) > 1 and ln.endswith('"'):
                stack[-1][1].kids.append(ln[1:-1])
            else:
                text = [ln[1:]]
        elif ln.startswith("Object "):
            continue
        elif m := ELEMENT.match(ln):
            e = El(m[1])
            stack[-1][1].kids.append(e)
            stack.append((ind, e))
    return root


def _ws(s: str) -> str:
    return re.sub(r"[ \t\r\n\u00a0]+", " ", s).strip()


class _Doc:
    def __init__(self) -> None:
        self.out: list[str] = []
        self.refs: list[str] = []            # labels of the footnote marks, in reading order
        self.notes: list[tuple[str, str]] = []
        self.margins: list[float] = []
        self.in_note = False

    def inline(self, e: El, plain: bool = False) -> str:
        """Text of an element. Neighbouring strings are lines or runs: a line that ends without a blank or a
        hyphen was ended by a line break in the source."""
        parts: list[str] = []
        kids = e.kids
        i = 0
        while i < len(kids):
            k = kids[i]
            if isinstance(k, str):
                if parts and isinstance(kids[i - 1], str) and not re.search(r"[\s\u00a0(«‹/'’-]$", kids[i - 1]) \
                        and re.match(r"[^\W_(]|[(«]", k):
                    parts.append(" ")
                parts.append(k.replace("*", "\\*"))
            elif k.tag == "Note":
                self.note(k)
            elif k.num("BaselineShift") > 0:
                s = _ws(self.inline(k, plain))
                if k.tag == "Link" and re.fullmatch(r"\d+", s) and not self.in_note:
                    self.refs.append(s)
                    parts.append(f"[^{len(self.refs)}]")
                    nxt = kids[i + 1] if i + 1 < len(kids) else None
                    if isinstance(nxt, El) and nxt.num("BaselineShift") > 0 and _ws("".join(
                            x for x in nxt.kids if isinstance(x, str))) == ")":
                        i += 1
                elif s:
                    parts.append(f"<sup>{s}</sup>")
            elif k.num("BaselineShift") < 0:
                s = _ws(self.inline(k, plain))
                parts.append(f"<sub>{s}</sub>" if s else "")
            elif k.tag == "Span" and k.kids == ["-"]:
                pass                             # a hyphen that only marks a line break
            elif k.tag == "Figure":
                parts.append("[Bild]")
            else:
                parts.append(self.inline(k, plain))
            i += 1
        return "".join(parts)

    def note(self, e: El) -> None:
        self.in_note = True
        try:
            s = _ws(" ".join(self.inline(k) if isinstance(k, El) else k for k in e.kids))
        finally:
            self.in_note = False
        m = re.match(r"(\d+)\)?\s*(.*)", s)
        self.notes.append((m[1], m[2]) if m else ("", s))

    def level(self, start: float) -> int:
        """Nesting of a list item: how many smaller left margins are open above it."""
        while self.margins and self.margins[-1] > start + 0.02:
            self.margins.pop()
        if not self.margins or self.margins[-1] < start - 0.02:
            self.margins.append(start)
        return len(self.margins) - 1

    def paragraph(self, e: El) -> None:
        kids = [k for k in e.kids if not (isinstance(k, str) and not k.strip())]
        first = _ws(kids[0]) if kids and isinstance(kids[0], str) else ""
        if e.num("TextIndent") < 0 and (
                LABEL.fullmatch(first) or (len(kids) > 1 and BARE.fullmatch(first))):
            rest = El("P")
            rest.kids = e.kids[e.kids.index(kids[0]) + 1:]
            s = _ws(self.inline(rest))
            self.out += ["  " * self.level(e.num("StartIndent")) + f"- {first} {s}".rstrip(), ""]
            return
        self.margins.clear()
        s = _ws(self.inline(e))
        if m := re.fullmatch(r"<sup>([^<]*)</sup>", s):     # a whole line set higher is not an exponent
            s = m[1]
        s = re.sub(r"^(<sup>[^<]*</sup>)(?=\S)", r"\1 ", s)
        if s:
            self.out += [s, ""]

    def table(self, e: El) -> None:
        rows = []
        for tr in e.walk():
            if tr.tag == "TR":
                rows.append([])
                for c in tr.kids:
                    if isinstance(c, El) and c.tag in ("TD", "TH"):
                        rows[-1].append(_ws("<br>".join(filter(None, (
                            _ws(self.inline(k)) if isinstance(k, El) else _ws(k) for k in c.kids)))).replace("|", "\\|"))
                        span = int(c.num("ColSpan") or 1)
                        rows[-1] += [""] * (min(span, 40) - 1)
        rows = [r for r in rows if any(r)]
        if rows:
            w = max(map(len, rows))
            rows = [r + [""] * (w - len(r)) for r in rows]
            self.out += ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * w]
            self.out += ["| " + " | ".join(r) + " |" for r in rows[1:]] + [""]

    def block(self, e: El) -> None:
        if m := re.fullmatch(r"H([1-6])", e.tag):
            self.margins.clear()
            s = _ws(self.inline(e))
            if s:
                self.out += ["#" * int(m[1]) + " " + s, ""]
        elif e.tag == "P":
            inner = [k for k in e.kids if isinstance(k, El) and k.tag in ("Table", "L")]
            if inner:
                e.kids = [k for k in e.kids if k not in inner]
            self.paragraph(e)
            for k in inner:
                self.block(k)
        elif e.tag == "Table":
            self.margins.clear()
            self.table(e)
        elif e.tag == "Note":
            self.note(e)
        elif e.tag == "LI":
            self.out += ["- " + _ws(" ".join(self.inline(k) if isinstance(k, El) else k for k in e.kids)), ""]
        else:
            loose = El("P")
            loose.kids = [k for k in e.kids if not isinstance(k, El) or k.tag in ("Span", "Link")]
            if _ws(self.inline(loose)) if loose.kids else "":
                self.paragraph(loose)
            for k in e.kids:
                if isinstance(k, El) and k.tag not in ("Span", "Link"):
                    self.block(k)

    def footnotes(self) -> list[str]:
        """Pair marks and notes by label, in order; a mark without a note keeps an empty note."""
        left, out = list(self.notes), []
        for i, label in enumerate(self.refs, 1):
            hit = next((n for n in left if n[0] == label), None)
            if hit:
                left.remove(hit)
            out.append(f"[^{i}]: {hit[1] if hit else ''}".rstrip())
        return out + [f"[^{len(self.refs) + i}]: {t}" for i, (_, t) in enumerate(left, 1) if t]


SPLIT = re.compile(r"([^\W\d_]+)[-\u2010\u00ad][ \t]*\n\s*([a-zà-öø-ÿ]+)")
AND = {"und", "oder", "bzw", "resp", "sowie", "et", "ou", "e", "ed", "o", "od", "u"}
KEEPS = {"ci", "là", "peut", "celui", "celle", "ceux", "non", "sous", "vice", "avant", "après", "lui", "elle", "eux", "elles",
         "même", "mi", "demi"}


def join_split_words(text: str, plain: str) -> str:
    """Files from other programs than LexWork do not mark which hyphens only end a line ("Arti-kel"). The plain
    text layer tells: there the word is whole, or its hyphen stands at the end of a line."""
    ends = {(m[1], m[2]) for m in SPLIT.finditer(plain) if m[1].lower() not in KEEPS}
    whole = set(re.findall(r"[^\W\d_]+(?:[-\u2010][^\W\d_]+)*", plain))

    def join(m: re.Match) -> str:
        a, b = m[1], m[2]
        if (a, b) in ends and b in AND:
            return f"{a}- {b}"
        return a + b if (a, b) in ends or (a + b in whole and m[0] not in whole) else m[0]
    return re.sub(r"([^\W\d_]+)[-\u2010\u00ad]([a-zà-öø-ÿ]+)", join, text)


NUMBERED = re.compile(r"((?:Art\.?|§|Artikel|Article|Articolo|Artitgel)\s*(\d+|premier|unique|unico)"
                      r"(?:<sup>[\w ]{1,8}</sup>|\s?(?:bis|ter|quater|quinquies|sexies)\b|(?<=\d)(?:er|[a-z])\b)?\.?)"
                      r"((?:\[\^\d+\]|\s*\\?\*)*)(?:\s+(.*))?")


def number_articles(out: list[str]) -> list[str]:
    """Make headings of the paragraphs that open an article: "Art. 1", "Art. 2 Zweck", ... in unbroken order."""
    new, last = [], 0
    for ln in out:
        m = NUMBERED.fullmatch(ln)
        n = (int(m[2]) if m[2].isdigit() else 1) if m else -1
        if not m or not (n == last + 1 or (n == last > 0 and not re.search(r"\d\.?$", m[1]))):
            new.append(ln)
            continue
        last = n
        head, rest = "###### " + m[1] + m[3], m[4] or ""
        if rest and len(rest) <= 100 and not re.search(r"[.;:,]$", rest) and not rest.startswith("<sup>"):
            head, rest = head + " " + rest, ""
        new += [head, ""] + ([rest] if rest else [])
    return new


def to_markdown(listing: str, plain: str = "") -> str:
    """`plain` is the text layer of the same file; it is only used to tell line-end hyphens from real ones."""
    root = parse(listing)
    d = _Doc()
    other = not any(e.tag == "H6" for e in root.walk())
    d.block(root)
    if other:
        d.out = [re.sub(r"^(\d{1,2})(?=[A-ZÀ-Þ][\w ’'])", r"<sup>\1</sup> ", ln)
                 for ln in join_split_words("\n".join(d.out), plain).split("\n")]
        d.out = number_articles(d.out)
    arts = sum(ln.startswith("###### ") for ln in d.out)
    loose = sum(bool(ARTICLE.match(ln)) for ln in d.out)
    if not arts:                                    # fine for a decision without articles, not for an act that has them
        loose = max(loose, sum(bool(ARTICLE.match(ln)) for ln in plain.split("\n")) - 1)
    if any(re.fullmatch(r"#+ (?:[\d.]+|(?:Art\.?|§|Artikel|Article|Articolo|Artitgel)(?: [^\d]*)?)", ln)
           and not re.search(r"premier|uni(?:que|co)", ln) for ln in d.out):
        raise NotTagged("a heading without its number or title")
    if loose > arts or not any(d.out):
        raise NotTagged(f"{arts} article headings, {loose} untagged")
    return convert.join_items(convert.tidy("\n".join(d.out + [""] + d.footnotes())))


def listing(pdf: bytes, timeout: int = 400) -> str:
    with tempfile.TemporaryDirectory(prefix="swisslaw-pdf-") as t:
        f = Path(t) / "in.pdf"
        f.write_bytes(pdf)
        info = subprocess.run(["pdfinfo", "-enc", "UTF-8", str(f)], capture_output=True, timeout=30).stdout
        if not re.search(rb"(?m)^Tagged:\s+yes", info):
            raise NotTagged("no structure tags")
        r = subprocess.run(["pdfinfo", "-enc", "UTF-8", "-struct-text", str(f)], capture_output=True, timeout=timeout)
    if r.returncode != 0:
        raise NotTagged(f"pdfinfo exit {r.returncode}")
    return r.stdout.decode("utf-8", errors="replace")


def pdf_to_markdown(pdf: bytes, plain: str = "") -> str:
    return to_markdown(listing(pdf), plain)
