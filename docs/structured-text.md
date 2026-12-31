# Marked articles for cantonal law in force

LexFind gives every version of every cantonal act as a PDF. A PDF's text layer has the words but not the structure:
headings, articles, paragraphs and lists are just lines, and page headers and footnotes sit in the middle of the text.
This page says where the structure comes from in each canton, how we check it, and what stays text only. Live numbers are in
[SOURCES.md](../SOURCES.md) and on the [dashboard](https://jessems.github.io/swiss-law-corpus/).

## Where the structure comes from

Every file is in one of four categories, named after who marked its articles. **Official structure**: the canton
publishes them marked. **Recovered from official PDF**: we rebuilt them from the tags or the page layout of the PDF. **Third-party
structure**: an independent edition marked them. **Text only**: nobody did. The checks below compare the words, not the
structure: with the last two kinds of structure a sentence could stand under the wrong paragraph even though every word is right.

| Cantons | Source | `format` | Category | Code |
|---|---|---|---|---|
| AG AI AR BL BS FR GL LU NW OW SG SH SO TG UR VS ZG | the canton's LexWork portal (JSON tree) | `lexwork` | Official structure | `swisslaw/lexwork.py` |
| VD GE NE TI | the act's page on the canton's own portal (HTML) | `portal-html` | Official structure | `swisslaw/portals.py` |
| BE GR | structure tags inside the PDF; the portals do not answer our server | `pdf-tagged` | Recovered from official PDF | `swisslaw/tagged.py` |
| JU | structure tags inside the PDF; the canton publishes only PDFs | `pdf-tagged` | Recovered from official PDF | `swisslaw/jura.py` |
| ZH | the independent edition ODAT (HTML); the canton publishes only PDFs | `odat` | Third-party structure | `swisslaw/odat.py` |
| SZ | the page layout of the PDF; the canton publishes only PDFs | `pdf-layout` | Recovered from official PDF | `swisslaw/schwyz.py` |

Where a portal has an act only as a file, or its text fails the checks below, the tags inside the PDF are tried next.
If that fails too, the act stays text only.

### Vaud, Geneva, Neuchâtel, Ticino

LexFind's record of an act names the official file (`original_url`). The address of the official page follows from it, so
new acts and new versions need no hand-made list.

* **Vaud** (`prestations.vd.ch`). The page is a program: it asks the portal for the list of versions of the act, then for
  the HTML of one version. We make the same two requests and pick the version with LexFind's date. The HTML has Akoma
  Ntoso class names for every title, article, paragraph and list item. Editors' notes and the amendment history of each
  article become footnotes, because they are not part of the law's text. Past versions come
  the same way.
* **Geneva** (`silgeneve.ch`). One Word-made page per act, with style names such as `chapitre`, `article` and `retrait1`.
  The table of amendments at the end becomes footnotes. `robots.txt` asks for five seconds between requests.
* **Neuchâtel** (`rsn.ne.ch`). The same kind of page with other style names (`xChapitre`, `xMarginale`, `xRetrait1a`).
  `robots.txt` allows only `/DATA/`, which is where the pages are.
* **Ticino** (`m3.ti.ch`). The page has no style names. A bold line in the margin is the title of the article below it,
  a centred line is a heading.

Geneva, Neuchâtel and Ticino show only the current version, so this works for law in force and not for the past.

### Schwyz

`sz.ch` asks crawlers to stay away, and we do. The PDFs come from LexFind. Two thirds carry no tags, but all follow one house
style, so `swisslaw/schwyz.py` reads the layout: bold "§ 12" at the margin with the title behind a tab, small raised figures
for paragraphs and note marks, bold and italic lines for chapters and sections, smaller type for the notes at the end. Tables
with drawn lines are read cell by cell from those lines. A file that does not follow the style stays text only.

Besides the word check, no more than five different words of the PDF may be nowhere in the result (`schwyz.gone`; in 1,757 of 1,792
files it is none).

**Checked by eye.** A language model compared images of 288 random pages, in four rounds, with our text of the same page.
Some texts had been damaged on purpose, to see whether it notices: it found 45 of the 46 faults. Each round led to
corrections, so later pages were better than earlier ones. In the last round, 62 of 67 undamaged pages had no serious
fault, and 52 had none at all. The five others: two fee tables with rows torn apart or amounts missing, two pages with wrong
headings, one list run together. The missing amounts and the headings were corrected afterwards; no further round was run.

**Known limits.** Tables without drawn lines can have cells or rows merged or split; the words are there, the grid is not
reliable. Lines of an enumeration without letters can run together. In two versions of 611.210 the letters of a list are drawn, not written, and
appear as "-". Typing faults of the PDFs' text layer ("Il." for "II.") are kept.

### Jura

Jura's files are Word documents set as a table with two columns, and the PDF keeps that table as tags: the title of an
article is in the left cell, its text in the right cell, and a section heading has a row of its own. We read the rows in
order. We do not use fonts or positions. An "Art. 47" that jumps ahead of the numbering is another law being
quoted, and does not become a heading.

### Zurich

The canton publishes PDFs only. [ODAT](https://www.odat.ch) (Forma Legis) is an independent edition of the same acts, as
HTML in which every heading, article, margin title, paragraph, list item, table and footnote is marked. It is offered
for general use under CC BY 4.0, which asks for credit: each file names the source and the licence in its front matter.
ODAT is not official and does not say how the structure was made, so it is a category of its own.

* **Version.** Zurich prints the number of the issue in the footer of every PDF ("1. 4. 26 - 132"), and ODAT files its
  versions under the same number. We take exactly that issue. If ODAT does not have it, the plain text stays; a
  neighbouring issue is never used.
* **Split words.** Zurich prints article titles in the margin, and a PDF's text layer runs them into the lines beside
  them: "Transportunter- 2. Verbilligung / nehmungen". For the comparison only, two halves are put together again when they
  stand close to each other and make a word of the structured text.
* **Load.** One request per act, at most one per second, and one for the list of acts at most once in six days.

## Checks before a text is accepted

Every structured text is compared with the text layer of LexFind's PDF of the same version (`judge` in
`swisslaw/native.py`):

1. **Nothing lost.** At most 24 words of the PDF may be in passages that are missing from the structured text, and at most
   8 when the portal lists annexes as separate files. More than two missing article headings also refuse it. On the
   portals, a table read in another order does not count as lost if its words are there.
   A long Zurich act passes with more lost words than that if they are clearly leftovers of split words: at most 1.5 % of
   the text, 98.5 % of words known, and never two neighbouring stretches of eight words missing. A missing passage would be
   one contiguous stretch.
2. **Nothing added.** At least 97 % of its words must be in the PDF.
3. **Same version.** On LexWork the dates must agree. On the four other portals the state printed in both ("Etat au …",
   "Dernières modifications au …", "stato …") must not differ, and the page may bring at most 2 figures
   above 100 that the PDF does not have: amounts and rates are what an amendment changes first.
   In Vaud only the law's own text counts, since the editors' notes cite laws that the PDF does not print.

A copy of a page that fails is fetched once more, as it may be out of date. Every attempt is recorded in
`data/native/cantons/<ct>.csv` with its result, the number of lost words and the share of known words. A new version of
an act is tried at the next sync; `python3 -m swisslaw native --source cantons/<ct> --again` repeats the refused ones.

When this was built we also checked, beyond the automatic checks:

* that the readers drop no text of the page itself (all cached pages of the four portals);
* that every article printed at the start of a line in the PDF has a heading in the new text: of 114,336
  articles, 75 have none. 49 of these are articles of other laws quoted in the text, mostly in Jura's tax orders; 9 are
  articles in three Neuchâtel acts whose page sets them as a table, a quotation or plain text (the words are there);
  17 are in Zurich, some of them quotations, some articles that ODAT has inside a table;
* a reading of samples from each canton.

## Past law

`swisslaw/past.py` does the same for earlier versions and repealed acts, from the three sources that keep old versions:
LexWork, Vaud and ODAT. It is run by hand; the nightly sync does not need it, because a version that was structured while
in force stays so.

**Finding the version.** LexWork gives each version's first and last day, Vaud its first day, ODAT its issue number. We take
the version that starts on LexFind's date, or on the date the PDF prints. If a version only covers the date, both texts must
print the same state. Many portals start later than LexFind: what is older exists as a PDF only.

**Old amendment lists.** Older PDFs tell the act's amendments in another form than the portal, and the word check took that
for missing text:

* Basel-Stadt and Aargau print footnotes ("§ 1 in der Fassung von … vom … (wirksam seit …)"), the portal a table. When the
  portal's text has that table, such notes do not count.
* Vaud's PDFs end with pages "Tableau des modifications" and "Tableau des commentaires", the portal has notes. The words of
  the first table do not count, and the editors' comments are left out unless an annex follows them.

Anything else on those pages still counts, so a missing provision or annex refuses the text. Results are in
`data/past/cantons/<ct>.csv`; `python3 -m swisslaw past --source cantons/<ct> --again` repeats the refused ones.

**Checked beyond that**, on samples of about 130 accepted texts in each of several cantons: the date printed in the PDF and
in the LexWork text is the same in every one that prints it, and texts that seemed closer to a neighbouring version differed
only in the wording of amendment tables or in words split at line ends.

## Law in force: result on 29 December 2026

| Canton | In force | Articles marked | from the portal | from the PDF | Text only: source lacks text or wording differs | Text only: no page or tree | Text only: tags fail or absent | Text only: not checked yet, or other version |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Zurich | 945 | 923 (98 %) | 921 (ODAT) | 2 | 15 | – | – | 7 (other issue) |
| Vaud | 904 | 808 (89 %) | 808 | – | 93 | 3 | – | – |
| Geneva | 860 | 858 (99 %) | 853 | 5 | 2 | – | – | – |
| Neuchâtel | 823 | 817 (99 %) | 817 | – | – | – | – | 6 |
| Ticino | 623 | 621 (99 %) | 621 | – | 2 | – | – | – |
| Jura | 855 | 842 (98 %) | – | 842 | – | – | 13 | – |
| Bern | 1,424 | 1,281 (90 %) | – | 1281 | – | – | 143 | – |
| Graubünden | 1,257 | 1,205 (96 %) | – | 1205 | – | – | 52 | – |

The *text only* columns give the reason. *Source lacks text* is mostly an annex that exists only as a
separate PDF: the page is fine, but we would lose the annex, so we keep the complete plain text.
The files not checked yet are six Neuchâtel acts whose saved page did not fit; the portal did not answer when we
asked again, so they are retried at every sync. The other LexWork cantons are in [SOURCES.md](../SOURCES.md).

## What is still open

* **Schwyz**: tables without drawn lines, see above.
* **Refused files**: take the articles from the portal and the missing annex from the PDF.
* **Past versions** elsewhere: the Internet Archive holds part of them for Geneva, Neuchâtel, Ticino, Jura and Bern, and
  Fedlex has Word files for many federal ones.

## Adding a source

Write a function that turns the source into the corpus' Markdown (see `portals.to_markdown`), register the host and its
allowed paths in `net.HOSTS`, and call it from `native.upgrade`. Do not add a way around the checks. Then try it on
a few acts with `python3 -m swisslaw native --source cantons/<ct> --limit 20` and read the texts.
