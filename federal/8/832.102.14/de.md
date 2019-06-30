---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Verordnung des EDI vom 20. November 2012 über die Datensätze für die Datenweitergabe zwischen Leistungserbringern und Versicherern"
lang: "de"
version: "2019-07-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20190701/de/pdf-a/fedlex-data-admin-ch-eli-cc-2012-867-20190701-de-pdf-a.pdf"
format: "pdf"
---

832.102.14
Verordnung des EDI
über die Datensätze für die Datenweitergabe zwischen
Leistungserbringern und Versicherern
vom 20. November 2012 (Stand am 1. Juli 2019)

Das Eidgenössische Departement des Innern (EDI),
gestützt auf Artikel 59a Absatz 1 der Verordnung vom 27. Juni 19951
über die Krankenversicherung (KVV),
verordnet:

Art. 1
Die Struktur der Datensätze nach Artikel 59a Absatz 1 KVV ist im Anhang festgelegt.
Art. 2
Diese Verordnung tritt am 1. Januar 2013 in Kraft.

AS 2012 7159
1
SR 832.102

1

832.102.14

Kranken- und Unfallversicherung

Anhang2
(Art. 1)

Gesamtschweizerisch einheitliche Struktur der Datensätze
1
1.1

Allgemeines
Abkürzungen und Definitionen

CHOP

Schweizerische Operationsklassifikation

GM

German Modification

Medizinische Statistik Medizinische Statistik der Krankenhäuser nach Ziffer 62 des
Anhangs der Verordnung vom 30. Juni 19933 über die
Durchführung von statistischen Erhebungen des Bundes
ICD-10

1.2

Internationale statistische Klassifikation der Krankheiten und
verwandter Gesundheitsprobleme

Medizinischer Datensatz

Bezeichnung

Variable der
medizinischen Statistik

Inhalt

Geburtsgewicht
Hauptdiagnose
Zusatz zu Hauptdiagnose
1. bis 49. Nebendiagnose

in Gramm
ICD-10-GM-Kode
ICD-10-GM-Kode
ICD-10-GM-Kode

Hauptbehandlung
Seitigkeit der Hauptbehandlung

2.2.V04
4.2.V010
4.2.V020
4.2.V030, 4.2.V040 usw.
bis 4.2.V510
4.3.V010
4.3.V011

Beginn der Hauptbehandlung

4.3.V015

1. bis 99. Nebenbehandlung
1. bis 99. Nebenbehandlung
Seitigkeit

4.3.V020, 4.3.V030 usw.
bis 4.3.V1000
4.3.V021, 4.3.V031 usw.
bis 4.3.V1001

1. bis 99. Nebenbehandlung,

4.3.V025, 4.3.V035 usw.

2

3

2

CHOP-Code
0 = beidseitig
1 = einseitig rechts
2 = einseitig links
3 = einseitig unbekannt
9 = unbekannt
leer = Frage stellt sich nicht
Datum (mit Angabe der
Stunde)
CHOP-Code
0 = beidseitig
1 = einseitig rechts
2 = einseitig links
3 = einseitig unbekannt
9 = unbekannt
leer = Frage stellt sich nicht
Datum (mit Angabe

Bereinigt gemäss Ziff. I der V des EDI vom 25. Okt. 2017 (AS 2017 6341), gemäss
Beilage der V des EDI vom 30. Nov. 2018 (AS 2018 5085) und Ziff. III der V vom 6. Juni 2019, in Kraft seit 1. Juli 2019 (AS 2019 1931).
SR 431.012.1

832.102.14

Datensätze für die Datenweitergabe zwischen
Leistungserbringern und Versicherern. V des EDI

Bezeichnung

Variable der
medizinischen Statistik

Inhalt

Beginn
Dauer der künstlichen Beatmung
Aufnahmegewicht
Abklärung Garant

bis 4.3.V1005
4.4.V01
4.5.V01
2.2.V06

der Stunde)
Anzahl Stunden
in Gramm
0 = nein
1 = ja
9 = unbekannt
1-994

Begründung für stationären Aufenthalt –

1.3

Administrativer Datensatz

Bezeichnung

Variable der medizini- Beschreibung
schen Statistik

Geschlecht

1.1.V01

Geburtsdatum
Alter bei Eintritt
Eintrittsdatum und -stunde
Aufenthaltsort vor dem Eintritt

1.1.V02
1.1.V03
1.2.V01
1.2.V02

Eintrittsart

1.2.V03

Administrativer Urlaub und Ferien 1.3.V04
Hauptkostenstelle
1.4.V01

4

1 = Mann
2 = Frau
Datumsangabe
Exaktes Alter
1 = zuhause
2 = zuhause mit Spitex-Versorgung
3 = Krankenheim, Pflegeheim
4 = Altersheim, andere sozialmedizinische Institution
5 = psychiatrische Klinik
6 = anderes Krankenhaus (Akutspital)
oder Geburtshaus
8 = andere
9 = unbekannt
1 = Notfall (Behandlung innerhalb von
12 Stunden unabdingbar)
2 = angemeldet, geplant
3 = Geburt (Kind in dieser Klinik
geboren)
4 = interner Übertritt
5 = Verlegung innerhalb 24 Std.
8 = andere
9 = unbekannt
vollendete Stunden
M000 = Fachgebiete (allgemein)
M050 = Intensivmedizin
M100 = Innere Medizin
M200 = Chirurgie
M300 = Gynäkologie und Geburtshilfe
M400 = Pädiatrie
M500 = Psychiatrie und Psychotherapie
M600 = Ophthalmologie
M700 = Oto-Rhino-Laryngologie

Gemäss Anhang 1a KLV Ziff. II. Kriterien zugunsten einer stationären Durchführung
(SR 832.112.31).

3

832.102.14

Bezeichnung

Kranken- und Unfallversicherung

Variable der medizini- Beschreibung
schen Statistik

M800 = Dermatologie und Venereologie
M850 = Medizinische Radiologie
M900 = Geriatrie
M950 = Physikalische Medizin und
Rehabilitation
M960 = Notfallzentrum
M970 = Ärztenotfallpraxis
M990 = Anderer Tätigkeitsbereich
Austrittsdatum und -stunde
Entscheid für Austritt

Aufenthalt nach Austritt

1. Zwischenaustritt
1. Wiedereintritt
2. bis 4. Zwischenaustritt
2. bis 4. Wiedereintritt
Weitere Wiedereintritte

Einweisende Instanz

Behandlungsart
Klasse

4

1.5.V01
1.5.V02

1 = auf Initiative der behandelnden
Person
2 = auf Initiative des Patienten/der
Patientin (gegen Ansicht der behandelnden Person)
3 = auf Initiative einer Drittperson
4 = interner Übertritt
5 = gestorben
8 = anderes
9 = unbekannt
1.5.V03
1 = zuhause
2 = Krankenheim, Pflegeheim
3 = Altersheim, andere sozialmedizinische Institution
4 = psychiatrische Klinik
5 = Rehabilitationsklinik
6 = anderes Krankenhaus (Akutspital)
oder Geburtshaus
8 = andere
9 = unbekannt
0 = Todesfall
4.7.V01
Datum (ohne Stunde)
4.7.V02
Datum (ohne Stunde)
4.7.V11, 4.7.V21 Datum (ohne Stunde)
bzw. 4.7.V31
4.7.V12, 4.7.V22 Datum (ohne Stunde)
bzw. 4.7.V32
4.7.V41
0 = (default) nicht mehr als 5 Aufenthalte bzw. 4. Wiedereintritte
1 = mehr als 5 Aufenthalte bzw.
4. Wiedereintritte
1.2.V04
1 = selbst, Angehörige
2 = Rettungsdienst (Ambulanz, Polizei)
3 = Arzt
4 = nichtmedizinische/r Therapeut/in
8 = andere
9 = unbekannt
1.3.V01
1 = ambulant
3 = stationär
9 = unbekannt
1.3.V02
1 = allgemein
2 = halbprivat

832.102.14

Datensätze für die Datenweitergabe zwischen
Leistungserbringern und Versicherern. V des EDI

Bezeichnung

Geburtsdatum der Mutter

Variable der medizini- Beschreibung
schen Statistik

2.3.V01

3 = privat
9 = unbekannt
Datumsangabe (Jahr und Monat)

5

832.102.14

6

Kranken- und Unfallversicherung
