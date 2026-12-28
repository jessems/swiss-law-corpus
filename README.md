# swiss-law-corpus

Swiss federal and cantonal law in Markdown, every version, with a git history that follows the laws:
each commit is one version of one act, dated to the day that version took effect.

* **Federal:** every act of the Systematic Compilation (SR/RS) on [Fedlex](https://www.fedlex.admin.ch),
  in force or repealed, treaties included, in every version Fedlex has consolidated (de, fr, it, and rm/en
  where published).
* **Cantonal:** every act of the 26 cantons indexed by [LexFind](https://www.lexfind.ch), in force or
  repealed, in every version LexFind holds, in each language the canton publishes.

**Dashboard: <https://jessems.github.io/swiss-law-corpus/>** shows what is committed, where each text comes
from, and how PDF-only law is handled. The same numbers as text, updated by every sync:
[COVERAGE.md](COVERAGE.md) and [SOURCES.md](SOURCES.md).

## Two branches

| Branch | What | How it changes |
|---|---|---|
| `main` | the code (`swisslaw/`), the schedule, and the tables: the act catalogs (`data/catalog/`), one row per version and language (`data/versions/`), a sync log (`data/changes/`) | ordinary commits |
| `laws` | the texts: `federal/<group>/<SR>/<lang>.md`, `cantons/<ct>/<number>/<lang>.md` | **generated**; rebuilt from the tables by `python3 -m swisslaw build` and pushed, force-pushed when history was inserted |

On the `laws` branch:

```sh
git log --format='%ad %s' --date=short -- federal/1/101/de.md     # every version of the Federal Constitution
git log --format='%ad %s' --date=short -- cantons/zh/131.1/de.md   # every version of Zurich's Municipalities Act
git checkout $(git rev-list -1 --before=2015-06-30 laws)           # all law as it stood on 30 June 2015
```

A commit that removes an act's files is its repeal, dated to the repeal. Versions that took effect
before 1970 are committed at 1970-01-01 (git cannot show older dates); the message has the real date
(`Version-Date:`). Each file starts with a YAML front matter: jurisdiction, number, title, language,
the date the version applies from, and the source file it was converted from.

## How it works

```
catalog ──> versions table ──> fetch + convert ──> git blob ──> laws branch (git fast-import, by date)
(SPARQL,    (one row per        (AKN XML -> Markdown;          (one commit per version,
 LexFind)    version × lang)     PDF -> text)                    dated to the version)
```

1. **Catalog** (`swisslaw/fedlex.py`, `swisslaw/lexfind.py`). Fedlex: about 35 SPARQL queries list every
   act, every consolidated version (`jolux:dateApplicability`) and its files. LexFind: the canton's
   systematic tree and one record per act with all its versions; between monthly full refreshes only
   the acts in the canton's *recent changes* feed are read again.
2. **Versions table.** New versions are added as `pending`; recorded ones are never refetched, so a
   recorded text never changes.
3. **Fetch and convert** (`swisslaw/convert.py`). Fedlex XML (Akoma Ntoso) becomes structured Markdown
   (headings, `<sup>` paragraph numbers, lists, tables, footnotes); PDFs (older Fedlex versions, all
   LexFind versions) become their text layer via `pdftotext`. A version is fetched once its date has
   come, never before. A PDF without a text layer (a scan) is recorded as `absent`.
4. **History** (`swisslaw/history.py`). The `laws` branch is rebuilt from the tables every time, in date
   order. The same tables always give the same commits, so a sync that only adds new versions is a
   fast-forward; a version that turns up later with an earlier date (a gap filled at the source) is
   inserted where it belongs and the later commits are rewritten. That is how the history keeps
   matching the laws' own amendment history.

## Schedule

`.github/workflows/sync.yml` runs daily. Each source has its own cadence in
[`data/schedule.json`](data/schedule.json) (Fedlex daily, each canton weekly); a run syncs the sources
that are due within a time budget, rebuilds `laws`, updates COVERAGE.md and SOURCES.md and pushes; the
dashboard (`.github/workflows/pages.yml`) is then rebuilt. A run that
stops at its budget leaves the rest `pending` for the next one. Run one source by hand:
*Actions → Sync laws → Run workflow → source `cantons/zh`*.

## Manners

All requests go through `swisslaw/net.py`: GET only, one generic User-Agent, at most one request per
second per host, robots.txt read and obeyed, retries with backoff on 429/5xx, every request logged.
Only Fedlex and LexFind are contacted; cantonal portals that ask crawlers to stay away (sz.ch) are
on a deny list.

## Use it from Python

```python
from swisslaw import corpus                       # pip install git+https://github.com/jessems/swiss-law-corpus
corpus.find("CH", "101")                          # catalog row(s)
corpus.versions("ZH", "131.1")                    # [(date, version id, languages), ...]
corpus.text("CH", "101", "de", on="2010-01-01")   # Markdown as it stood that day (needs the laws branch)
```

Command line: `python3 -m swisslaw sources | sync | build | articles | coverage | site | text CH 101 de`.
Standard library only (plus `pdftotext` from poppler for PDFs). Tests: `python3 -m unittest discover -s tests`.

## Limits

* All federal law in force comes from XML. Cantonal law and most past versions still come from PDFs. Structured
  files (XML, HTML, Word) have been located for part of them, including most cantonal law in force, but are not
  used yet: [SOURCES.md](SOURCES.md), from the hand-kept survey in `data/sources.json`.
* LexFind's copies are PDFs: the cantonal texts are the PDFs' text layer, without Markdown structure
  (many of the PDFs carry structure tags, which are not read yet),
  and a version LexFind never saw is missing. LexFind is run by the Institut du Fédéralisme with the
  cantons, but it is not the cantons' official publication.
* Fedlex publishes consolidated versions from the time its electronic collection starts; acts amended
  before that have their first version dated to the consolidation, not to each earlier amendment.
* English and Romansh federal texts are translations without legal force.

Official texts of laws are not protected by copyright in Switzerland (Art. 5 URG). The code is MIT.
