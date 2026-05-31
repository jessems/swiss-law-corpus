---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Verordnung des EDI vom 20. November 2012 über die Datensätze für die Datenweitergabe zwischen Leistungserbringern und Versicherern"
lang: "de"
version: "2026-06-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20260601/de/xml/fedlex-data-admin-ch-eli-cc-2012-867-20260601-de-xml.xml"
format: "akn"
---

832.102.14

Verordnung des EDI<br>über die Datensätze für die Datenweitergabe zwischen <br>Leistungserbringern und Versicherern

vom 20. November 2012 (Stand am 1. Juni 2026)

Das Eidgenössische Departement des Innern (EDI),

gestützt auf Artikel 59*a* Absatz 1 der Verordnung vom 27. Juni 1995[^1] <br>über die Krankenversicherung (KVV),

verordnet:

###### Art. 1

Die Struktur der Datensätze nach Artikel 59*a* Absatz 1 KVV ist im Anhang festgelegt.

###### Art. 2

Diese Verordnung tritt am 1. Januar 2013 in Kraft.

Anhang

(Art. 1)

# Gesamtschweizerisch einheitliche Struktur der Datensätze

## 1 Allgemeines

### 1.1 Abkürzungen und Definitionen

- CHOP Schweizerische Operationsklassifikation
- GM German Modification
- SpiGes Erhebung der Daten der Leistungserbringer nach Artikel 59*a* des Bundesgesetzes vom 18. März 1994[^2] über die Krankenversicherung und Artikel 30 der Verordnung vom 27. Juni 1995[^3] über die Krankenversicherung im Bereich der Gesundheitsversorgung bei einem Spitalaufenthalt
- ICD-10 Internationale statistische Klassifikation der Krankheiten und verwandter Gesundheitsprobleme

### 1.2 Medizinischer Datensatz

| Bezeichnung nach SpiGes | Variable nach SpiGes | Beschreibung |
|---|---|---|
| Geburtsgewicht | geburtsgewicht | in Gramm |
| Diagnose Rang der Diagnose | diagnose_kode diagnose_id | ICD-10-GM-Kode Nummer der Diagnose, wobei Rang 1 die Hauptdiagnose kennzeichnet |
| Behandlungskode Behandlungs-ID | behandlung_chop behandlung_id | CHOP-Code Fortlaufende Nummer der Behandlung |
| Seitigkeit der Behandlung | behandlung_seitigkeit | 0 = beidseitig1 = einseitig rechts2 = einseitig links3 = einseitig unbekannt9 = unbekannt leer = Frage stellt sich nicht |
| Beginn der Behandlung | behandlung_beginn | Datum (mit Angabe der Stunde) |
| Dauer der künstlichen Beatmung | beatmung | Anzahl Stunden |
| Aufnahmegewicht | aufnahmegewicht | in Gramm |
| Angeborene Fehlbildungen | missbildungen | 0 = nein1 = ja9 = unbekannt |
| Begründung für stationären Aufenthalt | – | Gemäss Spalte «Nr.» in Anhang 1*a* Ziffer II der Krankenpflege-Leistungsverordnung vom 29. Sept. 1995[^4] |
| Arzneimittel-ID | medi_id | Identifikator zur Unterscheidung der Arzneimittel |
| ATC-Kode des Arzneimittels | medi_atc | ATC-Kode (*Anatomical Therapeutic Chemical*) der hochteuren Arzneimittel gemäss den Vorgaben der SwissDRG AG |
| Zusatzangaben | medi_zusatz | Zusatzangaben zu hochteuren Arzneimitteln gemäss den Vorgaben der SwissDRG AG |
| Verabreichungsart | medi_verabreichungsart | Verabreichungsart hochteurer Arzneimittel gemäss Vorgaben der SwissDRG AG |
| Dosis | medi_dosis | Zahl (der Masseinheit) für hochteure Arzneimittel gemäss den Vorgaben der SwissDRG AG |
| Masseinheit | medi_einheit | Masseinheit für hochteure Arzneimittel gemäss Vorgaben der SwissDRG AG |

### 1.3 Administrativer Datensatz

| Bezeichnung nach SpiGes | Variable nach SpiGes | Beschreibung |
|---|---|---|
| Geschlecht | geschlecht | 1 = männlich2 = weiblich |
| Geburtsdatum | geburtsdatum | Datumsangabe |
| Alter bei Eintritt | alter | Exaktes Alter |
| Alter in Tagen für unter Einjährige | alter_U1 | Alter bei Eintritt in Tagen |
| Eintrittsdatum und -stunde | eintrittsdatum |  |
| Aufenthaltsort vor dem Eintritt | eintritt_aufenthalt | 1 = zuhause2 = zuhause mit SPITEX Versorgung3 = Krankenheim, Pflegeheim4 = Altersheim, andere sozial-medizinische Institution5 = psychiatrische Klinik, anderer Betrieb55 = psychiatrische Abteilung/<br>Klinik, gleicher Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, gleicher Betrieb7 = Strafvollzugsanstalt8 = andere83 = Rehabilitationsklinik, anderer Betrieb84 = Rehabilitations-abteilung/-klinik, gleicher Betrieb9 = unbekannt |
| Eintrittsart | eintrittsart | 1 = Notfall (Behandlung innerhalb von 12 Stunden unabdingbar)2 = angemeldet, geplant3 = Geburt (Kind in diesem stationären Aufenthalt und in dieser Klinik geboren)4 = interner Übertritt5 = Verlegung innerhalb 24 Std.6 = Rückverlegung7= Repatriierung 8 = andere9 = unbekannt |
| Administrativer Urlaub <br>und Ferien | admin_urlaub | vollendete Stunden |
| medizinische Hauptleistungsstelle | hauptleistungsstelle | M000 = Fachgebiete (allgemein)M050 = IntensivmedizinM100 = Innere MedizinM200 = ChirurgieM300 = Gynäkologie und GeburtshilfeM400 = PädiatrieM500 = Psychiatrie und PsychotherapieM600 = OphthalmologieM700 = Oto-Rhino-LaryngologieM800 = Dermatologie und VenereologieM850 = Medizinische RadiologieM900 = GeriatrieM950 = Physikalische Medizin und RehabilitationM960 = NotfallzentrumM970 = ÄrztenotfallpraxisM990 = anderer Tätigkeitsbereich |
| Austrittsdatum und -stunde | austrittsdatum |  |
| Entscheid für Austritt | austrittsentscheid | 1 = auf Initiative der behandelnden Person2 = auf Initiative des Patienten/der Patientin (gegen Ansicht der behandelnden Person)3 = auf Initiative einer Drittperson4 = interner Übertritt5 = gestorben8 = anderes9 = unbekannt |
| Aufenthalt nach Austritt | austritt_aufenthalt | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozial-medizinische Institution4 = psychiatrische Klinik, anderer Betrieb44 = psychiatrische Abteilung/Klinik, gleicher Betrieb5 = Rehabilitationsklinik, anderer Betrieb55 = Rehabilitationsabteilung/-klinik, gleicher Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, gleicher Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt0 = Todesfall |
| Beginn der Episode | episode_beginn | Datum (ohne Stunde), nur für Zwischenaustritte/Wiedereintritte (episode_art = 2) |
| Ende der Episode | episode_ende | Datum (ohne Stunde), nur für Zwischenaustritte/Wiedereintritte (episode_art = 2) |
| Aufenthaltsort nach dem Zwischenaustritt | wiedereintritt_<br>aufenhalt | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozial-medizinische Institution4 = psychiatrische Klinik, in einem anderen Betrieb44 = psychiatrische Abteilung/Klinik, im gleichen Betrieb5 = Rehabilitationsklinik, in einem anderen Betrieb55 = Rehabilitationsabteilung/-klinik, im gleichen Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, im gleichen Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt |
| Gestationsalter nach Menstruation | gestationsalter1 | Gestationsalter der Mutter nach Menstruation |
| Gestationsalter nach Ultraschall | gestationsalter2 | Gestationsalter der Mutter nach Ultraschall |
| Einweisende Instanz | einw_instanz | 1 = selbst, Angehörige2 = Rettungsdienst (Ambulanz, Polizei)3 = Arzt/Ärztin4 = nichtmedizinische/r Therapeut/in5 = sozialmedizinischer Dienst6 = Justizbehörden8 = andere9 = unbekannt |
| Liegeklasse | liegeklasse | 1 = allgemein2 = halbprivat3 = privat9 = unbekannt |

[^1]: SR 832.102
[^2]: SR 832.10
[^3]: SR 832.102
[^4]: SR 832.112.31
