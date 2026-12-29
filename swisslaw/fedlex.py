"""Federal law: every consolidated version of every act in the Systematic Compilation (SR / RS).

Source: Fedlex, the Federal Chancellery's publication platform. The catalog comes from its public
SPARQL endpoint (https://fedlex.data.admin.ch/sparqlendpoint), the texts from its file store:

* an act is a `jolux:ConsolidationAbstract` (key: its ELI, e.g. cc/1999/404 for the Constitution);
* each consolidated version is a `jolux:Consolidation` with `jolux:dateApplicability` (the date
  that version applies from) and, per language, files in XML (Akoma Ntoso, recent versions), PDF
  (all versions) and others. We take the XML where there is one, else the PDF.

Repealed acts keep their versions; `jolux:dateNoLongerInForce` on the act is the date its file is
removed in the `laws` branch.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import os
import re
import urllib.parse
from collections import defaultdict
from pathlib import Path

from . import convert, net, store

SOURCE = "fedlex"
EP = "https://fedlex.data.admin.ch/sparqlendpoint"
ELI = "https://fedlex.data.admin.ch/eli/"
PFX = "PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>\n"
LANG = {"DEU": "de", "FRA": "fr", "ITA": "it", "ROH": "rm", "ENG": "en"}
FMT = {"XML": "akn", "PDF": "pdf"}
SHARDS = [f'FILTER(STRENDS(STR(?abs), "{d}"))' for d in "0123456789"] + ['FILTER(!REGEX(STR(?abs), "[0-9]$"))']
CATALOG_COLS = ["key", "sr", "in_force", "date_document", "no_longer_in_force", "title_de", "title_fr", "title_it",
                "short_de", "short_fr", "short_it", "path"]


def sparql(query: str) -> list[dict]:
    body = net.get(EP + "?" + urllib.parse.urlencode({"query": PFX + query}), accept="text/csv", timeout=600)
    if body is None:
        raise RuntimeError("SPARQL request failed")
    return list(csv.DictReader(io.StringIO(body.decode("utf-8"))))


def sharded(query: str) -> list[dict]:
    rows = []
    for f in SHARDS:
        rows += sparql(query.replace("#SHARD", f))
    return rows


def key_of(abs_uri: str) -> str:
    return abs_uri[len(ELI):] if abs_uri.startswith(ELI) else abs_uri


def subject_titles() -> list[dict]:
    """The chapters of the Classified Compilation and their parts: notation n, label l, language g."""
    return sparql("""PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
SELECT ?n ?l (LANG(?l) AS ?g) WHERE { ?t skos:notation ?n ; skos:prefLabel ?l .
FILTER(STRSTARTS(STR(?t), "https://fedlex.data.admin.ch/vocabulary/legal-taxonomy/"))
FILTER(REGEX(STR(?n), "^(0[.])?[0-9]{1,2}$")) FILTER(LANG(?l) IN ("de", "en")) } ORDER BY ?n""")


# ------------------------------------------------------------------------------------------- catalog

def fetch_catalog() -> tuple[list[dict], list[dict]]:
    """(acts, files) from SPARQL: about 35 requests."""
    acts = sharded("""SELECT ?abs ?sr ?esr ?status ?dd ?dn WHERE {
  ?abs a jolux:ConsolidationAbstract .
  OPTIONAL { ?abs jolux:historicalLegalId ?sr }
  OPTIONAL { ?abs jolux:isRealizedBy ?e0 . ?e0 jolux:historicalLegalId ?esr }
  OPTIONAL { ?abs jolux:inForceStatus ?status }
  OPTIONAL { ?abs jolux:dateDocument ?dd }
  OPTIONAL { ?abs jolux:dateNoLongerInForce ?dn } #SHARD }""")
    titles = sharded("""SELECT ?abs ?lang ?title ?short WHERE {
  ?abs a jolux:ConsolidationAbstract ; jolux:isRealizedBy ?e . ?e jolux:language ?lang ; jolux:title ?title .
  OPTIONAL { ?e jolux:titleShort ?short } #SHARD }""")
    files = sharded("""SELECT ?abs ?cons ?appl ?lang ?fmt ?file WHERE {
  ?cons a jolux:Consolidation ; jolux:isMemberOf ?abs ; jolux:dateApplicability ?appl ; jolux:isRealizedBy ?e .
  ?e jolux:language ?lang ; jolux:isEmbodiedBy ?m . ?m jolux:format ?fmt ; jolux:isExemplifiedBy ?file .
  FILTER(?fmt IN (<http://publications.europa.eu/resource/authority/file-type/XML>,
                  <http://publications.europa.eu/resource/authority/file-type/PDF>)) #SHARD }""")
    by = {}
    for r in acts:
        k = key_of(r["abs"])
        a = by.setdefault(k, {"key": k, "sr": "", "in_force": "", "date_document": "", "no_longer_in_force": ""})
        sr = (r.get("sr") or "").strip() or (r.get("esr") or "").strip()
        if sr and (not a["sr"] or sr < a["sr"]):
            a["sr"] = sr
        if r.get("status"):
            a["in_force"] = "yes" if r["status"].endswith("enforcement-status/0") else "no"
        if r.get("dd") and (not a["date_document"] or r["dd"] < a["date_document"]):
            a["date_document"] = r["dd"]
        if r.get("dn") and r["dn"] > a["no_longer_in_force"]:
            a["no_longer_in_force"] = r["dn"]
    for r in titles:
        a = by.get(key_of(r["abs"]))
        lg = LANG.get((r.get("lang") or "")[-3:])
        if a is None or lg not in ("de", "fr", "it"):
            continue
        t = " ".join((r.get("title") or "").split())
        s = " ".join((r.get("short") or "").split())
        if not a.get(f"title_{lg}") or (s and not a.get(f"short_{lg}")):
            a[f"title_{lg}"], a[f"short_{lg}"] = t, s
    assign_paths(list(by.values()))
    return sorted(by.values(), key=lambda a: a["key"]), files


def sr_group(sr: str) -> str:
    if sr.startswith("0.") and len(sr) > 2:
        return "0." + sr[2]
    return sr[:1] if sr[:1].isdigit() else "_"


def slug(key: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", key).strip("-")


def assign_paths(acts: list[dict]) -> None:
    """federal/<group>/<sr>/<lang>.md; several acts with one SR (an old act and its successor)
    each get a subfolder named after their ELI; acts without SR go to federal/_/<eli>/."""
    count = defaultdict(int)
    for a in acts:
        count[a["sr"]] += 1
    for a in acts:
        sr = re.sub(r"[^A-Za-z0-9._-]+", "_", a["sr"])
        if not sr:
            a["path"] = f"federal/_/{slug(a['key'])}"
        elif count[a["sr"]] > 1:
            a["path"] = f"federal/{sr_group(sr)}/{sr}/{slug(a['key'])}"
        else:
            a["path"] = f"federal/{sr_group(sr)}/{sr}"


def file_rank(url: str) -> tuple:
    m = re.search(r"-(\d+)\.(xml|pdf)$", url)
    return ("pdf-a" in url, int(m.group(1)) if m else 0, url)


def version_rows(files: list[dict]) -> list[dict]:
    """One row per (act, version, language): the XML if there is one, else the best PDF."""
    best: dict[tuple, dict] = {}
    for r in files:
        lg = LANG.get((r.get("lang") or "")[-3:])
        fmt = FMT.get((r.get("fmt") or "").rsplit("/", 1)[-1])
        if not lg or not fmt:
            continue
        key = key_of(r["abs"])
        version = r["cons"].rsplit("/", 1)[-1]
        k = (key, version, lg)
        cand = {"key": key, "version": version, "date": r["appl"][:10], "lang": lg, "url": r["file"], "format": fmt}
        cur = best.get(k)
        if cur is None or (fmt == "akn", file_rank(r["file"])) > (cur["format"] == "akn", file_rank(cur["url"])):
            best[k] = cand
    return list(best.values())


def update_catalog() -> dict:
    acts, files = fetch_catalog()
    if len(acts) < 10000:
        raise RuntimeError(f"implausibly small federal catalog ({len(acts)} acts); not saved")
    store.write_csv(store.catalog_path(SOURCE), acts, CATALOG_COLS)
    old = {(r["key"], r["version"], r["lang"]): r for r in store.load_versions(SOURCE)}
    new_rows, added = [], 0
    for r in version_rows(files):
        o = old.pop((r["key"], r["version"], r["lang"]), None)
        if o is None:
            r.update(state="pending")
            added += 1
            new_rows.append(r)
        else:
            new_rows.append(o)          # recorded versions are kept as fetched
    # versions that disappeared from the catalog are kept (the text existed); they are rare
    new_rows += old.values()
    store.save_versions(SOURCE, new_rows)
    return {"acts": len(acts), "versions": len(new_rows), "new_versions": added}


# --------------------------------------------------------------------------------------------- fetch

def seed_path(url: str) -> Path | None:
    """A copy of the file in a local mirror of the Fedlex file store (SWISSLAW_FEDLEX_SEED points at the
    directory that holds `filestore/`), so files downloaded earlier are not requested again."""
    seed = os.environ.get("SWISSLAW_FEDLEX_SEED")
    if not seed:
        return None
    p = Path(seed) / urllib.parse.urlparse(url).path.lstrip("/")
    return p if p.exists() else None


def fetch_one(row: dict, act: dict, blobs: store.BlobWriter) -> None:
    import hashlib
    p = seed_path(row["url"])
    data = p.read_bytes() if p else net.get(row["url"])
    row["fetched"] = dt.date.today().isoformat()
    if data is None:
        row["state"] = "failed"
        return
    kind = convert.sniff(data)
    meta = {"title": act.get(f"title_{row['lang']}") or act.get("title_de", ""),
            "short": act.get(f"short_{row['lang']}", "")}
    try:
        if kind == "akn":
            m = convert.akn_meta(data, row["lang"])
            meta.update({k: v for k, v in m.items() if v and k in ("title", "short")})
            body = convert.akn_to_markdown(data)
        elif kind == "pdf":
            body = convert.pdf_to_text(data)
        else:
            row["state"] = "failed"
            return
    except Exception:  # noqa: BLE001 - a broken file is recorded, not fatal
        row["state"] = "failed"
        return
    if not body.strip():
        row["state"] = "failed"
        return
    doc = store.document({
        "jurisdiction": "CH", "sr": act.get("sr", ""), "eli": ELI + row["key"],
        "title": meta["title"], "short": meta["short"], "lang": row["lang"],
        "version": row["date"], "source": row["url"], "format": kind}, body)
    row.update(state="ok", format=kind, title=meta["title"], blob=blobs.write(doc),
               sha256=hashlib.sha256(data).hexdigest())


def catalog_by_key() -> dict[str, dict]:
    return {a["key"]: a for a in store.read_csv(store.catalog_path(SOURCE))}
