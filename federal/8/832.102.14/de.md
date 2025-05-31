---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Verordnung des EDI vom 20. November 2012 über die Datensätze für die Datenweitergabe zwischen Leistungserbringern und Versicherern"
lang: "de"
version: "2025-06-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20250601/de/xml/fedlex-data-admin-ch-eli-cc-2012-867-20250601-de-xml.xml"
format: "akn"
---

832.102.14

Verordnung des EDI<br>über die Datensätze für die Datenweitergabe zwischen <br>Leistungserbringern und Versicherern

vom 20. November 2012 (Stand am 1. Juni 2025)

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

| Bezeichnung | Variable der <br>medizinischen Statistik | Inhalt |
|---|---|---|
| Geburtsgewicht | 2.2.V04 | in Gramm |
| Hauptdiagnose | 4.2.V010 | ICD-10-GM-Kode |
| Zusatz zu Hauptdiagnose | 4.2.V020 | ICD-10-GM-Kode |
| 1. bis 49. Nebendiagnose | 4.2.V030, 4.2.V040 usw. bis 4.2.V510 | ICD-10-GM-Kode |
| Hauptbehandlung | 4.3.V010 | CHOP-Code |
| Seitigkeit der Hauptbehandlung | 4.3.V011 | 0 = beidseitig 1 = einseitig rechts 2 = einseitig links 3 = einseitig unbekannt 9 = unbekannt leer = Frage stellt sich nicht |
| Beginn der Hauptbehandlung | 4.3.V015 | Datum (mit Angabe der Stunde) |
| 1. bis 99. Nebenbehandlung | 4.3.V020, 4.3.V030 usw. bis 4.3.V1000 | CHOP-Code |
| 1. bis 99. Nebenbehandlung <br>Seitigkeit | 4.3.V021, 4.3.V031 usw. bis 4.3.V1001 | 0 = beidseitig 1 = einseitig rechts 2 = einseitig links 3 = einseitig unbekannt 9 = unbekannt leer = Frage stellt sich nicht |
| 1. bis 99. Nebenbehandlung, <br>Beginn | 4.3.V025, 4.3.V035 usw. bis 4.3.V1005 | Datum (mit Angabe <br>der Stunde) |
| Dauer der künstlichen Beatmung | 4.4.V01 | Anzahl Stunden |
| Aufnahmegewicht | 4.5.V01 | in Gramm |
| Abklärung Garant | 2.2.V06 | 0 = nein 1 = ja 9 = unbekannt |
| Begründung für stationären Aufenthalt | – | Gemäss Spalte «Nr.» in Anhang 1*a* Ziffer II der Krankenpflege-Leistungsverordnung vom 29. Sept. 1995[^4] |

### 1.3 Administrativer Datensatz

| Bezeichnung gemäss der medizinischen Statistik | Variable der medizinischen Statistik | Beschreibung |
|---|---|---|
| Geschlecht | 1.1.V01 | 1 = Mann2 = Frau |
| Geburtsdatum | 1.1.V02 | Datumsangabe |
| Alter bei Eintritt | 1.1.V03 | Exaktes Alter |
| Eintrittsdatum und -stunde | 1.2.V01 |  |
| Aufenthaltsort vor dem Eintritt | 1.2.V02 | 1 = zuhause2 = zuhause mit Spitex-Versorgung3 = Krankenheim, Pflegeheim4 = Altersheim, andere sozial-medizinische Institution5 = psychiatrische Klinik, anderer Betrieb55 = psychiatrische Abteilung/Klinik, gleicher Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, gleicher Betrieb7 = Strafvollzugsanstalt8 = andere83 = Rehabilitationsklinik, anderer Betrieb84 = Rehabilitationsabteilung/-klinik, gleicher Betrieb9 = unbekannt |
| Eintrittsart | 1.2.V03 | 1 = Notfall (Behandlung innerhalb von 12 Stunden unabdingbar)2 = angemeldet, geplant3 = Geburt (Kind in dieser Klinik geboren)4 = interner Übertritt5 = Verlegung innerhalb 24 Std.8 = andere9 = unbekannt |
| Administrativer Urlaub und Ferien | 1.3.V04 | vollendete Stunden |
| Hauptkostenstelle | 1.4.V01 | M000 = Fachgebiete (allgemein)M050 = IntensivmedizinM100 = Innere MedizinM200 = ChirurgieM300 = Gynäkologie und GeburtshilfeM400 = PädiatrieM500 = Psychiatrie und PsychotherapieM600 = OphthalmologieM700 = Oto-Rhino-LaryngologieM800 = Dermatologie und VenereologieM850 = Medizinische RadiologieM900 = GeriatrieM950 = Physikalische Medizin und RehabilitationM960 = NotfallzentrumM970 = ÄrztenotfallpraxisM990 = Anderer Tätigkeitsbereich |
| Austrittsdatum und -Stunde | 1.5.V01 |  |
| Entscheid für Austritt | 1.5.V02 | 1 = auf Initiative der behandelnden Person2 = auf Initiative des Patienten/der Patientin (gegen Ansicht der behandelnden Person)3 = auf Initiative einer Drittperson4 = interner Übertritt5 = gestorben8 = anderes9 = unbekannt |
| Aufenthalt nach Austritt | 1.5.V03 | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozial-medizinische Institution4 = psychiatrische Klinik, anderer Betrieb44 = psychiatrische Abteilung/Klinik, gleicher Betrieb5 = Rehabilitationsklinik, anderer Betrieb[tab]55 = Rehabilitationsabteilung/-klinik, gleicher Betrieb 6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, gleicher Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt0 = Todesfall |
| 1. Zwischenaustritt | 4.7.V01 | Datum (ohne Stunde) |
| 1. Wiedereintritt | 4.7.V02 | Datum (ohne Stunde) |
| 2. bis 4. Zwischenaustritt | 4.7.V11, 4.7.V21 <br>bzw. 4.7.V31 | Datum (ohne Stunde) |
| 2. bis 4. Wiedereintritt | 4.7.V12, 4.7.V22 <br>bzw. 4.7.V32 | Datum (ohne Stunde) |
| Weitere Wiedereintritte | 4.7.V41 | 0 = (default) nicht mehr als 5 Aufenthalte bzw. 4. Wiedereintritte1 = mehr als 5 Aufenthalte bzw. 4. Wiedereintritte |
| Gestationsalter | 4.8V16 | Verschlüsselt |
| Aufenthaltsort nach dem 1. Zwischenaustritt | 4.8V17 | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozialmedizinische Institution4 = psychiatrische Klinik, in einem anderen Betrieb44 = psychiatrische Abteilung/Klinik, im gleichen Betrieb5 = Rehabilitationsklinik, in einem anderen Betrieb55 = Rehabilitationsabteilung/<br>-klinik, im gleichen Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, im gleichen Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt0 = Todesfall |
| Aufenthaltsort nach dem 2. Zwischenaustritt | 4.8.V18 | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozialmedizinische Institution4 = psychiatrische Klinik, in einem anderen Betrieb44 = psychiatrische Abteilung/Klinik, im gleichen Betrieb5 = Rehabilitationsklinik, in einem anderen Betrieb55 = Rehabilitationsabteilung/<br>-klinik, im gleichen Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, im gleichen Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt0 = Todesfall |
| Aufenthaltsort nach dem 3. Zwischenaustritt | 4.8.V19 | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozialmedizinische Institution4 = psychiatrische Klinik, in einem anderen Betrieb44 = psychiatrische Abteilung/Klinik, im gleichen Betrieb5 = Rehabilitationsklinik, in einem anderen Betrieb55 = Rehabilitationsabteilung/-klinik, im gleichen Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, im gleichen Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt0 = Todesfall |
| Aufenthaltsort nach dem 4. Zwischenaustritt | 4.8.V20 | 1 = zuhause2 = Krankenheim, Pflegeheim3 = Altersheim, andere sozialmedizinische Institution 4 = psychiatrische Klinik, in einem anderen Betrieb44 = psychiatrische Abteilung/Klinik, im gleichen Betrieb5 = Rehabilitationsklinik, in einem anderen Betrieb55 = Rehabilitationsabteilung/<br>-klinik, im gleichen Betrieb6 = anderes Krankenhaus (Akutspital) oder Geburtshaus66 = Akutabteilung/-klinik, im gleichen Betrieb7 = Strafvollzugsanstalt8 = andere9 = unbekannt0 = Todesfall |
| Einweisende Instanz | 1.2.V04 | 1 = selbst, Angehörige2 = Rettungsdienst (Ambulanz, Polizei)3 = Arzt4 = nichtmedizinische/r Therapeut/in8 = andere9 = unbekannt |
| Behandlungsart | 1.3.V01 | 1 = ambulant3 = stationär9 = unbekannt |
| Klasse | 1.3.V02 | 1 = allgemein2 = halbprivat3 = privat9 = unbekannt |
| Geburtsdatum der Mutter | 2.3.V01 | Datumsangabe (Jahr und Monat) |

[^1]: SR 832.102
[^2]: SR 832.10
[^3]: SR 832.102
[^4]: SR 832.112.31
