"""Structured text of cantonal law from the official portals of Vaud, Geneva, Neuchâtel and Ticino.

Each portal shows the law in force as HTML, one page per act. LexFind's record of an act names the official file
(`original_url`), which gives the address of the page. What marks the structure differs:

  VD  Akoma Ntoso classes for every title, article, paragraph and list item
  GE  Word styles with speaking names (chapitre, article, TexteTL, retrait1, sousnote)
  NE  Word styles with speaking names (xChapitre, xMarginale, xNormal, xRetrait1a)
  TI  no names: position and type only (bold line in the margin = title of the article below, centred = heading)

All four are turned into the Markdown dialect of the rest of the corpus (see lexwork._Doc).
"""
from __future__ import annotations

import gzip
import json
import re
import urllib.parse
from pathlib import Path

from . import convert, lexfind, net
from .lexwork import _BLOCKS, _Doc, _Node, _parse, _ws

HOSTS = {"vd": "prestations.vd.ch", "ge": "silgeneve.ch", "ne": "rsn.ne.ch", "ti": "m3.ti.ch"}
LANG = {"vd": "fr", "ge": "fr", "ne": "fr", "ti": "it"}
net.HOSTS.setdefault(HOSTS["vd"], (1.05, ("/pub/blv-publication/",)))
net.HOSTS.setdefault(HOSTS["ge"], (5.1, ("/legis/program/books/rsg/htm/",)))       # robots.txt: Crawl-delay: 5
net.HOSTS.setdefault(HOSTS["ne"], (1.05, ("/DATA/",)))                             # robots.txt: only /DATA/
net.HOSTS.setdefault(HOSTS["ti"], (1.05, ("/CAN/RLeggi/public/",)))


# --------------------------------------------------------------------------------------------- the page

def law_only(ct: str, md: str) -> str:
    """The text in which a new figure means another version. Vaud's editors cite laws in notes the PDF does not
    print; the notes of the other portals list amendments, so there they count."""
    return re.sub(r"(?m)^\[\^\d+\]:.*$", "", md) if ct == "vd" else md


def page_url(ct: str, act: dict) -> str:
    """Address of the official HTML page of an act, from the file LexFind names; '' when it names none."""
    rec = lexfind.read_tol(int(act["key"].split("/")[-1]), refresh=False) or {}
    url = next((u.get("original_url") or "" for u in rec.get("dta_urls") or []), "")
    if ct == "vd":
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        m = re.search(r"/actes/consolide/([^?]+)", url)
        cote = urllib.parse.unquote(m[1]) if m else (q.get("cote") or [""])[0]
        return f"https://{HOSTS[ct]}/pub/blv-publication/actes/consolide/{urllib.parse.quote(cote)}?id={q['id'][0]}" \
            if cote and q.get("id") else ""
    if ct == "ti":
        m = re.search(r"/raccolta-leggi/legge/num/(\d+)$", url)
        return f"https://{HOSTS[ct]}/CAN/RLeggi/public/index.php/raccolta-leggi/legge/num/{m[1]}" if m else ""
    m = re.search(r"/books/rs(?:g|ne)/pdf/([^/]+)\.pdf$", url, re.I)
    book = {"ge": "legis/program/books/rsg", "ne": "DATA/program/books/rsne"}[ct]
    return f"https://{HOSTS[ct]}/{book}/htm/{m[1]}.htm" if m else ""


def raw_path(ct: str, number: str) -> Path:
    return net.cache_dir() / "portal" / ct / (urllib.parse.quote(number.strip(), safe="") + ".html.gz")


def _fetch(ct: str, url: str, date: str) -> bytes | None:
    if ct != "vd":
        return net.get(url, accept="text/html", tries=2, timeout=60)
    # Vaud: the page is a program; it asks for the versions of the act, then for the text of one of them
    base = f"https://{HOSTS[ct]}/pub/blv-publication/api/actes/"
    p = urllib.parse.urlparse(url)
    cote, aid = p.path.split("/")[-1], urllib.parse.parse_qs(p.query)["id"][0]
    got = net.get(f"{base}CONSOLIDE?id={aid}&cote={cote}", accept="application/json", tries=2, timeout=60)
    versions = json.loads(got or b"[]")
    v = next((v for v in versions if lexfind.dmy(v.get("versionDateMiseEnVigueur")) == date), None) or \
        next((v for v in versions if v.get("versionType") == "ACTUELLE"), None)
    return net.get(f"{base}{v['htmlId']}/html", accept="text/html", tries=2, timeout=60) if v and v.get("htmlId") else None


def read_page(ct: str, act: dict, url: str, date: str, refresh: bool = False) -> bytes | None:
    """The portal's page of one act (cached, compressed), or None when it has none or does not answer."""
    p = raw_path(ct, act["number"])
    if p.exists() and not refresh:
        return gzip.decompress(p.read_bytes())
    data = _fetch(ct, url, date)
    if data:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_bytes(gzip.compress(data))
        tmp.replace(p)
    return data


# ----------------------------------------------------------------------------------------- shared writer

SUFFIX = r"(?:bis|ter|quater|quinquies|sexies|septies|octies|novies|decies|[a-zA-Z]{1,2}(?![a-zà-ÿ]))"
NUM = rf"\d+(?:\s?(?:bis|ter|quater|quinquies|sexies|septies|octies|novies|decies)\b|{SUFFIX})?"
ART = re.compile(rf"^(\[?\s*(?:Article\s+(?:premier|unique)\b|Articolo\s+unico\b|Art(?:icle|icolo)?s?\.?\s*{NUM}"
                 rf"(?:\s*(?:à|[-–−]|,|et|e)\s*(?:Art\.\s*)?{NUM})*))\s*((?:\[\^\d+\]\s*)*)(\]?)\s*[.:]?\s*", re.I)
PARA = re.compile(r"^<sup>\s*(\d+\s?[a-z]*(?:\s*(?:[-–−]|à|e|et|,)\s*\d+\s?[a-z]*)*)\s*</sup>\s*")
ITEM = re.compile(r"^((?:\*?\(?(?:[a-z]{1,4}|[A-Z]|\d{1,3}(?:\.\d+)*)(?:bis|ter|quater|quinquies)?\*?\s?[.)°]+\)?\*?)|[-–−•])\s*")
RANK = [(r"parti?e?\b", 1), (r"(?:livre|libro)\b", 1), (r"(?:annexe|allegat[oi]|appendic)", 1), (r"tit(?:re|olo)\b", 2),
        (r"(?:chapitre|capitolo|cap\.)", 3), (r"(?:sous-section|sottosezione)", 5), (r"(?:section|sezione)\b", 4)]
LABEL = re.compile(r"^(?:(?:parti?e|livre|libro|titre|titolo|chapitre|capitolo|section|sezione|sous-section|sottosezione|annexe|allegato)"
                   r"(?:\s+(?:[IVXLC]+|\d+|[A-Z]|premi[eè]re?|prim[oa]|unique|unico)\s?(?:bis|ter|quater|[a-z])?)?|[IVXLC]+|[A-Z]|\d+)"
                   r"\s*[.:)]?\s*(?:\[\^\d+\]\s*)*$", re.I)


def rank_of(text: str, default: int) -> int:
    return next((r for p, r in RANK if re.match(p, text, re.I)), default)


class _Page(_Doc):
    """Lines of a page in reading order -> Markdown. Titles printed beside an article (`margin`) go into the
    article's heading; when no article follows, they stay a line of their own."""

    def __init__(self) -> None:
        super().__init__("")
        self.margins: list[str] = []
        self.above: list[int] = []        # ranks of the headings we are under
        self.open_label = False           # the last line written is a heading with a number and no name

    @staticmethod
    def note_ref(n: _Node) -> str:
        """Id of the footnote a link points to."""
        m = re.search(r"#(_ftn\d+|FN\w+)$", n.attrs.get("href") or "")
        return "" if n.tag != "a" else m[1] if m else n.attrs.get("identify", "") if n.has("akn-commentaire") else ""

    def inline(self, n: "_Node | str", plain: bool = False) -> str:
        if isinstance(n, str):
            return re.sub(r"\s+", " ", n).replace("*", "\\*")
        if self.note_ref(n):
            return f"[^{self.notes.setdefault(self.note_ref(n), len(self.notes) + 1)}]"
        return super().inline(n, plain)

    def text(self, n: "_Node | str", bold: bool = False) -> str:
        s = _ws(self.inline(n)).replace("<br> ", "<br>")
        s = re.sub(r"<(su[pb])>((?:\[\^\d+\]|\s)+)</\1>", r"\2", s)          # a note's mark needs no raising
        s = re.sub(r"</(su[pb])>(\s*)<\1>", r"\2", s).replace("****", "")
        s = s if bold else s.replace("**", "")
        s = re.sub(r"^(?:<br>|\s)+|(?:<br>|\s)+$", "", re.sub(r"\s+(\[\^\d+\])", r"\1", s))
        return "" if s in ("**", "*") else s

    def put(self, s: str) -> None:
        self.open_label = False
        if s:
            self.out += [s, ""]

    def flush(self) -> None:
        for m in self.margins:
            self.put(f"*{m.replace('*', '')}*")
        self.margins = []

    def heading(self, text: str, rank: int, name: bool = False) -> None:
        """`name`: the text is the name of the heading above it, if that one had only a number."""
        self.flush()
        text = _ws(text.replace("<br>", " ").replace("*", ""))
        if not text:
            return
        if self.open_label and name:
            self.out[-2] += " " + text
            self.open_label = False
            return
        while self.above and self.above[-1] >= rank:
            self.above.pop()
        self.above.append(rank)
        self.out += ["#" * min(len(self.above), 5) + " " + text, ""]
        self.open_label = bool(LABEL.match(text))

    def article(self, text: str, title: str = "") -> bool:
        """Writes the heading of an article and the text that follows it on the same line."""
        m = ART.match(text)
        if not m:
            return False
        label = _ws(m[1] + m[2].replace(" ", "") + m[3])
        name = " – ".join([x.replace("*", "") for x in self.margins] + ([title] if title else []))
        self.margins = []
        self.put("###### " + _ws(f"{label} {name}".replace("<br>", " ")))
        self.para(text[m.end():])
        return True

    def para(self, s: str) -> None:
        self.flush()
        self.put(PARA.sub(lambda m: f"<sup>{m[1]}</sup> ", s))

    def item(self, s: str, level: int) -> None:
        self.flush()
        m = ITEM.match(s)
        if m:
            label = m[1].replace("*", "")
            self.put("  " * level + "- " + ("" if label in "-–−•" else label + " ") + s[m.end():])
        else:
            self.put("  " * (level + 1) + s if s else "")

    def notes_at_end(self) -> None:
        self.flush()
        for ref in self.note_text:                         # a note nobody points to is still text of the page
            self.notes.setdefault(ref, len(self.notes) + 1)
        refs = sorted(self.notes.items(), key=lambda x: x[1])
        self.out += [""] + [f"[^{i}]: {self.note_text.get(ref, '')}".rstrip() for ref, i in refs]

    def markdown(self) -> str:
        self.notes_at_end()
        return convert.join_items(convert.tidy("\n".join(self.out).replace("****", "")))


def leaves(n: _Node, layout) -> list[_Node]:
    """The paragraphs and tables of a page in order. Tables for which `layout` is true are only a way to place
    text and are opened."""
    out: list[_Node] = []
    loose: list = []

    def close() -> None:
        if any(isinstance(k, _Node) or k.strip() for k in loose):
            p = _Node("p", {})
            p.kids = list(loose)
            out.append(p)
        loose.clear()
    for k in n.kids:
        if isinstance(k, _Node) and k.tag in ("head", "script", "style", "title"):
            continue
        if isinstance(k, _Node) and (k.tag in _BLOCKS or k.tag in ("tbody", "tr", "td", "body", "html", "form")
                                     or _Doc.holds_block(k)):
            close()
            opened = k.tag != "p" and (k.tag != "table" or layout(k))
            if k.tag == "p" and _Doc.holds_block(k):
                opened = True
            out += leaves(k, layout) if opened else [k]
        else:
            loose.append(k)
    close()
    return out


def word_notes(doc: _Page, root: _Node, prefix: str) -> None:
    """Word's footnotes: <div id="ftn3">, first link points back to the text. Removes them from the page."""
    def walk(n: _Node) -> None:
        for k in list(n.kids):
            if isinstance(k, _Node):
                m = re.fullmatch(prefix + r"(\d+)", k.attrs.get("id") or "")
                if m and k.tag == "div":
                    back = next((a for a in _all(k, "a") if "ftnref" in (a.attrs.get("href") or "")), None)
                    if back:
                        back.kids = []
                    doc.note_text["_ftn" + m[1]] = re.sub(r"(?:<br>|\s)+", " ", doc.text(k)).strip()
                    n.kids.remove(k)
                else:
                    walk(k)
    walk(root)


def _all(n: _Node, tag: str) -> list[_Node]:
    out = []
    for k in n.kids:
        if isinstance(k, _Node):
            out += ([k] if k.tag == tag else []) + _all(k, tag)
    return out


def _has(n: _Node, classes: tuple[str, ...]) -> bool:
    return any((p.attrs.get("class") or "") in classes for p in _all(n, "p"))


# ------------------------------------------------------------------------------------------------ Geneva

def ge_markdown(raw: bytes) -> str:
    d, root = _Page(), _parse(raw.decode("cp1252", errors="replace"))
    for p in leaves(root.find("body") or root, lambda t: _has(t, ("TitreLoi", "NoLoi"))):
        if p.tag == "table":
            d.flush()
            ge_history(d, p) if _has(p, ("Tteteintit",)) else d.table(p)
            continue
        cls = re.sub(r"0$", "", p.attrs.get("class") or "")
        s = d.text(p)
        if not s or cls == "NoLoi" or s == "Texte en vigueur":
            continue
        if cls == "article" or cls.startswith("sousmarg") and ART.match(s) or (cls.startswith(("Texte", "MsoNormal")) and re.match(r"(?i)\[?\s*Art\.?\s*\d", s)
                                and re.match(r"\s*(?:<\w+[^>]*>\s*)*\*\*", d.inline(p))):
            # the title of the article follows its number on the same line
            m = ART.match(s)
            if m and (cls == "article" or cls.startswith("sousmarg")):
                d.article(s[:m.end()], s[m.end():].replace("*", ""))
            elif not d.article(s):
                d.para(s)
        elif cls in ("partie", "titre", "chapitre", "section"):
            d.heading(s, rank_of(s, {"partie": 1, "titre": 2, "chapitre": 3, "section": 4}[cls]))
        elif cls.startswith(("sousnote", "sousmarg")):
            d.margins.append(s)
        elif cls.startswith("retrait") and cls[7:8].isdigit():
            d.item(s, int(cls[7]) - 1)
        else:
            d.para(d.text(p, bold=True) if not PARA.match(s) else s)
    return d.markdown()


def ge_history(d: _Page, t: _Node) -> None:
    """The table at the end: date of the act and of every amendment. The marks (1), (2) in the text point here."""
    rows = [[d.text(c) for c in r.kids if isinstance(c, _Node) and c.tag == "td"] for r in _all(t, "tr")]
    d.out += ["# Tableau des modifications", ""]
    head: list[list[str]] = []
    for r, tr in zip(rows, _all(t, "tr")):
        names = [a.attrs["name"] for a in _all(tr, "a") if re.match(r"FN\w+$", a.attrs.get("name") or "")]
        if names and any(r):
            text = _ws(re.sub(r"^\s*\w+\.\s*", "", r[0].replace("<br>", " ")))
            when = [x.replace("<br>", " ") for x in r[1:] if x]
            d.note_text[names[0]] = text + (f" (adopté {when[0]}" + (f", en vigueur {when[1]}" if len(when) > 1 else "") + ")"
                                            if when else "")
        elif any(r) and not re.match(r"Modifications", r[0]):
            head.append(r)
    w = max(map(len, head), default=0)
    for i, r in enumerate(head):
        d.out.append("| " + " | ".join(x.replace("|", "\\|") for x in r + [""] * (w - len(r))) + " |")
        if not i:
            d.out.append("|" + "---|" * w)
    d.out.append("")


# --------------------------------------------------------------------------------------------- Neuchâtel

def ne_markdown(raw: bytes) -> str:
    d, root = _Page(), _parse(raw.decode("cp1252", errors="replace"))
    body = root.find("body") or root
    word_notes(d, body, "ftn")
    first, day = True, []
    for p in leaves(body, lambda t: _has(t, ("xNom", "Nom", "xDateAdoption", "xEdition"))):
        if p.tag == "table":
            d.flush()
            d.table(p)
            continue
        cls = re.sub(r"^x|0$", "", p.attrs.get("class") or "").lower()
        s = d.text(p)
        if not s:
            continue
        if first and re.fullmatch(r"[\d.]+", s):           # the act's number, printed above the title
            first = False
            continue
        first = False
        if cls in ("nom", "edition"):
            s = _ws(s.replace("<br>", " "))
        if cls == "dateadoption":
            day.append(s)
            continue
        if day:
            d.put(" ".join(day))
            day = []
        named = any((a.attrs.get("name") or "").startswith("LVMPART_") for a in _all(p, "a"))
        if (named or re.match(r"\s*(?:<\w+[^>]*>\s*)*\*\*", d.inline(p))) and "citation" not in cls and d.article(s):
            continue
        if cls in ("titre", "chapitre", "section") or (cls.startswith("mso") and re.match(r"ANNEXE\b", s) and len(s) < 90):
            d.heading(s, rank_of(s, {"titre": 2, "chapitre": 3, "section": 4}.get(cls, 1)))
        elif cls in ("nomchapitre", "cfannexe"):
            d.heading(s, 3, name=True)
        elif cls.startswith("marginale"):
            d.margins.append(_ws(s.replace("<br>", " ")))
        elif "citation" in cls:
            d.flush()
            d.put("> " + PARA.sub(lambda m: f"<sup>{m[1]}</sup> ", s))
        elif cls.startswith("retrait") and cls[7:8].isdigit():
            d.item(s, int(cls[7]) - 1)
        else:
            d.para(s if PARA.match(s) or cls in ("nom", "edition") else d.text(p, bold=True))
    return d.markdown()


# ------------------------------------------------------------------------------------------------ Ticino

def _css(n: _Node) -> dict[str, str]:
    return {k.strip().lower(): v.strip() for k, _, v in (x.partition(":") for x in (n.attrs.get("style") or "").split(";"))}


def _pt(s: str) -> float:
    m = re.match(r"-?[\d.]+", s or "")
    return float(m[0]) if m else 0.0


def ti_styles(n: _Node) -> None:
    """Say with tags what the page says with inline styles: bold, italic, raised, lowered, tab."""
    for k in n.kids:
        if isinstance(k, _Node):
            if k.tag == "span":
                c = _css(k)
                up = c.get("vertical-align", "")
                if "-aw-tabstop-pos" in c or (c.get("display") == "inline-block" and not k.kids):
                    k.kids = [" "]
                elif up == "super" or _pt(up) > 0:
                    k.tag = "sup"
                elif up == "sub" or _pt(up) < 0:
                    k.tag = "sub"
                elif c.get("font-weight") == "bold":
                    k.tag = "strong"
                elif c.get("font-style") == "italic":
                    k.tag = "em"
            ti_styles(k)


DECREES = re.compile(r"^(?:decreta|ordina|risolve|adotta|convengono|conviene|approva|stabilisce|emana|decide|decretano)\b.{0,20}$", re.I)


# a margin title may end with the provision it carries out, not in bold: "**Comprensorio** (art. 2e legge)"
TI_TITLE = re.compile(r"(?:\*\*[^*]+\*\*(?:\[\^\d+\])*\s*)+(?:<br>\s*)?\((?:[^()]|\([^()]*\)|(?<=\b[a-z])\))*\)(?:\[\^\d+\])*")


def ti_markdown(raw: bytes) -> str:
    t = raw.decode("utf-8", errors="replace").replace("\ufeff", "")
    i = t.find('<div id="legge">')
    if i < 0:
        return ""
    t = t[i:]
    end = t.find("</body>")
    d, root = _Page(), _parse(t[:end] if end > 0 else t)
    ti_styles(root)
    word_notes(d, root, "_ftn")
    begun = False                       # past the title and "decreta:"
    for p in leaves(root, lambda t: False):
        if p.tag == "table":
            d.flush()
            d.table(p)
            continue
        s, strong = d.text(p), d.text(p, bold=True)
        if not s:
            continue
        c = _css(p)
        box = c.get("margin", "0").split()
        left = _pt(c.get("margin-left") or (box[3] if len(box) == 4 else box[1] if len(box) > 1 else box[0]))
        bare = re.sub(r"\[\^\d+\]|<[^>]*>", "", s).strip()
        bold = bool(bare) and not re.sub(r"\*\*.*?\*\*|\[\^\d+\]|<[^>]*>|\W", "", strong)
        centred = c.get("text-align") == "center"
        if ART.match(s) and (strong.startswith("**") or d.margins) and not centred and d.article(s):
            begun = True
        elif centred:
            named = LABEL.match(s) or rank_of(s, 0)
            if DECREES.match(bare):
                begun = True
                d.para(s)
            elif begun and d.open_label and len(bare) < 250 and not (LABEL.match(s) and rank_of(s, 0)):
                d.heading(s, 5, name=True)
            elif (begun and (bold or named) or named and rank_of(s, 0)) and re.search(r"[^\W\d_]", bare) and len(bare) < 250:
                begun = True
                roman = 4 if re.match(r"[IVX]+\b", s) else 5
                d.heading(s, rank_of(s, roman))
            else:
                d.para(s)
        elif (bold or TI_TITLE.fullmatch(strong)) and left < 30 and begun:
            d.margins.append(_ws(s.replace("<br>", " ")))
        elif d.margins and left < 30 and re.fullmatch(r"\(.*\)", bare):
            d.margins[-1] += " " + s
        elif _pt(c.get("text-indent")) < 0:
            d.item(s, 0 if left < 65 else 1 if left < 80 else 2)
        else:
            d.para(s if PARA.match(s) else strong)
    return d.markdown()


# -------------------------------------------------------------------------------------------------- Vaud

VD_AMENDED = "Historique: "
VD_RANK = {"part": 1, "book": 1, "title": 2, "chapter": 3, "section": 4, "subsection": 5}
VD_SKIP = ("akn-modifiants-container", "akn-collapsible-icon", "akn-separator", "akn-docNumber-container")


def vd_prune(n: _Node) -> None:
    """Without buttons and pop-ups (their text has become notes)."""
    n.kids = [k for k in n.kids if not (isinstance(k, _Node) and any(k.has(c) for c in VD_SKIP))]
    for k in n.kids:
        if isinstance(k, _Node):
            vd_prune(k)


def vd_markdown(raw: bytes) -> str:
    d, root = _Page(), _parse(raw.decode("utf-8", errors="replace"))
    law = root.find("akomantoso")
    if law is None:
        return ""
    vd_history(d, law)
    vd_prune(law)
    same: dict[str, str] = {}
    for box in [x for x in _all(root, "div") if x.has("akn-commentaires")]:      # the editors' notes [A], [B], ...
        for x in box.kids:
            if isinstance(x, _Node) and x.attrs.get("id"):
                text = re.sub(r"(?:<br>|\s)+", " ", d.text(x)).strip()
                first = same.setdefault(text, x.attrs["id"])       # the same note is filed once per place that has it
                if first == x.attrs["id"]:
                    d.note_text[first] = text
                for a in _all(law, "a") if first != x.attrs["id"] else []:
                    if a.attrs.get("identify") == x.attrs["id"]:
                        a.attrs["identify"] = first
        box.kids = []
    vd_walk(d, law)
    return d.markdown()


def vd_history(d: _Page, law: _Node) -> None:
    """The amendments of an article, a pop-up on the page, become a note at the mark that opens it."""
    for box in _all(law, "div"):
        if box.has("akn-modifiants-container"):
            said = []
            for r in _all(box, "tr"):
                if r.attrs.get("modnum"):
                    what = "; ".join(d.text(x) for x in _all(r, "div") if x.has("akn-modification"))
                    act = r.find("td", "akn-modification-modif")
                    said.append(re.sub(r"\s+", " ", f"{d.text(act) if act else ''} ({what})").replace("<br>", " "))
            d.note_text["mod-" + box.attrs.get("unique", "")] = VD_AMENDED + " / ".join(said)
    for x in _all(law, "span"):
        if x.has("akn-modifiant-number"):
            x.tag, x.kids = "a", []
            x.attrs["class"], x.attrs["identify"] = "akn-commentaire", "mod-" + x.attrs.get("modcontainer", "")


def vd_blocks(d: _Page, n: _Node, lead: str = "", indent: str = "") -> None:
    """The paragraphs of a paragraph or list item; lists and tables inside it are written as such."""
    for p in leaves(n, lambda t: False):
        if p.tag == "table":
            if lead:
                d.put(indent + lead.rstrip())
                lead = ""
            vd_list(d, p) if p.has("akn-list") else d.table(p)
            continue
        s = d.text(p, bold=True)
        if s:
            d.put(indent + lead + s)
            indent, lead = indent + ("  " if lead.startswith("- ") else ""), ""
    if lead.strip():
        d.put(indent + lead.rstrip())


def vd_list(d: _Page, t: _Node) -> None:
    for r in _all(t, "tr"):
        if not r.has("akn-point"):
            continue
        num, body = r.find("td", "akn-num"), r.find("td", "akn-pointContent")
        level = int(r.attrs.get("level") or 0)
        label = d.text(num).replace("*", "") if num else ""
        if body:
            vd_blocks(d, body, "- " if label in ("-", "–", "•") else f"- {label} " if label else "", "  " * level)


def vd_walk(d: _Page, n: _Node) -> None:
    for k in n.kids:
        if not isinstance(k, _Node):
            if k.strip():
                d.put(d.text(k))
            continue
        cls = k.attrs.get("class") or ""
        m = re.search(r"akn-(\w+)-container\b", cls)
        if m and (m[1] == "article" or m[1] in VD_RANK):
            num, head = k.find("td", "akn-num"), k.find("div", "akn-heading")
            subs = [d.text(x) for x in _all(k, "div") if x.has("akn-subheading")]
            label = d.text(num) if num else ""
            name = " – ".join(filter(None, [d.text(head) if head else "", *subs])).replace("*", "")
            if m[1] == "article":
                d.flush()
                d.put("###### " + _ws(f"{label} {name}".replace("<br>", " ")).replace(" [^", "[^"))
            else:
                d.heading(f"{label} {name}".replace(" [^", "[^"), VD_RANK[m[1]])
        elif k.has("akn-alinea"):
            sup = k.find("sup", "akn-sup-num")
            number = re.sub(r"<[^>]+>", "", d.text(sup)) if sup else ""
            lead = f"<sup>{number}</sup> " if number else ""
            k.kids = [x for x in k.kids if x is not sup]
            vd_blocks(d, k, lead)
        elif k.tag == "table":
            if k.has("akn-list"):
                vd_list(d, k)
            elif k.has("akn-preface-number"):
                vd_walk(d, k)
            else:
                d.table(k)
        elif k.has("akn-annexes"):
            d.above = []
            d.heading("Annexes", 1)
        elif k.has("akn-attachment"):
            a = k.find("a", "akn-annex")
            link = re.search(r"window\.open\('([^']+)'", (a.attrs.get("onclick") or "") if a else "")
            d.out.append(f"- [{d.text(a)}]({link[1]})" if link else f"- {d.text(k)}")
        elif k.has("akn-image-src"):
            d.put("[Bild]")
        elif k.tag in _BLOCKS and not _Doc.holds_block(k):
            d.put(d.text(k, bold=True))
        elif k.tag in _BLOCKS or _Doc.holds_block(k) or k.tag in ("tbody", "tr", "td"):
            vd_walk(d, k)
        else:
            d.put(d.text(k, bold=True))


READERS = {"vd": vd_markdown, "ge": ge_markdown, "ne": ne_markdown, "ti": ti_markdown}


def to_markdown(ct: str, raw: bytes) -> str:
    return READERS[ct](raw)


# "Etat au 1er janvier 2026", "(stato 1° ottobre 2026)": the state a page and its PDF both print
STATE = re.compile(r"(?:[EÉ]tat\s+au|Dernières\s+modifications\s+au|\(stato|, stato)\s*:?\s*(?:au|al)?\s*(\d{1,2})\s*(?:er|°|\s)*\s*([a-zûéù]+)\s+(\d{4})", re.I)


def state(text: str) -> tuple[str, str, str] | None:
    m = STATE.search(re.sub(r"\s+|</?\w+>|\*", " ", text)[:8000])
    return (m[1], m[2].lower(), m[3]) if m else None
