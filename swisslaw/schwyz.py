"""Structured text from the layout of Schwyz's PDFs.

The canton publishes its law as PDFs only, but all of them are set after one pattern. This module reads that pattern
from what the file says about each piece of text: where it stands, how large it is, bold or italic.

* "§ 4" in bold at the left margin opens an article; what stands beside it, after a tab, is its title.
* A whole line in bold is a chapter, one in italics a section (only between articles: the preamble has italics too).
* A small raised figure at the start of a line is a paragraph number, anywhere else the mark of a note.
* "a)", "1." or "-" with the text set in behind it is a list item; how far it is set in gives the level.
* Pieces on one line with a wide gap between them are the columns of a table.
* Lines in smaller type that start with a raised figure, after the law, are the notes.
* The number on top and "SRSZ 1.2.2026  1" at the bottom of each page are not part of the text.

Poppler's `pdftohtml -xml` gives the pieces. The Markdown dialect is that of convert.akn_to_markdown. A file that does
not follow the pattern is refused (NotReadable), and the caller compares the words with the text layer of the same PDF.
"""
from __future__ import annotations

import html
import re
import subprocess
import tempfile
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from . import convert

PIECE = re.compile(r'<text top="(-?\d+)" left="(-?\d+)" width="(-?\d+)" height="(-?\d+)" font="(\d+)">(.*?)</text>', re.S)
FONT = re.compile(r'<fontspec id="(\d+)" size="(-?\d+)" family="([^"]*)"')
PAGE = re.compile(r'<page number="\d+"[^>]*height="(\d+)" width="(\d+)">(.*?)</page>', re.S)
NUMBER = re.compile(r"\d{3}\.\d{1,3}(?:\.\d+)*[a-z]?")
FOOTER = re.compile(r"(?:(?:SRSZ\s*)?\d{1,2}\.\s?\d{1,2}\.\s?\d{4})?\s*\d{0,3}\s*(?:SRSZ\s*\d{1,2}\.\s?\d{1,2}\.\s?\d{4})?")
ARTICLE = re.compile(r"((?:§§?|Art\.?)\s*\d+(?:\s?[a-z]{1,2}(?![a-zäöü)]))?(?:\s?(?:bis|ter|quater|quinquies)(?!\s*\d))?"
                     r"(?:\s*(?:[-–,]|und|bis)\s*\d+(?:\s?[a-z](?![a-zäöü]))?)*\.?)\s*(.*)", re.S)
LABEL = re.compile(r"([a-z]{1,2}\)|[a-z]{1,2}(?:bis|ter|quater)\)|\d{1,2}[.)]|\d{1,2}(?:\.\d{1,2})+\.?|[ivx]+\)|[-–−•])(?=\s|$)")
LATIN = r"(?:bis|ter|quater|quinquies|sexies|septies|octies|novies|decies|undecies|duodecies)"
MARK = re.compile(LATIN + r"\.?(?:\s+\d{1,3})?|\d{1,3}(?:bis|ter|quater|[a-z])?\)?(?:\s*[,/]\s*\d{1,3}\)?)*,?|\*+\)?")
GAP = 17          # width of a gap that no justified line has: a tab (the text is set in 13, a blank is 4 wide)
SMALL = {"und", "oder", "von", "mit", "sind"}        # after a word of some length never its second half
UND = {"und", "oder", "bzw", "beziehungsweise", "sowie", "resp", "respektive", "noch", "als", "wie", "statt",
       "bis", "ins", "zum", "zur", "in", "auf", "auch"}


class NotReadable(ValueError):
    """The PDF is not set after the pattern."""


@dataclass
class Piece:
    top: int
    left: int
    right: int
    bottom: int
    size: int
    bold: bool
    italic: bool
    text: str
    mark: bool = False
    end: int = 0              # where the text really ends, when leading blanks moved `left` and `right`
    tab: bool = False         # a blank of its own stands before it: the text behind the letter of a list item


@dataclass
class Line:
    page: int
    top: int
    bottom: int
    pieces: list[Piece]
    margin: int = 0           # left margin of its page
    edge: int = 0             # right margin
    cells: list[list[Piece]] = field(default_factory=list)

    @property
    def left(self) -> int:
        return self.pieces[0].left

    @property
    def right(self) -> int:
        return max(p.right for p in self.pieces)

    @property
    def main(self) -> list[Piece]:
        return [p for p in self.pieces if not p.mark and p.text.strip()]

    @property
    def size(self) -> int:
        c: Counter = Counter()
        for p in self.main:
            c[p.size] += len(p.text)
        return c.most_common(1)[0][0] if c else 0

    @property
    def plain(self) -> str:
        return ws("".join(p.text for p in self.pieces))


def ws(s: str) -> str:
    return re.sub(r"[ \t\r\n\u00a0\u2002\u2003\u2009]+", " ", s).strip()


# ------------------------------------------------------------------------------------------------- reading the page

def pieces(body: str, sizes: dict[str, int], slanted: set[str]) -> list[Piece]:
    out, blanks, seen = [], [], {}
    for top, left, width, height, font, raw in PIECE.findall(body):
        text = html.unescape(re.sub(r"<[^>]+>", "", raw)).replace("\u00ad", "-")
        if sizes.get(font, 0) <= 2:                 # invisible scraps, among them characters without a meaning
            continue
        if not text.strip() and int(width):
            if int(width) <= 8:
                blanks.append((int(top), int(left)))
            continue
        top, left, width, height = int(top), int(left), int(width), int(height)
        if len(text.strip()) > 1 or text.strip().isdigit():       # some files paint a text twice on the same spot
            if any(abs(top - t) <= 2 and abs(left - x) <= 2 for t, x in seen.get(text.strip(), [])):
                continue
            seen.setdefault(text.strip(), []).append((top, left))
        lead, right = len(text) - len(text.lstrip()), left + max(width, 0)
        if lead and width:                          # blanks in front move the visible start, a tab by far
            left += max(round(width * lead * 0.6 / len(text)), 0 if width < 0.9 * sizes.get(font, 0) * len(text)
                        else width - round(0.5 * sizes.get(font, 0) * len(text.strip())))
        out.append(Piece(top, left, max(left, right) if LABEL.fullmatch(text.strip()) else int(left if width < 0 else left + width), top + height, sizes.get(font, 0),
                         "<b>" in raw, "<i>" in raw or font in slanted, text, end=right if lead else 0))
    kept: list[Piece] = []
    for p in out:                                # ... or once more in other portions
        a = re.sub(r"\W", "", p.text)
        if len(a) < 6 or not any(abs(q.top - p.top) <= 3 and min(p.right, q.right) - max(p.left, q.left) > 0.6 * (p.right - p.left)
                                 and (a[:12] in (b := re.sub(r"\W", "", q.text)) or b[:12] in a) for q in kept):
            kept.append(p)
    out = kept
    for p in out:                                # "(tab) a) (tab)" in one piece: the letter stands before the next text
        if p.text[:1].isspace() and p.text[-1:].isspace() and LABEL.fullmatch(p.text.strip()):
            after = [q.left for q in out if q is not p and abs(q.top - p.top) <= 2 and q.left < p.right and q.right > p.right]
            if after:
                p.right = min(after) - 2
                p.left = min(p.left, p.right - round(0.5 * p.size * len(p.text.strip())))
    for p in out:
        p.tab = any(abs(t - p.top) <= 4 and 2 <= p.left - x <= 20 for t, x in blanks)
    return upright(out)


def upright(ps: list[Piece]) -> list[Piece]:
    """Text that runs up the page (headings of narrow columns) comes in scraps without width: put them together."""
    columns: dict[int, list[Piece]] = {}
    for p in ps:
        if p.right == p.left:
            columns.setdefault(p.left, []).append(p)
    turned = [c for _, c in sorted(columns.items()) if len(c) > 1]
    if not turned:
        return [p for p in ps if p.text.strip()]
    out = [p for p in ps if p.text.strip() and not any(p is q for c in turned for q in c)]
    base = min(p.top for c in turned for p in c)
    for k, c in enumerate(turned):               # each one a line of its own
        c.sort(key=lambda p: -p.top)
        out.append(Piece(base + 6 * k, c[0].left - 11, c[0].left, base + 6 * k + 15, c[0].size, c[0].bold, c[0].italic,
                         "".join(p.text for p in c)))
    return out


def lines_of(ps: list[Piece], page: int, body: int) -> list[Line]:
    """Group the pieces into lines by their baseline. Raised figures belong to the line they overlap most."""
    big = [p for p in ps if p.size > 0.76 * body or not MARK.fullmatch(p.text.strip())]
    out: list[Line] = []
    for p in sorted(big, key=lambda p: (p.bottom, p.left)):
        ln = next((x for x in reversed(out[-3:]) if abs(x.bottom - p.bottom) <= 4), None)
        if ln:
            ln.pieces.append(p)
            ln.top = min(ln.top, p.top)
        else:
            out.append(Line(page, p.top, p.bottom, [p]))
    for p in ps:
        if any(p is q for q in big):
            continue
        def fit(x: Line) -> float:                # how well it overlaps the line, and stands next to its text
            beside = any(-3 <= q.left - p.right <= 12 or -3 <= p.left - q.right <= 8 for q in x.pieces)
            return min(x.bottom, p.bottom) - max(x.top, p.top) + (5 if beside else 0)
        best = max(out, key=fit, default=None)
        if best and fit(best) > 1:
            p.mark = p.size <= 0.85 * max((q.size for q in best.pieces if not q.mark), default=0)
            best.pieces.append(p)
        else:
            out.append(Line(page, p.top, p.bottom, [p]))
    for ln in out:
        ln.pieces.sort(key=lambda p: p.left)
        first = ln.pieces[0]
        if m := re.match(r"\s*([¹²³⁴-⁹])\s+(?=\S)", first.text):           # "¹ Text": a raised figure as a character
            at = first.left + 6
            ln.pieces[:1] = [Piece(first.top, first.left, at - 1, first.bottom, first.size // 2, False, False,
                                   unicodedata.normalize("NFKC", m[1]), mark=True),
                             Piece(first.top, at, first.right, first.bottom, first.size, first.bold, first.italic,
                                   first.text[m.end():])]
        for a, b in zip(ln.pieces, ln.pieces[1:]):                          # a note mark hardly smaller than its word
            if b.size < a.size and b.text.strip().isdigit() and a.text[-1:].isalpha() and b.left - a.right <= 1:
                b.mark = True
        cells = [[ln.pieces[0]]]
        for a, b in zip(ln.pieces, ln.pieces[1:]):
            if b.left - max(q.right for q in cells[-1]) > GAP:
                cells.append([])
            cells[-1].append(b)
        ln.cells = cells
    out.sort(key=lambda x: (x.bottom, x.left))
    return out


def read(xml: str) -> tuple[list[Line], int]:
    """All lines of the document without page headers and footers, and the size of its main type."""
    sizes = {a: int(b) for a, b, _ in FONT.findall(xml)}
    slanted = {a for a, _, name in FONT.findall(xml) if re.search(r"Obl|Ital", name)}
    # some files keep a copy of the neighbouring page beside the visible one: what lies outside is not printed
    pages = [(int(h), [p for p in pieces(b, sizes, slanted) if p.left >= -2 and (p.end or p.right) <= int(w) + 30
                       or 0 <= p.left < int(w) - 20 and p.text[-1:].isspace()])       # only the tab behind it is too wide
             for h, w, b in PAGE.findall(xml)]
    for (h, w, _), (_, ps) in zip(PAGE.findall(xml), pages):
        for p in ps:
            if p.right > int(w):
                p.right = min(int(w), p.left + round(0.55 * p.size * len(p.text.strip())))
    count: Counter = Counter()
    for _, ps in pages:
        for p in ps:
            count[p.size] += len(p.text)
    if not count:
        raise NotReadable("no text")
    top = max(count.values())
    body = max(s for s, n in count.items() if n >= 0.25 * top)          # long notes can outnumber the law
    out = []
    for i, (height, ps) in enumerate(pages):
        lns = lines_of(ps, i, body)
        while lns and NUMBER.fullmatch(lns[0].plain) and lns[0].top < 0.25 * height:
            lns.pop(0)
        while lns and FOOTER.fullmatch(lns[-1].plain) and lns[-1].top > 0.6 * height:
            lns.pop()
        if not lns:
            continue
        starts = Counter(x.left for x in lns)
        near = {a: sum(n for b, n in starts.items() if abs(a - b) <= 2) for a in starts}
        margin = min((a for a, n in near.items() if n >= max(2, 0.12 * len(lns))), default=min(starts))
        edge = max(x.right for x in lns)
        for x in lns:
            x.margin, x.edge = margin, edge
        out += lns
    return out, body


# --------------------------------------------------------------------------------------------- from lines to blocks

@dataclass
class Grid:
    """The drawn lines of one table. xs, ys: where they run; across, down: (place, from, to) of each stretch."""
    xs: list[float]
    ys: list[float]
    across: list[tuple[float, float, float]]
    down: list[tuple[float, float, float]]

    @property
    def top(self) -> float:
        return self.ys[0]

    @property
    def bottom(self) -> float:
        return self.ys[-1]

    def cell(self, p: Piece) -> tuple[int, int]:
        """(row, column) of a piece; in a cell that spans several, the first of them."""
        x, y = p.left + min(6, (p.right - p.left) / 2), (p.top + p.bottom) / 2
        up = max((a for a, b, c in self.across if a <= y and b - 2 <= x <= c + 2), default=self.ys[0])
        left = max((a for a, b, c in self.down if a <= x and b - 2 <= y <= c + 2), default=self.xs[0])
        return (max(0, min(len(self.ys) - 2, near(self.ys, up))), max(0, min(len(self.xs) - 2, near(self.xs, left))))


    def cut(self, p: Piece) -> list[Piece]:
        """A piece that runs over a drawn line holds the text of two cells: cut it at the blank next to the line."""
        y = (p.top + p.bottom) / 2
        for x in sorted({a for a, b, c in self.down if b - 2 <= y <= c + 2 and p.left + 5 < a < p.right - 3 and a < self.xs[-1] - 3}):
            t = p.text
            at = len(t) * (x - p.left) / (p.right - p.left)
            blanks = [m for m in re.finditer(r"\s+", t) if t[:m.start()].strip() and t[m.end():].strip()]
            if not blanks:
                continue
            m = min(blanks, key=lambda m: abs((m.start() + m.end()) / 2 - at) - 2 * (m.end() - m.start() > 1))
            if abs((m.start() + m.end()) / 2 - at) > 4 + 0.1 * len(t):
                continue
            one = Piece(p.top, p.left, int(x) - 1, p.bottom, p.size, p.bold, p.italic, t[:m.start()])
            two = Piece(p.top, int(x) + 2, p.right, p.bottom, p.size, p.bold, p.italic, t[m.end():])
            return [one] + self.cut(two)
        return [p]


def near(places: list[float], v: float) -> int:
    return min(range(len(places)), key=lambda i: abs(places[i] - v))


PATH = re.compile(r'<path ([^>]*?)\bd="([^"]*)"([^>]*)>')
SCALE = 1.5       # pdftohtml counts in 1/108 inch, the drawing in points


def strokes(svg: str, dx: float = 0, dy: float = 0) -> tuple[list, list]:
    """The straight lines of a page, drawn as lines or as thin bars: (across, down)."""
    across, down = [], []
    svg = svg[svg.rfind("</defs>") + 1:] if "</defs>" in svg else svg
    for before, d, after in PATH.findall(svg):
        attrs = before + after
        for sub in d.split("M ")[1:]:
            if "C" in sub:
                continue
            n = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", sub)]
            pts = list(zip(n[::2], n[1::2]))
            if m := re.search(r'transform="matrix\(([^)]*)\)"', attrs):
                a, b, c, e, f, g = (float(v) for v in re.split(r"[ ,]+", m[1].strip()))
                pts = [(a * x + c * y + f, b * x + e * y + g) for x, y in pts]
            if len(pts) < 2:
                continue
            for q in ([pts] if 'fill="none"' not in attrs else [pts[i:i + 2] for i in range(len(pts) - 1)]):
                x0, x1 = min(x for x, _ in q) * SCALE + dx, max(x for x, _ in q) * SCALE + dx
                y0, y1 = min(y for _, y in q) * SCALE + dy, max(y for _, y in q) * SCALE + dy
                if y1 - y0 <= 3 and x1 - x0 > 6:
                    across.append(((y0 + y1) / 2, x0, x1))
                elif x1 - x0 <= 3 and y1 - y0 > 6:
                    down.append(((x0 + x1) / 2, y0, y1))
    return across, down


def places(ls: list[tuple[float, float, float]]) -> list[float]:
    out: list[float] = []
    for v in sorted(a for a, _, _ in ls):
        if not out or v - out[-1] > 5:
            out.append(v)
    return out


def grids(svg: str, dx: float = 0, dy: float = 0) -> list[Grid]:
    """The ruled tables of a page: connected sets of lines with at least two columns."""
    across, down = strokes(svg, dx, dy)
    todo, out = list(down), []
    while todo:
        box = [todo[0][1], todo[0][2]]
        group = [todo.pop(0)]
        grown = True
        while grown:                              # down lines that overlap in height belong together
            grown = False
            for d in list(todo):
                if d[1] <= box[1] + 4 and d[2] >= box[0] - 4:
                    group.append(d)
                    todo.remove(d)
                    box = [min(box[0], d[1]), max(box[1], d[2])]
                    grown = True
        mine = [a for a in across if box[0] - 4 <= a[0] <= box[1] + 4]
        xs = places(group)
        if mine:                                  # a table may be open at its sides
            l, r = min(a[1] for a in mine), max(a[2] for a in mine)
            xs = ([l] if l < xs[0] - 12 else []) + xs + ([r] if r > xs[-1] + 12 else [])
        ys = places(mine + [(box[0], 0, 0), (box[1], 0, 0)])
        if len(xs) >= 3 and len(ys) >= 2:
            out.append(Grid(xs, ys, mine, group))
    return out


def ended(t: str) -> bool:
    """Does the text end like a sentence or an item? Marks of notes behind the full stop do not matter."""
    return bool(re.search(r"[.:;!?]$", re.sub(r"\s*(?:\[\^\d+\]|<sup>[^<]*</sup>)", "", t)))


class Doc:
    def __init__(self, lines: list[Line], body: int, grids: dict[int, list[Grid]] | None = None) -> None:
        self.lines, self.body, self.grids = lines, body, grids or {}
        self.last = 0                             # number of the last article
        long = [x for x in lines if x.right - x.left > 0.8 * (x.edge - x.margin) > 0]
        self.justified = sum(x.right >= x.edge - 12 for x in long) > 0.85 * len(long)
        self.par = 0                              # and of the last paragraph in it
        self.out: list[str] = []
        self.notes: list[tuple[str, str]] = []    # (label, text)
        self.used: Counter = Counter()
        self.open: list[tuple[str, bool]] = []    # lines of the paragraph being read: (text, reaches the edge)
        self.prefix = ""
        self.base = 0                             # where the label of the open list item stands
        self.hang = 0                             # where the text of the open list item starts, from the margin
        self.levels: list[int] = []
        self.letter = -99                         # where the last item with a letter or number started
        self.articles = 0

    # -- inline text

    def ref(self, label: str) -> str:
        if m := re.match(r"\s*(" + LATIN + r")\.?\s*(\d*)", label):          # "Art. 322 octies": part of the number
            return f"<sup>{m[1]}</sup>" + (self.ref(m[2]) if m[2] else "")
        if re.search(r"\d\)?\s*[,/]\s*\d", label):
            return "".join(self.ref(k) for k in re.split(r"[,/]", label) if k.strip())
        key = label.strip().rstrip("),")
        same = [i for i, (k, _) in enumerate(self.notes) if k == key]
        if not same:
            return f"<sup>{key}</sup>"
        i = same[min(self.used[key], len(same) - 1)]          # a few files number two notes alike
        self.used[key] += 1
        return f"[^{self.name(i)}]"

    def name(self, i: int) -> str:
        """A note keeps its printed number where that is unique."""
        labels = [k for k, _ in self.notes]
        return labels[i] if len(set(labels)) == len(labels) and all(k.isdigit() for k in labels) else str(i + 1)

    def inline(self, ps: list[Piece]) -> str:
        s, last = "", None
        for p in ps:
            t = p.text.replace("*", "\\*").replace("|", "\\|")
            if p.mark:
                unit = re.search(r"(?:^|[\s\d(/])(?:[kcdm]?m|ha)$", s) and p.text.strip() in ("2", "3") and p.top < last.top + 3
                s = s.rstrip() + (f"<sup>{p.text.strip()}</sup>" if unit else self.ref(p.text))
                if p.text != p.text.rstrip():
                    s += " "
            else:
                if last is not None and p.left - (last.end or last.right) > 2 and not s.endswith(" "):
                    s += " "
                s += t
            last = p
        s = re.sub(r"(\[\^\d+\])(?=[^\W\d_])", r"\1 ", ws(s))
        return re.sub(r"\s+(\[\^\d+\])", r"\1", s)

    # -- blocks

    @staticmethod
    def join(parts: list[str]) -> str:
        s = ""
        for t in parts:
            if s and re.search(r"[^\W\d_]-$", s) and not re.search(r"\s-$", s):
                w = re.match(r"[^\W\d_]*", t)[0]
                s = s + " " + t if w in UND else (s[:-1] if w[:1].islower() and not re.search(r"\b[A-ZÄÖÜ]{2,}-$", s) else s) + t
            elif s and re.search(r"\d[-/]$|\w/$", s):
                s += t
            else:
                s += (" " if s else "") + t
        return ws(s)

    def close(self) -> None:
        if self.open:
            s = self.join([t for t, _ in self.open])
            if s or self.prefix.strip():
                self.out += [(self.prefix + s).rstrip(), ""]
        self.open, self.prefix, self.hang = [], "", 0

    def add(self, ln: Line, ps: list[Piece]) -> None:
        self.open.append((self.inline(ps), ln.right >= ln.edge - 14))

    def heading(self, hashes: str, text: str) -> None:
        self.close()
        self.levels = []
        self.out += [f"{hashes} {text}", ""]

    def level(self, at: int) -> int:
        while self.levels and self.levels[-1] > at + 5:
            self.levels.pop()
        if not self.levels or self.levels[-1] < at - 5:
            self.levels.append(at)
        return len(self.levels) - 1

    # -- the notes at the end

    def take_notes(self) -> None:
        """The run of lines in small type after the law, each note opened by a raised figure at the margin."""
        ls, small = self.lines, 0.93 * self.body

        def opens(x: Line) -> bool:
            return bool(x.pieces[0].mark and x.main and x.size <= small and x.left <= x.margin + 6)
        start = None
        for i in range(len(ls)):
            if opens(ls[i]) and re.fullmatch(r"1\)?|\*\)?", ls[i].pieces[0].text.strip()):
                rest = ls[i:]
                if sum(x.size <= small for x in rest) >= 0.6 * len(rest) or \
                        sum(x.size <= small for x in rest[:12]) >= 0.9 * len(rest[:12]):
                    start = i
                    break
        if start is None:
            return
        end = start
        while end < len(ls) and (ls[end].size <= small or not ls[end].main):
            end += 1
        label, text = "", []
        found: list[tuple[str, list]] = []
        for x in ls[start:end]:
            if opens(x):
                label, text = x.pieces[0].text.strip().rstrip(")"), []
                found.append((label, text))
                text.append(x.pieces[1:])
            else:
                text.append(x.pieces)
        self.notes = [(a, self.join([self.note_line(p) for p in t])) for a, t in found]
        self.lines = ls[:start] + ls[end:]

    @staticmethod
    def note_line(ps: list[Piece]) -> str:
        s, last = "", None
        for p in ps:
            if last is not None and p.left - (last.end or last.right) > 2 and not s.endswith(" "):
                s += " "
            s += f"<sup>{p.text.strip()}</sup>" if p.mark else p.text.replace("*", "\\*").replace("|", "\\|")
            last = p
        return ws(s)

    # -- tables

    def table_end(self, i: int) -> int:
        """If a table starts at line i: the index after its last line, else i."""
        ls = self.lines

        def columns(x: Line) -> int:
            cells = x.cells
            if len(cells) == 2 and re.fullmatch(r"(?:\d+|[IVX]+|[A-Z])\.", ws(self.raw(cells[0]))) and x.pieces[0].bold:
                return 1                         # "1.   Zweck": a heading
            if self.is_item(x) and len(cells) > 1 and ws(self.raw(cells[0])) == self.label(x):
                cells = cells[1:]                # the label of a list item is no column
            return len(cells)
        if columns(ls[i]) < 2 or self.article(ls[i]):
            return i
        def alone(k: int) -> bool:               # no neighbour with columns
            return not any(0 <= n < len(ls) and ls[n].page == ls[k].page and columns(ls[n]) > 1 for n in (k - 1, k + 1))
        if alone(i) and self.open and ls[i].right > ls[i].edge - 14 and ls[i].left - ls[i].margin <= max(8, self.hang + 8) \
                and self.open[-1][1]:
            return i                             # one stretched line of a paragraph
        j, last = i, i
        while j < len(ls) and ls[j].page - ls[last].page <= 1 and self.grid_at(ls[j]) is None:
            x = ls[j]
            if self.article(x) or self.chapter(x) or (x.pieces[0].mark and x.left <= x.margin + 6 and columns(x) < 2):
                break
            if columns(x) >= 2:
                last = j
            elif x.right - x.left > 0.72 * (x.edge - x.margin) or j - last > 3 or \
                    (x.page == ls[last].page and x.top - ls[j - 1].bottom > 16):
                break
            j += 1
        # lines after the last one with columns that continue one of its cells
        k = last + 1
        while k < len(ls) and ls[k].page == ls[last].page and ls[k].left > ls[k].margin + 30 \
                and ls[k].top - ls[k - 1].bottom < 6 and not self.article(ls[k]):
            k += 1
        return k

    def above(self, i: int) -> int:
        """The first row of a table can begin with lines that have only the first column. How many were read as text?"""
        ls, n = self.lines, len(self.open)
        if not 1 <= n <= 2 or "<sup>" in self.prefix or ended(self.open[-1][0]) or i < n:
            return 0
        second = ls[i].cells[-1][0].left
        if any(ls[k].page != ls[i].page or ls[k].right > second - 5 or ls[k + 1].top - ls[k].bottom > 4 for k in range(i - n, i)):
            return 0
        self.open, self.prefix, self.hang = [], "", 0
        return n

    def table(self, a: int, b: int) -> None:
        self.close()
        rows = self.lines[a:b]
        cols = self.columns([x for x in rows if len(x.cells) > 1])

        def col(c: list[Piece], margin: int) -> int:
            l, r = c[0].left - margin, max(p.right for p in c) - margin
            return max(range(len(cols)), key=lambda k: (min(r, cols[k][1] + 1) - max(l, cols[k][0]), -abs(l - cols[k][0])))
        grid: list[list[list[str]]] = []
        prev = None
        starts = Counter(col(c[0], x.margin) for x in rows if len(x.cells) > 1 for c in [self.split(x, cols)])
        lead = min(starts, key=lambda k: (-starts[k] if starts[k] > 1 else 0, k)) if starts else 0
        full = len(cols) - 1
        for x in rows:
            gap = 99 if prev is None or prev.page != x.page else x.top - prev.bottom
            cells = [(col(c, x.margin), self.inline(c)) for c in self.split(x, cols)]
            first, text = cells[0]
            head = " ".join(grid[-1][lead]) if grid else ""
            goes_on = head.endswith("-") or bool(re.match(r"[a-zäöü(]", text)) and not LABEL.match(text)
            filled = bool(grid) and any(grid[-1][k] for k in range(lead + 1, full + 1))
            if prev is None or gap >= 9:
                new = True
            elif first < full and LABEL.match(text):
                new = True
            elif first > lead:                   # only further columns: these cells go on
                new = False
            elif first < lead or LABEL.match(text):
                new = True
            elif len(cells) == 1:
                new = filled and not goes_on
            else:
                new = filled or not goes_on and bool(re.search(r"[.;]$", head)) or gap >= 4 and filled
            if new:
                grid.append([[] for _ in cols])
            for k, t in cells:
                grid[-1][k].append(t)
            prev = x
        md = [[self.join(c) for c in r] for r in grid]
        self.out += ["| " + " | ".join(md[0]) + " |", "|" + "---|" * len(cols)]
        self.out += ["| " + " | ".join(r) + " |" for r in md[1:]] + [""]

    def grid_at(self, x: Line) -> Grid | None:
        mid = (x.top + x.bottom) / 2
        return next((g for g in self.grids.get(x.page, []) if g.top < mid < g.bottom), None)

    def ruled(self, i: int, g: Grid) -> int:
        """A table with drawn lines: each piece belongs to the cell whose lines surround it."""
        self.close()
        ls, rows = self.lines, []
        while True:
            j = i
            cells: dict[tuple[int, int], list[tuple[Line, list[Piece]]]] = {}
            while j < len(ls) and self.grid_at(ls[j]) is g:
                for p in [q for p in ls[j].pieces for q in g.cut(p)]:
                    at = g.cell(p)
                    here = cells.setdefault(at, [])
                    if here and here[-1][0] is ls[j]:
                        here[-1][1].append(p)
                    else:
                        here.append((ls[j], [p]))
                j += 1
            page = [[self.join([self.inline(ps) for _, ps in cells.get((r, c), [])]) for c in range(len(g.xs) - 1)]
                    for r in range(len(g.ys) - 1)]
            page = [r for r in page if any(r)]
            if rows and page and page[0] == rows[0]:         # the heading is repeated on each page
                page = page[1:]
            rows += page
            i = j
            nxt = self.grid_at(ls[i]) if i < len(ls) else None
            if nxt is None or ls[i].page != ls[i - 1].page + 1 or len(nxt.xs) != len(g.xs):
                break
            g = nxt
        keep = [c for c in range(len(rows[0]))if any(r[c] for r in rows)] if rows else []
        if keep:
            self.out += ["| " + " | ".join(rows[0][c] for c in keep) + " |", "|" + "---|" * len(keep)]
            self.out += ["| " + " | ".join(r[c] for c in keep) + " |" for r in rows[1:]] + [""]
        return i

    @staticmethod
    def columns(rows: list[Line]) -> list[list[int]]:
        """Columns are the runs between strips that (nearly) no line writes into; a heading may lie across them."""
        used: Counter = Counter()
        for x in rows:
            for a, b in zip(x.pieces, [*x.pieces[1:], None]):
                right = b.left if b and b.left - a.right <= 5 else a.right        # the same text goes on
                used.update(range(a.left - x.margin, right - x.margin + 1))
        few, cols = len(rows) // 9, []
        for at in range(min(used), max(used) + 1):
            if used[at] > few:
                if cols and at - cols[-1][1] <= 5:
                    cols[-1][1] = at
                else:
                    cols.append([at, at])
        return cols

    @staticmethod
    def split(x: Line, cols: list[list[int]]) -> list[list[Piece]]:
        """The cells of a line; a gap too narrow for a tab still counts where a column starts."""
        out = []
        for c in x.cells:
            out.append([c[0]])
            for a, b in zip(c, c[1:]):
                if not b.mark and b.left - a.right > 5 and any(
                        abs(b.left - x.margin - k[0]) <= 5 or a.right - x.margin < k[0] <= b.left - x.margin + 2 for k in cols[1:]):
                    out.append([])
                out[-1].append(b)
        return out

    # -- what a line is

    @staticmethod
    def raw(ps: list[Piece]) -> str:
        s, last = "", None
        for p in ps:
            if not p.mark:
                s += (" " if last is not None and p.left - (last.end or last.right) > 2 else "") + p.text
            last = p
        return s

    def article(self, x: Line) -> re.Match | None:
        p = x.pieces[0]
        if p.bold and x.left <= x.margin + 30 and len(x.cells) == 2 and (m := ARTICLE.fullmatch(ws(self.raw(x.cells[0])))) and not m[2]:
            return m                             # "  § 1   Title", a little set in
        if p.mark or x.left > x.margin + 8 or x.size < 0.93 * self.body:
            return None
        if p.bold and len(x.cells) == 2 and re.fullmatch(r"\d{1,2}\.|Ziffer \d{1,2}", ws(self.raw(x.cells[0]))) and not x.cells[1][0].bold:
            return re.match(r"(\d+\.|Ziffer \d+)()", ws(self.raw(x.cells[0])))        # "35.   Haftung": the provisions of a concordat
        if p.bold:
            bold = ""
            for q in x.pieces:
                if q.mark:
                    continue
                if not q.bold:
                    break
                bold += q.text
            return ARTICLE.fullmatch(ws(bold))
        # A few acts set "Art. 1" in italics or in plain type: then its title must stand apart, and the numbers run on.
        m = ARTICLE.fullmatch(ws(self.raw(x.cells[0])))
        if not m or not (len(x.cells) == 2 and (not m[2] or LABEL.fullmatch(m[2])) or len(x.cells) == 1 and p.italic
                         and re.match(r"[A-ZÄÖÜ]", m[2]) and len(m[2]) < 80 and not re.search(r"[.;:,]$", m[2])):
            return None
        n = int(re.search(r"\d+", m[1])[0])
        return m if n == self.last + 1 or (n == self.last and re.search(r"\d\s?[a-z]", m[1])) else None

    def chapter(self, x: Line) -> bool:
        return bool(x.main) and all(p.bold for p in x.main) and not self.article(x) and x.size >= 0.93 * self.body

    def label(self, x: Line) -> str:
        m = LABEL.match(ws(self.raw([p for p in x.pieces])))
        return m[1] if m else ""

    def is_item(self, x: Line) -> bool:
        return bool(self.label(x)) and not x.pieces[0].mark

    # -- the document

    def run(self) -> str:
        self.take_notes()
        ls, i, prev = self.lines, 0, None
        while i < len(ls):
            x = ls[i]
            gap = 99 if prev is None else (0 if x.page != prev.page else x.top - prev.bottom)
            turned = prev is not None and x.page != prev.page
            if self.article(x) and self.grid_at(x) is None:
                i = self.read_article(i)
            elif self.grid_at(x) is None and (self.chapter(x) or self.section(i)):
                i = self.read_heading(i)
            elif (g := self.grid_at(x)) is not None:
                i = self.ruled(i, g)
            elif (end := self.table_end(i)) > i:
                self.table(i - self.above(i), end)
                i = end
            else:
                self.text(x, gap, turned, prev)
                i += 1
            prev = ls[i - 1]
        self.close()
        foot = [f"[^{self.name(i)}]: {t}".rstrip() for i, (_, t) in enumerate(self.notes)]
        if not self.articles and len(re.findall(r"(?m)^(?:§|Art\.) ?[12]\b(?! (?:Abs|Bst|Ziff|des|der|und))", "\n".join(x.plain for x in ls))) > 1:
            raise NotReadable("articles not in bold")
        return convert.join_items(convert.tidy("\n".join(self.out + [""] + foot)))

    def section(self, i: int) -> bool:
        """A short line between two articles that stands alone: in italics, or numbered (not every file says what is
        in italics). A provision that amends another act may be in italics as a whole; that is text."""
        ls, x = self.lines, self.lines[i]
        if len(x.cells) == 2 and i + 1 < len(ls) and re.fullmatch(r"[A-Z]\.|[IVX]+\.", ws(self.raw(x.cells[0]))) \
                and x.left <= x.margin + 8 and x.right < x.edge - 60 and self.article(ls[i + 1]) and not re.search(r"[.;:,]$", x.plain):
            return True                          # "A.   Kursorische Weiterbildungen", then an article
        if not self.articles or not x.main or x.left > x.margin + 8 or x.size < 0.93 * self.body or x.pieces[0].mark \
                or len(x.cells) > 1 or re.match(r"§|Art\.", x.plain) or re.search(r"[.;:,]$", x.plain):
            return False
        if i and ls[i - 1].page == x.page and x.top - ls[i - 1].bottom < 9:
            return False
        j = i + 1
        while j < len(ls) and ls[j].page == x.page and ls[j].top - ls[j - 1].bottom < 6 and j - i < 3:
            j += 1
        if j - i > 2 or j >= len(ls):
            return False
        if all(p.italic for p in x.main):
            return True
        lab = self.label(x) or re.match(r"[A-Z]{1,2}\. |[IVX]+\. |Übergangsbestimmung", x.plain)
        if x.plain.startswith("Übergangsbestimmung"):
            return True
        return bool(lab) and x.plain[0] not in "-–−•" and (
            bool(self.article(ls[j])) or (j - i == 1 and self.section(j)))

    def read_article(self, i: int) -> int:
        ls, x = self.lines, self.lines[i]
        n = 0                                   # pieces of "§ 12a" and its note marks
        got = ""
        for p in x.pieces:
            if p.mark or ((not x.pieces[0].bold or re.match(r"\d", x.pieces[0].text.strip())) and any(p is q for q in x.cells[0])) or (p.bold and not ARTICLE.fullmatch(ws(got) or "-")) or (p.bold and p.left - x.pieces[n - 1].right < 8):
                got += "" if p.mark else p.text
                n += 1
            else:
                break
        m = ARTICLE.match(ws(got)) or re.match(r"(\d+\.|Ziffer \d+)()", ws(got))
        marks = "".join(self.ref(p.text) for p in x.pieces[:n] if p.mark)
        title = [self.inline(x.pieces[n:])] if x.pieces[n:] else []
        if m[2]:
            title.insert(0, m[2])
        at = x.pieces[n].left - x.margin if x.pieces[n:] else 0
        j = i + 1
        while at > 20 and j < len(ls) and ls[j].page == x.page and -6 <= ls[j].left - ls[j].margin - at <= 100 \
                and ls[j].top - ls[j - 1].bottom < 9 and len(ls[j].cells) == 1:
            title.append(self.inline(ls[j].pieces))
            j += 1
        text = self.titles(title)
        self.heading("######", ws(re.sub(r"^(§+|Art\.)\s*", r"\1 ", m[1])) + marks + (" " + text if text else ""))
        self.articles += 1
        self.par = 0
        self.last = int(re.findall(r"\d+", m[1])[-1])
        return j

    def titles(self, title: list[str]) -> str:
        """The lines of a title; "2. Pflichten" / "a) Grundsatz" are two steps of it, not one sentence."""
        steps: list[list[str]] = []
        for t in title:
            if not steps or LABEL.match(t):
                steps.append([])
            steps[-1].append(t)
        return " – ".join(self.join(s) for s in steps)

    def read_heading(self, i: int) -> int:
        ls, x = self.lines, self.lines[i]
        bold = self.chapter(x)
        parts, j = [self.inline(x.pieces)], i + 1
        while j < len(ls) and ls[j].page == x.page and ls[j].top - ls[j - 1].bottom < 6 and (self.chapter(ls[j]) if bold else True) \
                and (ls[j - 1].right > ls[j - 1].edge - 60 or not re.match(r"(?:[IVX]+|[A-Z]|\d+)\. ", ls[j].plain)):
            parts.append(self.inline(ls[j].pieces))
            j += 1
        text = self.join(parts)
        hashes = "#" if bold else "###" if re.match(r"[a-z]{1,2}\)", text) else "##"
        self.heading(hashes, text)
        return j

    def text(self, x: Line, gap: int, turned: bool, prev: Line | None) -> None:
        at = x.left - x.margin
        first = x.pieces[0]
        number = int(re.match(r"\d+", first.text.strip())[0]) if first.mark and re.match(r"\d", first.text.strip()) else 0
        if number not in (0, 1, self.par, self.par + 1) and self.open and not ended(self.open[-1][0]) and gap < 8 \
                and any(k == str(number) for k, _ in self.notes):
            self.open[-1] = (self.open[-1][0] + self.ref(first.text), False)     # a note mark that slipped to the next line
            self.add(x, x.pieces[1:])
            return
        if number and at <= 8 and len(x.pieces) > 1:        # paragraph 1, 2, 3
            self.close()
            self.levels = []
            self.prefix = f"<sup>{first.text.strip()}</sup> "
            self.par = int(re.match(r"\d+", first.text.strip())[0])
            rest = x.pieces[1:]
            if LABEL.match(ws(self.raw(rest))) and len(x.cells) > 1:
                self.out += [self.prefix.strip(), ""]
                self.prefix = ""
                x = Line(x.page, x.top, x.bottom, rest, x.margin, x.edge, x.cells[1:])
                self.item(x)
            else:
                self.add(x, rest)
            return
        if self.is_item(x) and self.starts_item(x):
            self.item(x)
            return
        m = re.match(r"\s*(\d{1,2})\s+(?=[A-ZÄÖÜ])", first.text)      # a paragraph number that was not raised
        if m and at <= 8 and self.articles and self.par and int(m[1]) == self.par + 1 \
                and (not self.open or ended(self.open[-1][0])):
            self.close()
            self.levels, self.par = [], int(m[1])
            self.prefix = f"<sup>{m[1]}</sup> "
            self.add(x, [Piece(first.top, first.left, first.right, first.bottom, first.size, first.bold, first.italic,
                               first.text[m.end():]), *x.pieces[1:]])
            return
        flush = at <= 8
        if first.tab and 12 <= at <= 70 and not first.mark and self.articles and gap < 12 and x.left - first.left == 0 \
                and not (self.open and self.prefix.strip() and self.hang and not ended(self.open[-1][0])):
            self.close()                         # a list item whose letter is drawn, but not in the file as text
            self.prefix, self.hang, self.base = "- ", at, at
            self.add(x, x.pieces)
            return
        if self.open and self.hang:               # inside a list item
            loose = abs(at - self.base) <= 4 and self.open[-1][1] and not ended(self.open[-1][0])    # not set in
            if gap < 8 and (at >= self.hang - 8 or loose):
                self.add(x, x.pieces)
                return
            self.close()
        elif self.open and gap < 8 and (not turned or self.runs_on(x)) and not self.breaks(x, prev):
            self.add(x, x.pieces)
            return
        self.close()
        if flush:
            self.levels = []
        self.add(x, x.pieces)

    def breaks(self, x: Line, prev: Line | None) -> bool:
        """A line that ends early after a full stop ended a paragraph, also where no space follows."""
        if prev is None or prev.page != x.page or not re.match(r"[«\"(]?[A-ZÄÖÜ§\d]", x.plain) and self.articles:
            return False
        early = prev.edge - prev.right > (18 if self.justified else 0.15 * (prev.edge - prev.margin))
        t = self.open[-1][0]
        return early and (ended(t) or (not self.articles and re.sub(r"\[\^\d+\]", "", t).endswith(",") and prev.left <= prev.margin + 8))

    def runs_on(self, x: Line) -> bool:
        """Does the paragraph at the bottom of a page go on at the top of the next?"""
        t, full = self.open[-1]
        return full or not ended(t)

    def starts_item(self, x: Line) -> bool:
        """A label opens an item if its text stands apart from it; "12. Mai" at the start of a line does not."""
        lab = self.label(x)
        if re.fullmatch(r"\d+\.", lab) and self.open and self.prefix.strip() == f"- {int(lab[:-1]) - 1}.":
            return True                          # the next number
        if re.match(r"\d", lab) and re.match(r"\d{1,2}\.\s*(?:Jan|Feb|März|Apr|Mai|Jun|Jul|Aug|Sep|Okt|Nov|Dez)", self.raw(x.pieces)):
            return False
        if len(x.cells) > 1 or not lab[0].isdigit():
            return True
        first = x.pieces[0]
        return ws(first.text) == lab and len(x.pieces) > 1 and x.pieces[1].left - first.right > 3 or not self.open \
            or ended(self.open[-1][0]) or self.open[-1][0].endswith(",")

    def item(self, x: Line) -> None:
        lab, at = self.label(x), x.left - x.margin
        dash = lab in "-–−•"
        if dash and abs(at - self.letter) <= 5 and self.levels and (
                self.levels[-1] > at + 5 or self.open and self.open[-1][0].endswith(":")):
            at += 10                             # dashes below "a) ...:" that are printed as far left as the letter
        elif not dash:
            self.letter = at
        self.close()
        seen, rest = "", []
        for p in x.pieces:                       # cut the label off the first piece or pieces
            if seen == lab:
                rest.append(p)
            elif p.text.strip() and (seen + p.text.strip()).startswith(lab):
                tail = p.text.lstrip()[len(lab) - len(seen):].lstrip()
                seen = lab
                if tail:
                    rest.append(Piece(p.top, p.left + 1, p.right, p.bottom, p.size, p.bold, p.italic, tail))
            else:
                seen += p.text.strip()
        apart = bool(rest) and rest[0].left - x.left > 8          # else the file does not say where the text starts
        self.prefix = "  " * self.level(at) + f"- {lab} "
        self.hang = rest[0].left - x.margin if apart else at + 16
        self.base = at
        if rest:
            self.add(x, rest)
        else:
            self.open.append(("", False))


def mend(md: str, plain: str) -> str:
    """Some files are spaced so that a word falls apart ("Träge rschaften"). Where the text layer read by pdftotext
    has it whole, and never has the two halves as neighbours, it is one word."""
    words = re.findall(r"[^\W\d_]+", plain)
    whole, pairs = set(words), set(re.findall(r"(?=\b([^\W\d_]+\s+[a-zäöüß]+)\b)", plain))
    pairs = {ws(p) for p in pairs}

    def join(m: re.Match) -> str:
        a, b = m[1], m[2]
        return a + b if a + b in whole and not (b in SMALL and len(a) > 4) and f"{a} {b}" not in pairs else m[0]
    return re.sub(r"\b([^\W\d_]+) ([a-zäöüß]+)\b", join, re.sub(r"\b([^\W\d_]+) ([a-zäöüß]+)\b", join, md))


FURNITURE = re.compile(r"(?m)\A---\n[\s\S]*?\n---\n|\d{0,3}\s*(?:SRSZ\s*)\d{1,2}\.\s?\d{1,2}\.\s?\d{4}(?:\s+\d{1,3}\b)?|^[\s\f]*[\d.]+[a-z]?\s*$")


def gone(plain: str, md: str) -> list[str]:
    """Words and figures of the text layer that are nowhere in our text. Both come from the same file, so there should be
    none: a passage that was dropped shows here, however short. A word cut by a hyphen in a narrow column counts as there."""
    def norm(t: str) -> str:
        return unicodedata.normalize("NFKC", t.replace("\u00ad", "-"))
    text = re.sub(r"</?\w+>", " ", norm(md))
    glued = re.sub(r"[\W_]+", "", text)
    have = set(re.findall(r"[^\W\d_]+", text))
    out = []
    for w in dict.fromkeys(re.findall(r"[^\W\d_]{3,}|\d{2,}", FURNITURE.sub("", norm(plain)))):
        if w not in glued and not any(w[:k] in have and w[k:] in glued for k in range(1, len(w))):
            out.append(w)
    return out


def to_markdown(xml: str, plain: str = "", drawn: dict[int, list[Grid]] | None = None) -> str:
    md = Doc(*read(xml), drawn).run()
    return mend(md, plain) if plain else md


def drawing(f: Path, page: int) -> tuple[str, float, float]:
    """One page as SVG, and how far it is shifted: the drawing starts at the corner of the visible part of the page
    (CropBox), the text pieces count from the corner of the whole sheet (MediaBox)."""
    at = ["-f", str(page + 1), "-l", str(page + 1), str(f)]
    r = subprocess.run(["pdftocairo", "-svg", *at, "-"], capture_output=True, timeout=60)
    box = dict(re.findall(r"(MediaBox|CropBox):\s+(.+)", subprocess.run(["pdfinfo", "-box", *at], capture_output=True, timeout=60)
                          .stdout.decode("utf-8", errors="replace")))
    if r.returncode or len(box) < 2:
        return "", 0, 0
    (x, _, _, top), (cx, _, _, ctop) = ([float(v) for v in box[k].split()] for k in ("MediaBox", "CropBox"))
    return r.stdout.decode("utf-8", errors="replace"), (cx - x) * SCALE, (top - ctop) * SCALE


def drawn_tables(f: Path, xml: str) -> dict[int, list[Grid]]:
    """The ruled tables of the pages on which some line has columns."""
    out = {}
    for page in sorted({x.page for x in read(xml)[0] if len(x.cells) > 1 and not ARTICLE.match(x.plain)}):
        svg, dx, dy = drawing(f, page)
        if svg:
            out[page] = grids(svg, dx, dy)
    return out


def overprinted(xml: str) -> list[int]:
    """Pages on which two lines of text overlap by half a line: one of them is not visible."""
    def clash(a: Line, b: Line) -> bool:
        return any(min(p.bottom, q.bottom) - max(p.top, q.top) > 5 and min(p.right, q.right) - max(p.left, q.left) > 40
                   for p in a.pieces if len(p.text.strip()) > 15 for q in b.pieces if len(q.text.strip()) > 15)
    lns = read(xml)[0]
    return sorted({x.page for i, x in enumerate(lns) for y in lns[i + 1:i + 4]
                   if x.page == y.page and (x.top, x.bottom) != (y.top, y.bottom) and clash(x, y)})


def printed(xml: str, page: int, svg: str, dx: float = 0, dy: float = 0) -> str:
    """The same file without the text of this page that is cut off when it is drawn (left over from an older version)."""
    glyphs = [(float(x) * SCALE + dx, float(y) * SCALE + dy) for x, y in re.findall(r'<use xlink:href="#glyph[^"]*" x="([\d.]+)" y="([\d.]+)"', svg)]
    start, end = [(m.start(), m.end()) for m in PAGE.finditer(xml)][page]

    def visible(m: re.Match) -> str:
        top, left, width, height = (int(m.group(k)) for k in range(1, 5))
        n = len(html.unescape(re.sub(r"<[^>]+>", "", m.group(6))))
        drawn = sum(abs(y - top - 0.8 * height) <= 1.5 and left - 2 <= x <= left + width for x, y in glyphs)
        return m.group(0) if width < 1 or drawn and (n == 1 or abs(drawn - n) <= 1) else ""
    return xml[:start] + PIECE.sub(visible, xml[start:end]) + xml[end:]


def layout(pdf: bytes) -> tuple[str, dict[int, list[Grid]]]:
    """What the file says about its layout: the pieces of text, and the ruled tables by page."""
    with tempfile.TemporaryDirectory(prefix="swisslaw-pdf-") as t:
        f = Path(t) / "in.pdf"
        f.write_bytes(pdf)
        r = subprocess.run(["pdftohtml", "-xml", "-i", "-stdout", "-enc", "UTF-8", str(f)], capture_output=True, timeout=60)
        if r.returncode != 0:
            raise NotReadable(f"pdftohtml exit {r.returncode}")
        xml = r.stdout.decode("utf-8", errors="replace")
        for page in overprinted(xml):
            svg, dx, dy = drawing(f, page)
            if svg:
                xml = printed(xml, page, svg, dx, dy)
        return xml, drawn_tables(f, xml)


def pdf_to_markdown(pdf: bytes, plain: str = "") -> str:
    """`plain` is the text layer of the same file; it only tells which blanks stand inside a word."""
    xml, drawn = layout(pdf)
    return to_markdown(xml, plain, drawn)
