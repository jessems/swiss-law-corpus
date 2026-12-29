"""Structured text from Jura's tagged PDFs.

Jura publishes its law as PDF only. The files are Word documents set as a table of two columns, and the PDF keeps
that table as structure tags: the title of an article stands in the left cell, the article in the right one, and a
heading such as "SECTION 1 : ..." has a row of its own. This module reads those rows. Like tagged.py it never uses
font or position.
"""
from __future__ import annotations

import re

from . import tagged
from .portals import ART, _Page, rank_of
from .tagged import El, _ws

HEADING = re.compile(r"(?:TITRE|CHAPITRE|SECTION|PARTIE|LIVRE|ANNEXE|Titre|Chapitre|Section|Sous-section|SOUS-SECTION|Annexe)"
                     r"\s+(?:[IVXLC]+|\d+|PREMI[EÈ]RE?|[Pp]remi[eè]re?|[A-Z])\s?(?:bis|ter|quater|[a-z])?\b\s*(?:\[\^\d+\])*\s*(?:[:.–-]|$)"
                     r"|ANNEXE\b")
NUMBER = re.compile(r"(\d{1,2}(?:bis|ter|quater|quinquies|[a-z])?)\s+(?=[A-ZÀ-Þ«\"“(…\[]|\.\.\.)")
POINT = re.compile(r"((?:[a-z]{1,2}|\d{1,2})(?:bis|ter|quater|quinquies)?[).°]|[-–—•])\s+")
NOTE = re.compile(r"(\d{1,3})\s?\)\s*(.*)")


PART = re.compile(r"[IVX]{1,5}(?:bis)?[.)]\s+\S.{2,110}(?<![.;:,])$")
SUBPART = re.compile(r"(?:\d{1,2}|[A-Z])(?:bis)?\.\s+[A-ZÀ-Þ].{2,110}(?<![.;:,])$")


def starts(s: str) -> bool:
    """A cell that opens an article or a heading."""
    return bool(ART.match(s) and re.match(r"Art\.|Article premier|Article unique", s) or HEADING.match(s))


class _Jura(_Page):
    """First a list of what the cells say, then the text: the notes stand at the end, among the paragraphs."""

    def __init__(self) -> None:
        super().__init__()
        self.said: list[tuple[str, str, int]] = []     # (kind, text, level)
        self.law = False                               # inside the grid of titles and articles

    # ---- reading
    def words(self, e: El) -> str:
        parts: list[str] = []
        for k in e.kids:
            if isinstance(k, str):
                parts.append(k.replace("*", "\\*"))
            elif k.tag == "Figure":
                parts.append("[Bild]")
            elif k.tag not in ("Table", "L"):
                s = self.words(k)
                m = re.fullmatch(r"\s*(\d{1,3})\s?\)\s*", s)
                if m and k.tag in ("Link", "Span", "Reference") and _ws("".join(parts)):
                    parts.append(f"[^{self.notes.setdefault(m[1], len(self.notes) + 1)}]")
                elif k.num("BaselineShift") > 0 and re.fullmatch(r"\s*\w{1,4}\s*", s) and _ws("".join(parts)):
                    parts.append(f"<sup>{s.strip()}</sup>")
                else:
                    parts.append(s)
        return "".join(parts)

    def cell(self, e: El, level: int = 0) -> None:
        for k in e.kids:
            if isinstance(k, str):
                self.say("p", k)
            elif k.tag == "Table":
                self.table_or_grid(k)
            elif k.tag == "L":
                for li in k.kids:
                    if isinstance(li, El):
                        self.point(li, level)
            elif k.tag in ("P", "Span", "Link") or re.fullmatch(r"H\d?", k.tag):
                self.say("p", self.words(k))
                self.cell_inside(k, level)
            else:
                self.cell(k, level)

    def cell_inside(self, e: El, level: int) -> None:
        for k in e.kids:
            if isinstance(k, El) and k.tag in ("Table", "L"):
                holder = El("Div")
                holder.kids = [k]
                self.cell(holder, level)

    def point(self, li: El, level: int) -> None:
        label = _ws(" ".join(self.words(k) for k in li.kids if isinstance(k, El) and k.tag == "Lbl"))
        first = True
        for k in li.kids:
            if isinstance(k, str):
                self.say("item" if first else "more", f"{label} {k}", level)
                first = False
            elif k.tag == "L":
                self.cell_inside(li, level + 1)
            elif k.tag != "Lbl":
                blocks = [x for x in k.kids if isinstance(x, El) and x.tag in ("P", "L", "Table")]
                direct = El("P")
                direct.kids = [x for x in k.kids if x not in blocks]
                if k.tag == "P":
                    direct, blocks = k, []
                for b in ([direct] if _ws(self.words(direct)) else []) + blocks:
                    if b.tag == "P":
                        self.say("item" if first else "more", f"{label} {self.words(b)}" if first else self.words(b), level)
                        first = False
                    else:
                        holder = El("Div")
                        holder.kids = [b]
                        self.cell(holder, level + 1)

    def say(self, kind: str, text: str, level: int = 0) -> None:
        text = re.sub(r"\s+(\[\^\d+\])", r"\1", _ws(text))
        if text:
            self.said.append((kind, text, level))

    def table_or_grid(self, t: El) -> None:
        """Rows of the grid are read as title and text; rows that fill several cells beside the title are a table
        of figures, also when they stand between rows of the grid."""
        rows = [[c for c in r.kids if isinstance(c, El) and c.tag in ("TD", "TH")] for r in rows_of(t)]
        rows = [r for r in rows if any(self.seen(c) for c in r)]
        if not self.is_grid(rows):
            self.data(rows)
            return
        held: list[list[El]] = []
        for r in rows:
            right = [c for c in r[1:] if self.seen(c)]
            opens = any(starts(self.seen(c)) for c in right)
            if len(right) > 1 and not opens:
                held.append(r[1:] if not self.seen(r[0]) else r)
                continue
            self.data(held)
            held = []
            if len(r) == 1:
                self.cell(r[0])
                continue
            if self.seen(r[0]):
                self.say("margin", re.sub(r"([a-zà-ÿ])- (?!(?:et|ou)\b)([a-zà-ÿ]{2})", r"\1\2", _ws(
                    " ".join(self.words(k) if isinstance(k, El) else k for k in r[0].kids))))
            for c in right:
                self.cell(c)
        self.data(held)

    def data(self, rows: list[list[El]]) -> None:
        if rows:
            t = El("Table")
            for r in rows:
                tr = El("TR")
                tr.kids = r
                t.kids.append(tr)
            d = tagged._Doc()
            d.table(t)
            if d.out:
                self.said.append(("table", re.sub(r"\[\^\d+\]", "", "\n".join(d.out).strip()), 0))

    def is_grid(self, rows: list[list[El]]) -> bool:
        if any(starts(self.seen(c)) for r in rows for c in r):
            self.law = True
            return True
        many = sum(sum(bool(self.seen(c)) for c in r[1:]) > 1 for r in rows)
        empty = sum(not self.seen(r[0]) for r in rows)
        figures = sum(bool(re.match(r"\d", self.seen(r[0]))) for r in rows)
        return not many and not figures and (self.law or empty * 2 >= len(rows))

    def seen(self, c: El) -> str:
        return _ws(self.peek(c))

    def peek(self, k: "El | str") -> str:
        return k if isinstance(k, str) else "".join(self.peek(x) for x in k.kids)

    # ---- writing
    def write(self) -> str:
        self.take_notes()
        last, para = 0, 0
        for i, (kind, s, level) in enumerate(self.said):
            if kind == "margin":
                self.margins.append(s)
            elif kind == "table":
                self.flush()
                self.out += [s, ""]
            elif kind in ("item", "more"):
                self.point_line(s, level, kind == "item")
            elif HEADING.match(s) and len(s) < 300:
                self.heading(s, rank_of(s, 1))
                para = 0
            elif PART.match(s) or SUBPART.match(s) and self.before_article(i):
                self.heading(s, 4 if PART.match(s) else 5)
                para = 0
            elif (m := ART.match(s)) and last <= article_number(m[1]) <= last + 4:
                last = max([1, *map(int, re.findall(r"\d+", m[1]))])      # "Art. 5 à 12" ends at 12
                rest = s[m.end():]
                self.article(s[:m.end()])
                p = NUMBER.match(rest)
                para = 1 if p and p[1] == "1" else 0
                self.para(f"<sup>1</sup> {rest[p.end():]}" if para else rest)
            else:
                p = NUMBER.match(s)
                k = int(re.match(r"\d+", p[1])[0]) if p else 0
                if p and last and para <= k <= para + 5 and (k > para or not p[1].isdigit()):
                    para = k
                    self.para(f"<sup>{p[1]}</sup> {s[p.end():]}")
                elif POINT.match(s) and last:
                    self.point_line(s, 0, True)
                else:
                    self.para(s)
        return self.markdown()

    def before_article(self, i: int) -> bool:
        """The next thing is an article or its title, and we are not inside a list."""
        nxt = next((x for x in self.said[i + 1:i + 2]), None)
        return bool(nxt) and (nxt[0] == "margin" or starts(nxt[1])) and not (i and self.said[i - 1][1].endswith((":", ";", ",")))

    def point_line(self, s: str, level: int, new: bool) -> None:
        self.flush()
        m = POINT.match(s) if new else None
        if m:
            s = ("" if m[1] in "-–—•" else m[1] + " ") + s[m.end():]
        self.put("  " * level + ("- " if new else "  ") + s)

    def take_notes(self) -> None:
        """The last paragraphs "1) ...", "2) ..." are the notes, when the text has such marks."""
        start = next((i for i in range(len(self.said) - 1, -1, -1)
                      if (m := NOTE.match(self.said[i][1])) and m[1] == "1" and self.said[i][0] in ("p", "item")), None)
        if start is None or "1" not in self.notes:
            return
        label = ""
        for kind, s, _ in self.said[start:]:
            m = NOTE.match(s)
            if m and (not label or int(label) <= int(m[1]) <= int(label) + 3):
                label = m[1]
                self.note_text[label] = (self.note_text.get(label, "") + " " + m[2]).strip()
            elif label:
                self.note_text[label] = (self.note_text[label] + " " + s).strip()
        del self.said[start:]


def rows_of(t: El) -> list[El]:
    out = []
    for k in t.kids:
        if isinstance(k, El):
            out += [k] if k.tag == "TR" else rows_of(k) if k.tag in ("TBody", "THead", "TFoot") else []
    return out


def article_number(label: str) -> int:
    m = re.search(r"\d+", label)
    return int(m[0]) if m else 1


def to_markdown(listing: str) -> str:
    d = _Jura()
    d.cell(tagged.parse(listing))
    if not any(ART.match(s) for _, s, _ in d.said):
        raise tagged.NotTagged("no articles")
    return d.write()


def pdf_to_markdown(pdf: bytes, plain: str = "") -> str:
    return to_markdown(tagged.listing(pdf))
