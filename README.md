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

## What the texts look like

Each file's front matter has a `format`. It says who marked the headings, articles, paragraphs and footnotes:

| Category | `format` | Who marked the articles |
|---|---|---|
| **Official structure** | `akn`, `lexwork`, `portal-html` | the Confederation or the canton, in the file it publishes |
| **Recovered from official PDF** | `pdf-tagged`, `pdf-layout` | we did, from the tags or the page layout of the official PDF |
| **Third-party structure** | `odat` | an independent edition; its words were checked against the official PDF |
| **Text only** | `pdf` | nobody: the words of the PDF |

## Two branches

| Branch | What | How it changes |
|---|---|---|
| `main` | the code (`swisslaw/`), the schedule, and the tables: the act catalogs (`data/catalog/`), one row per version and language (`data/versions/`), the chapters of each collection (`data/subjects/`), a sync log (`data/changes/`) | ordinary commits |
| `laws` | the texts: `federal/<group>/<SR>/<lang>.md`, `cantons/<ct>/<number>/<lang>.md` | **generated**; rebuilt from the tables by `python3 -m swisslaw build` and pushed, force-pushed when history was inserted |

On the `laws` branch:

```sh
git log --format='%ad %s' --date=short -- federal/1/101/cc-1999-404/de.md     # every version of the Federal Constitution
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
2. **Versions table.** New versions are added as `pending`; recorded ones are not refetched. A recorded
   text changes in one case only: when plain PDF text gives way to a text of the same version with its articles marked (step 4).
3. **Fetch and convert** (`swisslaw/convert.py`). Fedlex XML (Akoma Ntoso) becomes structured Markdown
   (headings, `<sup>` paragraph numbers, lists, tables, footnotes); PDFs (older Fedlex versions, all
   LexFind versions) become their text layer via `pdftotext`. A version is fetched once its date has
   come, never before. A PDF without a text layer (a scan) is recorded as `absent`.
4. **Structure for cantonal law in force** (`swisslaw/native.py`). For the 17 cantons whose LexWork portal we can
   reach, the portal's own document tree replaces the PDF text (`format: "lexwork"`, `swisslaw/lexwork.py`). For
   Vaud, Geneva, Neuchâtel and Ticino it is the act's page on the canton's own portal (`format: "portal-html"`,
   `swisslaw/portals.py`). For Zurich, which publishes PDFs only, it is the independent edition
   [ODAT](https://www.odat.ch) (`format: "odat"`, `swisslaw/odat.py`). For Bern, Graubünden, Jura and acts a portal only has as a file, the structure tags
   inside the PDF are read (`format: "pdf-tagged"`, `swisslaw/tagged.py`, `swisslaw/jura.py`). For Schwyz it is the page layout of the PDF
   (`format: "pdf-layout"`, `swisslaw/schwyz.py`). Either way the marked-up text must be the same version and hold
   the words of the PDF; if a passage or an annex is missing, the plain text stays (`format: "pdf"`). Every attempt and its
   result is recorded in `data/native/`. By hand: `python3 -m swisslaw native --source cantons/zg`.
   How each canton was solved, and what stays plain: [docs/structured-text.md](docs/structured-text.md).
5. **Structure for cantonal past law** (`swisslaw/past.py`). The same exchange and the same word check for earlier
   versions and repealed acts, from LexWork, Vaud's portal, ODAT and, for Schwyz, the PDF itself. A version is taken only when it starts on LexFind's date
   or the date printed in the PDF, or when both texts print the same state. Results are in `data/past/`. This step is run by
   hand: `python3 -m swisslaw past --source cantons/zg`.
6. **History** (`swisslaw/history.py`). The `laws` branch is rebuilt from the tables every time, in date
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
Only Fedlex, LexFind, 17 cantonal LexWork portals, the portals of Vaud, Geneva, Neuchâtel and Ticino, and
odat.ch are contacted (all but Fedlex and LexFind only for texts with their articles marked). Geneva asks for five seconds between requests and gets them;
cantonal portals that ask crawlers to stay away (sz.ch) are on a deny list.

## Snapshots

`laws` is rebuilt, so its commit IDs change whenever a past text is added or improved. To cite or pin a state, use a tag
`laws-<date>` ([list](https://github.com/jessems/swiss-law-corpus/tags)); tags are never moved.

## Use it from Python

```python
from swisslaw import corpus                       # pip install git+https://github.com/jessems/swiss-law-corpus
corpus.find("CH", "101")                          # catalog row(s)
corpus.versions("ZH", "131.1")                    # [(date, version id, languages), ...]
corpus.text("CH", "101", "de", on="2010-01-01")   # Markdown as it stood that day (needs the laws branch)
```

Command line: `python3 -m swisslaw sources | sync | native | past | build | articles | coverage | site | text CH 101 de`.
Standard library only (plus `pdftotext` from poppler for PDFs). Tests: `python3 -m unittest discover -s tests`.

## Limits

* All federal law in force has official structure, and most law in force of all 26 cantons has its articles marked.
  Most past versions are text only: the PDFs' text layer, without Markdown structure. For some of them a version with
  official structure is available but not imported yet: [SOURCES.md](SOURCES.md), from the hand-kept survey in `data/sources.json`.
* The list of cantonal versions comes from LexFind, so a version LexFind never saw is missing. LexFind is run by the Institut du Fédéralisme with the
  cantons, but it is not the cantons' official publication.
* Fedlex publishes consolidated versions from the time its electronic collection starts; acts amended
  before that have their first version dated to the consolidation, not to each earlier amendment.
* English and Romansh federal texts are translations without legal force.

Official texts of laws are not protected by copyright in Switzerland (Art. 5 URG). The code is MIT.
The marked-up texts of Zurich's law (`format: "odat"`) are taken from [ODAT](https://www.odat.ch), © Forma Legis,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) where protection exists; we converted them to Markdown. Keep this credit when you
reuse them.
