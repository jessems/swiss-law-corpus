"""Offline tests: converters, tables, and the history builder (in a throwaway repository)."""
import os
import re
import subprocess
import tempfile
import urllib.error
import unittest
import urllib.robotparser
from unittest import mock
from pathlib import Path

from swisslaw import convert, fedlex, history, jura, lexfind, lexwork, native, net, odat, past, portals, schwyz, site, sources, store, subjects, tagged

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


GENEVA = """<html><body><div class=WordSection1>
<table><tr><td><p class=TitreLoi>Loi test<br>(LT)</p></td><td><p class=NoLoi>A 1 05</p></td></tr></table>
<p class=chapitre>Chapitre I     But<sup><a href="!W!TAB.htm#FN1">(1)</a></sup></p>
<p class=article>Art. 1A<sup><a href="!W!TAB.htm#FN2">(2)</a></sup>   Objet</p>
<p class=TexteTL><sup>1</sup>&nbsp;Elle r&egrave;gle&nbsp;:</p><p class=retrait1>a)  le but;</p><p class=retrait2>1&deg; tout;</p>
<p class=sousnote>Principe</p><p class=TexteTL><sup>2</sup>&nbsp;Fin.</p>
<table><tr><td><p class=Tteteintit>RSG  Intitul&eacute;</p></td><td><p>Date d'adoption</p></td></tr>
<tr><td><p class=Ttexte><a name=FN1>1</a>. n.t. : 1</p></td><td><p>14.05.2019</p></td><td><p>01.06.2019</p></td></tr>
<tr><td><p class=Ttexte><a name=FN2>2</a>. n. : 1A</p></td><td><p>02.09.2022</p></td><td><p>01.01.2023</p></td></tr></table>
</div></body></html>""".encode("cp1252")

NEUCHATEL = """<html><body><div><p class=MsoNormal>108 </p>
<table><tr><td><p class=xDateAdoption>23 </p><p class=xDateAdoption>octobre 1998</p></td><td><p class=xNom>Accord<br>test</p>
<p class=xEdition>&Eacute;tat au<br>1<sup>er</sup> f&eacute;vrier 2003</p></td></tr></table>
<p class=xChapitre>CHAPITRE 2</p><p class=xNomChapitre>Organes</p>
<p class=xMarginale>Organisation</p><p class=xMarginaleRetrait>a) principe</p>
<p class=xNormal><a name="LVMPART_1"><b>Article premier</b></a><a href="#_ftn1" name="_ftnref1"><span>[1]</span></a>  <sup>1</sup>Le texte:</p>
<p class=xRetrait1a><i>a.</i>  un bureau;</p><p class=xNormal><sup>2</sup>Suite.</p>
<div id=ftn1><p class=MsoFootnoteText><a href="#_ftnref1" name="_ftn1">[1]</a> FO 2002</p></div></div></body></html>""".encode("cp1252")

_B, _S = 'style="font-weight:bold"', 'style="font-size:8pt; vertical-align:2pt"'
TICINO = f"""<div id="legge"><html><body><p style="text-align:center"><span {_B}>Legge test</span></p>
<p style="text-align:center">(stato 1\u00b0 ottobre 2026)</p><p style="text-align:center"><span {_B}>decreta:</span></p>
<p style="text-align:center">TITOLO I</p><p style="text-align:center"><span {_B}>Scopo</span></p>
<p style="margin:0pt 9.35pt"><span {_B}>Princi</span><span {_B}>pio</span></p>
<p style="margin:0pt 9.35pt 0pt 36pt"><span {_B}>Art. 2a</span><a href="#_ftn1"><span {_S}>[1]</span></a><span
 style="width:9pt; display:inline-block; -aw-tabstop-pos:85pt"></span><span {_S}>1</span><span>Il testo:</span></p>
<p style="margin:0pt 9pt 0pt 56.7pt; text-indent:-20.7pt"><span>a)</span><span style="-aw-tabstop-pos:8pt"></span><span>uno.</span></p>
<div id="_ftn1"><p><a href="#_ftnref1"><span>[1]</span></a><span>  BU 1.</span></p></div></body></html></div>""".encode()

VAUD = """<akomaNtoso><div class="akn-preface"><div class="akn-docTitle">LOI test</div></div>
<div class="akn-title-container"><table><tr><td class="akn-num"><div class="akn-collapsible-icon"></div>Titre I</td><td><div class="akn-heading">But</div></td></tr></table></div>
<div class="collapse show"><div class="akn-article-container"><table><tr><td class="akn-num">Art. 1</td><td><div class="akn-heading">Objet
<span class="akn-modifiant-number" modContainer="u1">[<span>5</span>]</span></div></td></tr></table>
<div class="akn-modifiants-container hide" unique="u1"><table><tr modNum="5"><td class="akn-modification-modif"><a>Modif. 5 du 16.12.1996</a></td>
<td><div class="akn-modification">Introduction Al. 2; entr\u00e9e en vigueur au 01.03.1997</div></td></tr></table></div></div>
<div class="akn-alinea"> <sup class="akn-sup-num">1</sup> <p>Le texte<sup><a class="clickable akn-commentaire" identify="c1">[A]</a></sup> :</p></div>
<table class="akn-list"><tr class="akn-point" level="0"><td class="akn-num">a.</td><td class="akn-pointContent"><p>un ;</p></td></tr>
<tr class="akn-point" level="1"><td class="akn-gap"></td><td class="akn-num">1.</td><td class="akn-pointContent"><p>deux.</p></td></tr></table></div>
<div class="akn-commentaires"><div id="c1"><p>Voir BLV 1</p></div></div>
<div class="akn-attachment"><sup>1</sup><a class="akn-annex" onclick="window.open('https://x.example/annexes/1');">Tarif</a></div></akomaNtoso>""".encode()


def _cells(*rows):
    out = ["Table (block)", "  TBody"]
    for row in rows:
        out.append("    TR")
        for c in row:
            out.append("      TD")
            for p in c if isinstance(c, list) else [c]:
                out += ["        P (block)"] + ["          " + x for x in p.split("|")]
    return "\n".join(out) + "\n"


class Portals(unittest.TestCase):
    def test_geneva(self):
        md = portals.ge_markdown(GENEVA)
        self.assertIn("# Chapitre I But[^1]\n\n###### Art. 1A[^2] Objet\n\n<sup>1</sup> Elle règle :\n\n- a) le but;\n  - 1° tout;\n\n"
                      "*Principe*\n\n<sup>2</sup> Fin.", md)
        self.assertIn("[^1]: n.t. : 1 (adopté 14.05.2019, en vigueur 01.06.2019)\n[^2]: n. : 1A", md)

    def test_neuchatel(self):
        md = portals.ne_markdown(NEUCHATEL)
        self.assertIn("23 octobre 1998\n\nAccord test\n\nÉtat au 1<sup>er</sup> février 2003\n\n# CHAPITRE 2 Organes\n\n"
                      "###### Article premier[^1] Organisation – a) principe\n\n<sup>1</sup> Le texte:\n\n- a. un bureau;\n\n"
                      "<sup>2</sup> Suite.\n\n[^1]: FO 2002", md)
        self.assertEqual(portals.state(md), portals.state("Etat au\n1er février 2003"))
        self.assertNotEqual(portals.state(md), portals.state("Etat au\n1er février 2004"))

    def test_ticino(self):
        self.assertIn("# TITOLO I Scopo\n\n###### Art. 2a[^1] Principio\n\n<sup>1</sup> Il testo:\n\n- a) uno.\n\n[^1]: BU 1.",
                      portals.ti_markdown(TICINO))

    def test_ticino_title_with_provision(self):
        """ "Comprensorio (art. 2e legge)" is the title of the article, though the bracket is not bold."""
        for t in ("**Comprensorio** (art. 2e legge)", "**Spese**[^1] (art. 81 LMU)[^89]", "**Urgenze** (art. 52 lett. e) e 63 Las)"):
            self.assertTrue(portals.TI_TITLE.fullmatch(t), t)
        for t in ("**Nota** bene (art. 2)", "(art. 2)", "**Oggetto** e scopo"):
            self.assertFalse(portals.TI_TITLE.fullmatch(t), t)

    def test_vaud(self):
        md = portals.vd_markdown(VAUD)
        self.assertIn("LOI test\n\n# Titre I But\n\n###### Art. 1 Objet[^1]\n\n<sup>1</sup> Le texte[^2] :\n\n- a. un ;\n  - 1. deux.", md)
        self.assertIn("- [Tarif](https://x.example/annexes/1)", md)
        self.assertIn("[^1]: Historique: Modif. 5 du 16.12.1996 (Introduction Al. 2; entrée en vigueur au 01.03.1997)\n[^2]: Voir BLV 1", md)

    def test_jura(self):
        md = jura.to_markdown(_cells(
            ('" "', '"Loi test "'), ('" "', '"SECTION 1 :  But "'),
            ('"Objet "', ['"Article premier  1 La loi règle"|Link (inline)|  "1)"|" ceci : "', '"a)  un; "', '"2 Fin. "']),
            ('"Droits "', '"Art. 2  Le texte. "'), ('" "', '"1. "', '"Taxe "', '"20 "'),
            ('" "', ['"1) RSJU 101 "'])))
        self.assertEqual(md, "Loi test\n\n# SECTION 1 : But\n\n###### Article premier Objet\n\n<sup>1</sup> La loi règle[^1] ceci :\n\n"
                             "- a) un;\n\n<sup>2</sup> Fin.\n\n###### Art. 2 Droits\n\nLe texte.\n\n| 1. | Taxe | 20 |\n|---|---|---|\n\n"
                             "[^1]: RSJU 101\n")
        with self.assertRaises(tagged.NotTagged):
            jura.to_markdown('Document\n  P (block)\n    "Texte non publié"\n')

    def test_another_version_is_noticed(self):
        self.assertEqual(lexwork.new_figures("du 3 mai 191021) et 1500", "du 3 mai 1910[^21] et 1500"), 0)
        self.assertEqual(lexwork.new_figures("amende de 1000 francs", "amende de 1200 francs"), 1)

    def test_vaud_notes_are_not_the_law(self):
        md = "Amende de 1200 francs[^1]\n\n[^1]: Voir BLV 922.03"
        self.assertEqual(lexwork.new_figures("1000", portals.law_only("vd", md)), 1)
        self.assertEqual(lexwork.new_figures("1000", portals.law_only("ge", md)), 2)

    def test_tables_in_another_order(self):
        cells = [f"mot{chr(97 + i % 26)}{chr(97 + i // 26)}" for i in range(120)]
        by_column, by_row = " ".join(cells[::3] + cells[1::3] + cells[2::3]), " ".join(cells)
        self.assertFalse(native.judge(by_column, by_row)[0])                    # from a PDF's tags: order may be wrong
        self.assertTrue(native.judge(by_column, by_row, portal=True)[0])        # from the publisher's page
        self.assertFalse(native.judge(by_column + " autre" * 40, by_row, portal=True)[0])

    def test_page_url(self):
        def url(ct, original):
            with mock.patch.object(lexfind, "read_tol", return_value={"dta_urls": [{"original_url": original}]}):
                return portals.page_url(ct, {"key": f"{ct}/1"})
        self.assertEqual(url("ge", "https://silgeneve.ch/legis/program/books/RSG/pdf/rsg_a1_05p01.pdf"),
                         "https://silgeneve.ch/legis/program/books/rsg/htm/rsg_a1_05p01.htm")
        self.assertEqual(url("ne", "https://rsn.ne.ch/DATA/program/books/rsne/pdf/841.110.pdf"),
                         "https://rsn.ne.ch/DATA/program/books/rsne/htm/841.110.htm")
        self.assertEqual(url("vd", "https://prestations.vd.ch/pub/blv-publication/api/actes/CONSOLIDE?id=29ac&cote=935.51"),
                         "https://prestations.vd.ch/pub/blv-publication/actes/consolide/935.51?id=29ac")
        self.assertEqual(url("ti", ""), "")


ODAT = b"""<main><aside>menu</aside><div id=law><div class=pdf-source id=source-text><h1 class=act-title>Testgesetz</h1>
<p>(vom 1. Mai 2015)<sup class=footnote-ref><a href=#seq-0-ftn-1>[1]</a></sup></p><h2>1. Teil: Allgemeines</h2><h3>A. Zweck</h3>
<div class=provision-container><div class=provision-header><span class=ph-content><span class=provision><a href=#x>\xc2\xa7 4 d.</a></span>
<span class=marginalia>Datenbank</span><span class=marginalia-sep> \xc2\xb7 </span><span class=marginalia>a. Zugriff</span></span></div>
<div class=subprovision-container><p class=subprovision><a href=#y><sup>1</sup></a></p><p>Organe sind:</p>
<p class="enum-para first-level"><span class=enum-enumerator>a.</span><span class=enum-content>folgende:</span></p>
<p class="enum-para second-level"><span class=enum-enumerator>1.</span><span class=enum-content>der Vorstand.</span></p></div></div>
<hr id=footnote-line><p class=footnote id=seq-0-ftn-1><sup><a href=#seq-0-ftn-1>[1]</a></sup><span class=footnote-content>
<a href="http://x.example">OS 70, 1</a> .</span></p></div></div><aside class=toc-sidebar>Inhalt</aside></main>"""


class Odat(unittest.TestCase):
    def test_page(self):
        self.assertEqual(odat.to_markdown(ODAT), "Testgesetz\n\n(vom 1. Mai 2015)[^1]\n\n# 1. Teil: Allgemeines\n\n## A. Zweck\n\n"
                         "###### § 4d Datenbank – a. Zugriff\n\n<sup>1</sup> Organe sind:\n\n- a. folgende:\n  - 1. der Vorstand.\n\n"
                         "[^1]: OS 70, 1.\n")

    def test_issue(self):
        """The version is the issue number in the PDF's footer; a neighbouring issue is never taken."""
        self.assertEqual(odat.issue("Text\n1. 4. 26 - 132\nmehr\n1. 4. 26 - 132\n"), "132")
        self.assertEqual(odat.issue("vom 1. 4. 26"), "")
        self.assertEqual(odat.pick(["134", "127"], "127"), "127")
        self.assertEqual(odat.pick(["134", "127"], "135"), "")
        self.assertEqual(odat.pick(["028"], "029"), "")
        self.assertEqual(odat.pick(["000"], "091"), "000")

    def test_a_missing_passage_is_not_scattered(self):
        words = [f"wort{chr(97 + i % 26)}{chr(97 + i // 26 % 26)}{chr(97 + i // 676)}" for i in range(3000)]
        md, broken = " ".join(words), list(words)
        for i in range(0, 3000, 800):
            broken[i:i + 8] = [w[:3] + "x" + w[4:] for w in words[i:i + 8]]
        self.assertTrue(native.scattered(" ".join(broken), md, 0.99))
        self.assertFalse(native.scattered(md, " ".join(words[:1000] + words[1032:]), 0.99))

    def test_words_split_around_a_margin_title(self):
        md = "Gemeinden und Transportunternehmungen vor Inkrafttreten"
        self.assertEqual(odat.mend("Gemeinden und Transportunter- 2. Verbilligung\nnehmungen vor Inkrafttreten", md),
                         "Gemeinden und Transportunternehmungen 2. Verbilligung\n vor Inkrafttreten")
        self.assertEqual(odat.mend("Haupt- und\nNebensache", md), "Haupt- und\nNebensache")


class SchwyzLayout(unittest.TestCase):
    """The converter for Schwyz's PDFs, on pages written the way pdftohtml describes them."""

    FONTS = """<fontspec id="0" size="13" family="A" color="#000"/><fontspec id="1" size="7" family="A" color="#000"/>
<fontspec id="2" size="11" family="A" color="#000"/><fontspec id="3" size="6" family="A" color="#000"/>"""

    def page(self, *pieces, height=1263, width=892):
        body = "".join(f'<text top="{t}" left="{x}" width="{w}" height="{h}" font="{f}">{s}</text>\n' for t, x, w, h, f, s in pieces)
        return f'<page number="1" position="absolute" top="0" left="0" height="{height}" width="{width}">{self.FONTS}\n{body}</page>'

    def law(self, *more):
        return self.page(
            (120, 640, 40, 15, 0, "<b>100.100</b>"),
            (150, 221, 200, 15, 0, "<b>I. Allgemeines</b>"),
            (190, 221, 22, 15, 0, "<b>§ 1 </b>"), (190, 243, 5, 9, 1, "<b>1</b>"), (190, 302, 120, 15, 0, "1. Grundsatz"),
            (206, 221, 172, 15, 0, " a) "), (206, 316, 80, 15, 0, "Zweck "),
            (230, 221, 5, 9, 1, "1"), (229, 230, 450, 15, 0, " Dieses Gesetz regelt die Aufgaben der Gemeinden und des Kan-"),
            (245, 221, 100, 15, 0, "tons. Es gilt für:"),
            (261, 221, 11, 15, 0, "a)"), (261, 242, 100, 15, 0, "die Gemeinden;"),
            (277, 221, 11, 15, 0, "b)"), (277, 242, 100, 15, 0, "die Bezirke."),
            (294, 221, 5, 9, 1, "2"), (293, 230, 300, 15, 0, " Der Regierungsrat vollzieht es."), *more,
            (900, 221, 4, 8, 3, "1"), (900, 226, 120, 13, 2, " GS 22-136."),
            (1150, 221, 90, 13, 2, "SRSZ 1.2.2019"), (1150, 660, 6, 13, 2, "1"))

    def test_article_paragraphs_items_and_notes(self):
        md = schwyz.to_markdown(self.law())
        self.assertIn("# I. Allgemeines", md)
        self.assertIn("###### § 1[^1] 1. Grundsatz – a) Zweck", md)       # the letter stands before its text
        self.assertIn("<sup>1</sup> Dieses Gesetz regelt die Aufgaben der Gemeinden und des Kantons. Es gilt für:", md)
        self.assertIn("- a) die Gemeinden;", md)
        self.assertIn("<sup>2</sup> Der Regierungsrat vollzieht es.", md)
        self.assertIn("[^1]: GS 22-136.", md)
        self.assertNotIn("SRSZ", md)
        self.assertNotIn("100.100", md)

    def test_wide_tab_does_not_lose_text(self):
        md = schwyz.to_markdown(self.law((309, 221, 707, 15, 0, "Es ist verboten. ")))       # the tab ends beside the page
        self.assertIn("Es ist verboten.", md)
        md = schwyz.to_markdown(self.law((309, -560, 300, 15, 0, "Text der Nachbarseite")))   # not on the visible page
        self.assertNotIn("Nachbarseite", md)

    def test_gone_finds_a_dropped_word(self):
        plain = "---\nnumber: 1\n---\n100.100\nDie Projektgenehmigung ist verboten. SRSZ 1.2.2019 3\n"
        self.assertEqual(schwyz.gone(plain, "Die Projekt- | genehmigung ist verboten."), [])
        self.assertEqual(schwyz.gone(plain, "Die Projektgenehmigung ist."), ["verboten"])

    def test_drawn_lines_of_a_cropped_page(self):
        svg = '<path fill="none" d="M 10 20 L 100 20 "/>'
        self.assertEqual(schwyz.strokes(svg, 111, 64)[0], [(94.0, 126.0, 261.0)])

    def test_text_that_is_cut_off_is_left_out(self):
        xml = self.page((100, 100, 40, 15, 0, "alt"), (200, 100, 40, 15, 0, "neu"))
        svg = "".join(f'<use xlink:href="#glyph-0-{i}" x="{(102 + 8 * i) / 1.5}" y="{212 / 1.5}"/>' for i in range(3))
        out = schwyz.printed(xml, 0, svg)
        self.assertIn(">neu<", out)
        self.assertNotIn(">alt<", out)


class Past(unittest.TestCase):
    VERSIONS = [("2020-01-01", "", "c"), ("2015-01-01", "2019-12-31", "b"), ("2010-01-01", "2014-12-31", "a")]

    def test_choose_the_version(self):
        self.assertEqual(past.choose(self.VERSIONS, "2015-01-01", ""), ("b", True))
        self.assertEqual(past.choose(self.VERSIONS, "2014-06-01", "2015-01-01"), ("b", True))   # the day the PDF prints
        self.assertEqual(past.choose(self.VERSIONS, "2016-03-01", ""), ("b", False))            # covers it: not sure
        self.assertEqual(past.choose(self.VERSIONS, "2009-03-01", ""), ("", False))

    def test_printed_date(self):
        self.assertEqual(past.printed_date("lu", "vom 1. Mai 1990\n(Stand 1. August\n2021)"), "2021-08-01")
        self.assertEqual(past.printed_date("fr", "(version entrée en vigueur le 01.12.2018)"), "2018-12-01")
        self.assertEqual(past.printed_date("vd", "Entrée en vigueur dès le 01.02.2025 (Actuelle)"), "2025-02-01")
        self.assertEqual(past.printed_date("lu", "vom 1. Mai 1990"), "")

    def test_lexwork_span(self):
        self.assertEqual(past.span({"version_dates_str": "Version in Kraft von: 01.09.2024 bis: 31.12.2025 (Beschlussdatum: 05.07.2023)"}),
                         ("2024-09-01", "2025-12-31"))
        self.assertEqual(past.span({"version_dates_str": "Aktuelle Version in Kraft seit: 01.01.2026 (Beschlussdatum: 12.12.2025)"}),
                         ("2026-01-01", ""))

    def test_amendment_notes_are_in_the_table(self):
        law = "§ 1\nDie Behörde entscheidet über alle Gesuche innert dreissig Tagen nach deren Eingang.\n"
        note = ("1)\n§ 1 in der Fassung von Abschn. II, Ziff. 1 des GRB vom 17. 10. 2007 (wirksam seit 3. 2. 2008; Ratschlag\nNr. 07.0135.01).\n"
                "Fassung gemäss Dekret vom 1. März 2005, in Kraft seit 1. Januar 2006 (AGS 2005 S. 434).\n")
        rule = "Aufgehoben werden alle früheren Vorschriften über die Gebühren der Behörde und ihrer Kanzlei.\n"
        self.assertEqual(lexwork.without_amendment_notes(law + note + rule, "# Änderungstabelle").split(), (law + "1) " + rule).replace("1) ", "").split())
        self.assertIn("GRB", lexwork.without_amendment_notes(law + note, "no table"))

    def test_vaud_amendment_pages(self):
        law = "Art. 1\nLe présent règlement fixe les tâches de l'autorité.\n"
        table = "Tableau des modifications (RProb)\n340.01\nmodif. en bloc le 23.02.2012 (RA/FAO 2012 65)\nev le 01.05.2012\n"
        annex = "Annexe 1\nLes émoluments sont perçus selon le barème suivant pour chaque décision rendue\n"
        self.assertEqual(lexwork.word_list(past.without_vd_table(law + table)), lexwork.word_list(law + "rprob"))
        self.assertIn("barème", past.without_vd_table(law + table + "Tableau des commentaires\nfoo\n" + annex))
        self.assertNotIn("foo", past.without_vd_table(law + table + "Tableau des commentaires\nfoo\n"))


class Net(unittest.TestCase):
    def test_robots_longest_rule_wins(self):
        def ok(rules, path):
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(["User-agent: *", *rules])
            return net.allowed(rp, "https://x.example" + path)
        rules = ["Disallow: /*.asp$", "Disallow: /", "Allow: /DATA/"]
        self.assertTrue(ok(rules, "/DATA/a.htm"))
        self.assertFalse(ok(rules, "/other"))
        self.assertFalse(ok(["Allow: /", "Disallow: /api/"], "/api/x"))
        self.assertFalse(ok(["Allow: /DATA/", "Disallow: /DATA/*.asp$"], "/DATA/x.asp"))
        self.assertTrue(ok(["Disallow:"], "/x"))

    def test_silent_host(self):
        """A host that does not answer: its rules are unknown, so nothing is asked; and it is soon left alone."""
        calls = []

        def dead(req, timeout=0):
            calls.append(req.full_url)
            raise urllib.error.URLError("timed out")
        host = "silent.example"
        with tempfile.TemporaryDirectory() as d, mock.patch.dict("os.environ", {"SWISSLAW_CACHE": d}), \
                mock.patch.dict(net.HOSTS, {host: (0, None)}), mock.patch.object(net.time, "sleep"), \
                mock.patch.object(net.urllib.request, "urlopen", dead):
            for _ in range(3):
                with self.assertRaises(net.Blocked):
                    net.get(f"https://{host}/a")
            self.assertEqual(calls, [f"https://{host}/robots.txt"] * net.DOWN_AFTER)
            self.assertFalse((net.cache_dir() / "robots" / f"{host}.txt").exists())
        net._silent.pop(host, None)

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


class Subjects(unittest.TestCase):
    TREE = {"": {"children": [1, 2]},
            "1": {"identifier": "1", "title": "STAAT - VOLK", "children": [11]}, "11": {"identifier": "11", "title": "Volk", "children": []},
            "2": {"identifier": "Band 2", "title": "Zivilrecht", "children": [21]}, "21": {"identifier": "A", "title": "ZGB", "children": [22]},
            "22": {"identifier": "I", "title": "Einführung", "children": []}}

    def test_place(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(store, "DATA", Path(d)):
            subjects.save_canton("XX", self.TREE, {5: ("11.3", "11"), 6: ("200", "22")})
            tree = subjects.load("cantons/xx")
            place = subjects.placer("cantons/xx")
        self.assertEqual(tree["acts"], {"xx/6": [1, 0]})          # only what the number does not say
        self.assertEqual(tree["chapters"][0]["title"], "Staat - volk")
        self.assertEqual([place({"key": k, "number": n}) for k, n in (("xx/5", "11.3"), ("xx/6", "200"), ("xx/7", "19"), ("xx/8", "7"))],
                         [(0, 0), (1, 0), (0, -1), (-1, -1)])

    def test_longest_id_wins(self):
        ids = subjects._index([{"id": "I", "title": "", "parts": []}, {"id": "IX", "title": "", "parts": [["IX A", ""]]}])
        self.assertEqual([subjects.by_number(ids, n)[0] for n in ("I B/1/2", "IX A/3", "IX B/1")], [0, 1, 1])


class Dashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = sources.rows()                            # reads every table: once is enough
        cls.page = site.render(cls.rows)

    def test_rows_add_up(self):
        for r in self.rows:
            self.assertEqual(r["native"] + r["read"] + r["located"] + r["pdf"], r["files"], r["label"])
            self.assertEqual(r["recovered"] + r["third"], r["read"], r["label"])
            self.assertGreaterEqual(min(r["native"], r["located"], r["pdf"]), 0, r["label"])
            self.assertTrue(0 <= r["tagged"] <= r["pdf"], r["label"])
            for k in sources.KEYS:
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

    def test_every_format_has_a_category(self):
        ok = [{"format": f} for f in ("akn", "lexwork", "portal-html", "pdf-tagged", "pdf-layout", "odat", "pdf")]
        p = sources._part(ok, {"files": 0, "how": "exact"})
        self.assertEqual([p[k] for k in ("native", "recovered", "third", "pdf")], [3, 2, 1, 1])
        self.assertLessEqual({"lexwork", "portal-html", "pdf-tagged", "pdf-layout", "odat"}, set(native.STRUCTURED))
        for name, _ in sources.CATEGORIES.values():
            self.assertIn(name, self.page)

    def test_links_to_the_texts(self):
        page = self.page
        self.assertEqual(len(set(re.findall(r'href="[^"]+/tree/laws/((?:federal|cantons/\w\w))"', page))), 27)
        for r in self.rows:
            self.assertTrue(r["examples"], r["label"])

    def test_subjects_add_up_to_the_bar(self):
        for r in self.rows:
            n = site._tally(r["acts"])
            cur = r["current"]
            self.assertEqual((n["native"], n["recovered"], n["third"], n["pdf"]),
                             (cur["native"], cur["recovered"], cur["third"], cur["pdf"] + cur["located"]), r["label"])
            if r["src"] != "fedlex":                     # new acts wait for the next full refresh; a few may
                self.assertLess(sum(a["at"][0] < 0 for a in r["acts"]), 0.05 * len(r["acts"]), r["label"])
            listed = site.act_list(r)
            for c, p, *_ in listed["acts"]:
                self.assertTrue(c < len(listed["parts"]) and (c < 0 or p < len(listed["parts"][c])), r["label"])
            self.assertIn(f'data-acts="acts/{r["label"].lower()}.json"', self.page)

    def test_native_share(self):
        self.assertEqual([sources.share(a, 1000) for a in (0, 1, 435, 999, 1000)], ["0 %", "1 %", "44 %", "99 %", "100 %"])

    def test_page_builds(self):
        page = self.page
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
