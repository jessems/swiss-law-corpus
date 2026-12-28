"""Offline tests: converters, tables, and the history builder (in a throwaway repository)."""
import os
import re
import subprocess
import tempfile
import unittest
from unittest import mock
from pathlib import Path

from swisslaw import convert, fedlex, history, lexfind, lexwork, native, net, site, sources, store, tagged

AKN = b"""<?xml version="1.0" encoding="UTF-8"?>
<akomaNtoso xmlns="http://docs.oasis-open.org/legaldocml/ns/akn/3.0"><act name="x">
<meta><identification><FRBRWork><FRBRnumber value="999.1"/>
<FRBRname xml:lang="de" value="Testgesetz vom 1. Mai 2000" shortForm="TG"/></FRBRWork></identification></meta>
<body><chapter><num>1. Kapitel</num><heading>Allgemeines</heading>
<article><num><b>Art. 1</b></num><heading>Zweck</heading>
<paragraph><num>1</num><content><p>Dieses Gesetz regelt <i>alles</i>.<authorialNote><p>AS 2000 1</p></authorialNote></p></content></paragraph>
<paragraph><num>2</num><content><blockList><listIntroduction>Es gilt:</listIntroduction>
<item><num>a.</num><p>eins;</p></item><item><num>b.</num><p>zwei.</p></item></blockList></content></paragraph>
</article></chapter></body></act></akomaNtoso>"""


class Convert(unittest.TestCase):
    def test_akn(self):
        md = convert.akn_to_markdown(AKN)
        self.assertIn("# 1. Kapitel Allgemeines", md)
        self.assertIn("###### Art. 1 Zweck", md)
        self.assertIn("<sup>1</sup> Dieses Gesetz regelt *alles*.[^1]", md)
        self.assertIn("- a. eins;", md)
        self.assertIn("[^1]: AS 2000 1", md)
        self.assertEqual(convert.akn_meta(AKN, "de"), {"title": "Testgesetz vom 1. Mai 2000", "short": "TG", "number": "999.1"})

    def test_sniff_and_tidy(self):
        self.assertEqual(convert.sniff(b"%PDF-1.7 ..."), "pdf")
        self.assertEqual(convert.sniff(AKN), "akn")
        self.assertEqual(convert.tidy("a  \n\n\n\nb\f"), "a\n\nb\n")

    def test_html(self):
        self.assertEqual(convert.html_to_text(b"<html><head><title>x</title></head><body><p>A</p><p>B<br>C</p>"
                                              b"<script>no</script></body></html>"), "A\n\nB\nC\n")


def h(s):
    return {"de": s}


TREE = {
    "document": {
        "header": h("<h2 class='header_text'>Schlagwort</h2><h1 class='title'>Testgesetz</h1>"
                    "<div class='enactment'>Vom 1. Mai 2000 (Stand 1. Juni 2001)</div>"),
        "content": {"type": "title", "html_content": h(""), "children": [
            {"type": "title", "html_content": h("<div class='title'><span class='number'>1.</span> Allgemeines</div>"), "children": [
                {"type": "article", "html_content": h("<div><span>&sect;</span> <span>2&nbsp;<strong>*</strong></span></div><div>Zweck</div>"),
                 "children": [
                    {"type": "paragraph", "html_content": h(
                        "<div class='paragraph'><span class='number'>1</span><p><span class='text_content'>Es gilt das <em>Gesetz</em>"
                        "<a class='footnote' href='#n1_c' id='n1'>[1]</a>:</span></p></div>"),
                     "children": [{"type": "enumeration", "children": [], "html_content": h(
                         f"<table class='enumeration_item'><tr><td class='number'>{x})</td><td class='left_col last'>Punkt {x};</td></tr></table>")}
                        for x in "ab"], "html_content_post": h("<div class='paragraph_post'>Ende.</div>")}]}]}]},
        "footer": h(""),
        "annex_documents": {"text": h("Anhänge"), "children": [
            {"text": h("Tarif"), "html_content": h("<li><a href='https://x.example/1'>Tarif</a></li>")}]}},
    "footnotes": h("<div><ol><li><a class='footnote' href='#n1' id='n1_c'>[1]</a> <span class='footnote_text'>SR 1</span></li></ol></div>"),
    "modification_table": []}

LISTING = """Document
  P (block):
    "Testgesetz"
  P (block):
    Span (inline):
       /BaselineShift 0.08
      "vom 1. Mai 2000"
  H1 (block):
    "1 Allgemeines"
  H6 (block):
     /TextIndent -1.1
    "Art.  1"
    "Zweck"
  P (block):
    Span (inline):
       /BaselineShift 0.075
      "1"
    " "
    "Die Zivil- und Straf"
    Span (inline)
      "-"
    "gerichte gelten"
    Link (inline):
       /BaselineShift 0.075
      "1"
      Object 5 0
    Span (inline):
       /BaselineShift 0.075
      ")"
    ":"
  P (block):
     /TextIndent -0.4
     /StartIndent 0.4
    "a)"
    "eins;"
  P (block):
     /TextIndent -0.4
     /StartIndent 0.8
    "1."
    "tief."
  Div
    Note <id1> (inline)
      P (block):
        Link (inline)
          "1)"
          Object 6 0
        "BSG 1"
  Table (block)
    TR
      TD
        P (block)
          "x"
      TD
        P (block)
          "y"
"""


class Structured(unittest.TestCase):
    def test_lexwork_tree(self):
        md = lexwork.to_markdown(TREE, "de")
        self.assertNotIn("Schlagwort", md)
        self.assertIn("# 1. Allgemeines\n\n###### § 2 \\* Zweck\n\n<sup>1</sup> Es gilt das *Gesetz*[^1]:\n\n"
                      "- a) Punkt a;\n- b) Punkt b;\n\nEnde.", md)
        self.assertIn("- [Tarif](https://x.example/1)", md)
        self.assertTrue(md.endswith("[^1]: SR 1\n"))
        self.assertEqual(lexwork.languages(TREE), ["de"])
        self.assertTrue(lexwork.same_state("Vom 1. Mai 2000 (Stand 1.\nJuni 2001)", md))
        self.assertFalse(lexwork.same_state("Vom 1. Mai 2000 (Stand 1. Juli 2001)", md))

    def test_tagged_pdf(self):
        md = tagged.to_markdown(LISTING)
        self.assertEqual(md, "Testgesetz\n\nvom 1. Mai 2000\n\n# 1 Allgemeines\n\n###### Art. 1 Zweck\n\n"
                             "<sup>1</sup> Die Zivil- und Strafgerichte gelten[^1]:\n\n- a) eins;\n  - 1. tief.\n\n"
                             "| x | y |\n|---|---|\n\n[^1]: BSG 1\n")
        with self.assertRaises(tagged.NotTagged):       # articles that are not marked as headings
            tagged.to_markdown('Document\n  P (block)\n    "Art. 4 Zweck"\n')
        md = tagged.to_markdown('Document\n  P (block)\n    "Art. 1 Zweck"\n  P (block)\n    "1Die Arti-kel der Bau-Ordnung."\n'
                                '  P (block)\n    "Art. 2 "\n  P (block)\n    "Art. 2 gilt weiter."\n', "Die Artikel der Bau-Ordnung.")
        self.assertEqual(md, "###### Art. 1 Zweck\n\n<sup>1</sup> Die Artikel der Bau-Ordnung.\n\n###### Art. 2\n\n"
                             "Art. 2 gilt weiter.\n")

    def test_a_missing_annex_is_noticed(self):
        text = " ".join(f"wort{chr(97 + i % 26)}{chr(97 + i // 26)}" for i in range(400))
        annex = "Tarif für das Frühstück Mittagessen Abendessen Betreuung Gemeinde Kinder Woche Monat " * 3
        head = "Ein Kopf auf jeder Seite des Erlasses\n"
        self.assertTrue(native.judge(head + text[:900] + "\n" + head + text[900:] + "\n" + head, text)[0])
        self.assertFalse(native.judge(text + "\n" + annex, text)[0])
        self.assertFalse(native.judge(text, text + annex)[0])
        self.assertTrue(native.judge(text + " 1200 1300 1400 1500 1600", text)[0])
        self.assertFalse(native.judge(text + " 1200 1300 1400 1500 1600", text, annexes=True)[0])

    def test_lost_article_headings(self):
        plain = "".join(f"Art. {i} Titel\nText\n" for i in range(1, 9))
        md = "".join(f"###### Art. {i} Titel\n\nText\n\n" for i in range(1, 9))
        self.assertTrue(native.judge(plain, md)[0])
        self.assertFalse(native.judge(plain, md.replace("###### ", "", 4))[0])
        with self.assertRaises(tagged.NotTagged):
            tagged.to_markdown('Document\n  H6 (block)\n    "Art. Zweck"\n')
        item = 'Document\n  H6 (block)\n    "Art. 1"\n  P (block)\n     /TextIndent -0.4\n    "a"\n    "die Tiere"\n'
        self.assertIn("- a die Tiere", tagged.to_markdown(item))

    def test_what_is_not_law_does_not_count(self):
        text = " ".join(f"wort{chr(97 + i % 26)}{chr(97 + i // 26)}" for i in range(200)) + "\nvom 15. Februar 1973"
        about = ("\nErlasstitel\n\nGesetz über die Jagd\n\nSGS-Nr.\n\n520\n" +
                 "Hinweis Links führen zum Protokoll des Landrats woselbst weitere Links auf Vorlagen stehen " * 4)
        self.assertTrue(native.judge(text + "5)" + about, text, annexes=True)[0])
        self.assertFalse(native.judge(text + about + "\nAnhang 1\nTarif", text)[0])     # law after that page: keep it all
        self.assertEqual(lexwork.lost_figures(text + "5) 19735 Franken", text), 1)
        table = "\n\n# Änderungstabelle - Nach Beschluss\n\n| Beschluss | Element |\n|---|---|\n" + "| neu | dazu |\n" * 20
        self.assertEqual(lexwork.known_share(text, text + table)[1], 0)


class Net(unittest.TestCase):
    def test_hosts(self):
        with self.assertRaises(net.Blocked):
            net._check_host("https://www.sz.ch/x")
        with self.assertRaises(net.Blocked):
            net._check_host("https://example.org/")
        net._check_host("https://www.lexfind.ch/api/fe/de/entities")


class Paths(unittest.TestCase):
    def test_federal(self):
        acts = [{"key": "cc/1999/404", "sr": "101"}, {"key": "cc/1/1", "sr": "0.101"},
                {"key": "cc/2000/1", "sr": "220"}, {"key": "cc/1911/1", "sr": "220"}, {"key": "cc/9/9", "sr": ""}]
        fedlex.assign_paths(acts)
        self.assertEqual([a["path"] for a in acts], ["federal/1/101", "federal/0.1/0.101", "federal/2/220/cc-2000-1",
                                                     "federal/2/220/cc-1911-1", "federal/_/cc-9-9"])

    def test_cantonal(self):
        acts = [{"key": "zh/1", "number": "101"}, {"key": "zh/2", "number": "131.1"}, {"key": "zh/3", "number": "131.1"}]
        lexfind.assign_paths("ZH", acts)
        self.assertEqual([a["path"] for a in acts], ["cantons/zh/101", "cantons/zh/131.1/lexfind-2",
                                                     "cantons/zh/131.1/lexfind-3"])

    def test_versions_of(self):
        rec = {"families": [[[{"id": 5, "version_active_since": "01.01.2020"}, {"id": 7, "version_active_since": "01.01.2020"},
                              {"id": 3, "version_active_since": "01.07.2019"}]]], "is_active": True}
        self.assertEqual([v["id"] for v in lexfind.versions_of(rec)], [3, 7])


class History(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        self.saved = (store.ROOT, store.DATA)
        store.ROOT, store.DATA = root, root / "data"
        b = store.BlobWriter()
        v1, v2, v3 = (b.write(store.document({"lang": "de", "version": d}, f"Text {d}")) for d in
                      ("1960-01-01", "2010-05-01", "2020-01-01"))
        b.close()
        store.write_csv(store.catalog_path("fedlex"), [
            {"key": "cc/1", "sr": "101", "in_force": "yes", "path": "federal/1/101"},
            {"key": "cc/2", "sr": "102", "in_force": "no", "no_longer_in_force": "2015-01-01", "path": "federal/1/102"}],
            fedlex.CATALOG_COLS)
        rows = [
            {"key": "cc/1", "version": "19600101", "date": "1960-01-01", "lang": "de", "state": "ok", "blob": v1, "title": "A"},
            {"key": "cc/1", "version": "20200101", "date": "2020-01-01", "lang": "de", "state": "ok", "blob": v3, "title": "A"},
            {"key": "cc/1", "version": "20300101", "date": "2030-01-01", "lang": "de", "state": "pending"},
            {"key": "cc/2", "version": "20100501", "date": "2010-05-01", "lang": "de", "state": "ok", "blob": v2, "title": "B"},
        ]
        for r in rows:
            r.setdefault("url", "u")
        store.save_versions("fedlex", rows)
        self.v2 = v2

    def tearDown(self):
        store.ROOT, store.DATA = self.saved
        self.tmp.cleanup()

    def log(self):
        return store.git("log", "--format=%ad|%s", "--date=short", "laws").decode().splitlines()

    def test_build_is_dated_deterministic_and_fast_forward(self):
        r1 = history.build(today="2026-12-26")
        self.assertEqual(self.log(), ["2020-01-01|CH SR 101: version of 2020-01-01",
                                      "2015-01-01|CH SR 102: repealed as of 2015-01-01",
                                      "2010-05-01|CH SR 102: version of 2010-05-01",
                                      "1970-01-01|CH SR 101: version of 1960-01-01",
                                      "1970-01-01|Start of the generated law history"])
        files = store.git("ls-tree", "-r", "--name-only", "laws").decode().split()
        self.assertEqual(files, ["README.md", "federal/1/101/de.md"])
        r2 = history.build(today="2026-12-26")
        self.assertEqual(r1["head"], r2["head"])
        self.assertTrue(r2["fast_forward"])
        # a version found later and dated in the past is inserted at its date: history is rewritten
        rows = store.load_versions("fedlex")
        rows.append({"key": "cc/2", "version": "20120101", "date": "2012-01-01", "lang": "de", "state": "ok",
                     "blob": self.v2, "url": "u", "title": "B"})
        store.save_versions("fedlex", rows)
        r3 = history.build(today="2026-12-26")
        self.assertFalse(r3["fast_forward"])
        self.assertIn("2012-01-01|CH SR 102: version of 2012-01-01", self.log())


class Dashboard(unittest.TestCase):
    def test_rows_add_up(self):
        for r in sources.rows():
            self.assertEqual(r["native"] + r["read"] + r["located"] + r["pdf"], r["files"], r["label"])
            self.assertGreaterEqual(min(r["native"], r["located"], r["pdf"]), 0, r["label"])
            self.assertTrue(0 <= r["tagged"] <= r["pdf"], r["label"])
            for k in ("files", "native", "read", "located", "pdf", "tagged"):
                self.assertEqual(r["current"][k] + r["past"][k], r[k], r["label"])

    def test_current_is_newest_version_of_acts_in_force(self):
        cat = [{"key": "a", "in_force": "yes"}, {"key": "b", "in_force": "no"}]
        rows = [{"key": k, "date": d, "lang": la} for k, d, la in
                (("a", "2000-01-01", "de"), ("a", "2010-01-01", "de"), ("a", "2010-01-01", "fr"),
                 ("a", "2999-01-01", "de"), ("b", "2005-01-01", "de"))]
        with mock.patch.object(store, "read_csv", return_value=cat):
            now = sources.current_ids("cantons/xx", rows)
        self.assertEqual([id(r) in now for r in rows], [False, True, True, False, False])

    def test_percent_never_rounds_up_to_100(self):
        self.assertTrue(sources.pct(99999, 100000, 1).startswith("99.9"))
        self.assertTrue(sources.pct(5, 5, 1).startswith("100"))

    def test_native_share(self):
        self.assertEqual([sources.share(a, 1000) for a in (0, 1, 435, 999, 1000)], ["0 %", "1 %", "44 %", "99 %", "100 %"])

    def test_page_builds(self):
        page = site.render()
        self.assertNotIn("{{", page)
        self.assertEqual(page.count('<li class="tile'), 27)
        flags = set(re.findall(r'src="(flags/[^"]+)"', page))
        self.assertEqual(len(flags), 27)
        for f in flags:
            self.assertTrue((store.ROOT / "site" / f).exists(), f)
        self.assertEqual(page.count('class="det"'), 27)
        self.assertEqual(page.count("LexFind PDF</a>"), 26)


if __name__ == "__main__":
    unittest.main()
