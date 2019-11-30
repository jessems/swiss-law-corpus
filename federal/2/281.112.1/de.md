---
jurisdiction: "CH"
sr: "281.112.1"
eli: "https://fedlex.data.admin.ch/eli/cc/2011/101"
title: "Verordnung des EJPD vom 9. Februar 2011 über die elektronische Übermittlung im Betreibungswesen"
lang: "de"
version: "2019-12-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2011/101/20191201/de/pdf-a/fedlex-data-admin-ch-eli-cc-2011-101-20191201-de-pdf-a.pdf"
format: "pdf"
---

Verordnung des EJPD
über die elektronische Übermittlung
im Betreibungswesen1

281.112.1

vom 9. Februar 2011 (Stand am 1. Dezember 2019)

Das Eidgenössische Justiz- und Polizeidepartement (EJPD),
gestützt auf Artikel 14 Absätze 1 und 2 der Verordnung vom 18. Juni 20102
über die elektronische Übermittlung im Rahmen von Zivil- und Strafprozessen
sowie von Schuldbetreibungs- und Konkursverfahren,
verordnet:

1. Abschnitt: Allgemeine Bestimmungen
Art. 13

Gegenstand

Diese Verordnung regelt die technischen und organisatorischen Vorgaben und das
Datenformat, nach denen natürliche Personen, juristische Personen des privaten und
des öffentlichen Rechts sowie Betreibungsämter in einer geschlossenen Benutzergruppe (eSchKG-Verbund) Betreibungsdaten austauschen.
Art. 2

Verbundteilnehmerinnen und -teilnehmer und deren Verzeichnis

1 Als Verbundteilnehmerinnen und -teilnehmer werden natürliche und juristische

Personen sowie Betreibungs- und Konkursämter bezeichnet, die im Teilnehmerverzeichnis der Zustellplattform und in den Tabellen des eSchKG-Verbundes erscheinen.4
2 Die Dienststelle für Oberaufsicht SchKG (Oberaufsicht SchKG) gemäss Artikel 1

der Verordnung vom 22. November 20065 betreffend die Oberaufsicht über Schuldbetreibung und Konkurs veröffentlicht die Tabellen des eSchKG-Verbundes auf
www.eschkg.ch.

AS 2011 643
1
Fassung gemäss Ziff. I der V des EJPD vom 23. Okt. 2019, in Kraft seit 1. Dez. 2019
(AS 2019 3455).
2
SR 272.1
3
Fassung gemäss Ziff. I der V des EJPD vom 23. Okt. 2019, in Kraft seit 1. Dez. 2019
(AS 2019 3455).
4
Fassung gemäss Ziff. I der V des EJPD vom 7. Nov. 2017, in Kraft seit 1. Jan. 2018
(AS 2017 7327).
5
SR 281.11

1

281.112.1

Ordentliches Verfahren bei Schuldbetreibung und Konkurs

2. Abschnitt: Technische Bestimmungen
Art. 3

Zustellplattform

1 Für die Datenübermittlung im eSchKG-Verbund wird die sichere Datenaustausch-

plattform SEDEX (secure data exchange) des Bundesamtes für Statistik eingesetzt.
2 Für

den Anschluss an SEDEX stellt die Oberaufsicht SchKG kostenlos einen
Software-Adapter auf www.eschkg.ch zur Verfügung, der die Integration mit der
Teilnehmersoftware erleichtert. Wer auf den Adapter verzichtet, ist verpflichtet, die
Anbindung so zu realisieren, dass dadurch weder der laufende Betrieb noch die
Sicherheit des eSchKG-Verbundes beeinträchtigt werden.

3 Erfolgt

die Datenübermittlung zwischen Behörden innerhalb eines geschützten
Netzes (Intranet), so sorgen die Verbundteilnehmerinnen und -teilnehmer dafür, dass
Personendaten in geeigneter Weise vor anderen Benutzerinnen und Benutzern des
Intranet geschützt sind und jeder Datenaustausch quittiert und protokolliert wird.

4 …6

Art. 4

Elektronische Signatur

1 Die im eSchKG-Verbund zu verwendende elektronische Signatur basiert auf einem

Zertifikat des Betreibers der Public-Key-Infrastruktur des Bundes.
2 Die Zertifikate werden als Organisationszertifikate in Form von Soft-Zertifikaten

ausgestellt. Sie enthalten den Namen der Verbundteilnehmerinnen und -teilnehmer,
deren Adresse, Informationen über den Herausgeber, die Gültigkeit des Zertifikates,
seine Seriennummer und weitere technische Informationen.
Art. 5

eSchKG-Standard

1 Der eSchKG-Standard regelt den elektronischen Austausch von Geschäftsdaten im

schweizerischen Schuldbetreibungs- und Konkurswesen auf drei Ebenen:
a.

Datenformat: Struktur und Semantik von Daten;

b.

Verhalten: vom eSchKG-Standard vorgegebene Aktionen, Reaktionen und
Optionen der Verbundteilnehmerinnen und -teilnehmer;

c.

Datenübermittlung: Grundlagen zur technischen Einbindung in den
eSchKG-Verbund.

2 Der verbindliche eSchKG-Standard setzt sich zusammen aus:

a.

6
7

2

dem XML-Schema für eSchKG, Version 2.2.01 vom Oktober 20197;

Aufgehoben durch Ziff. I der V des EJPD vom 23. Okt. 2019, mit Wirkung seit
1. Dez. 2019 (AS 2019 3455).
Das XML-Schema kann im Internet auf den Seiten des Bundesamts für Justiz unter
www.eschkg.ch kostenlos abgerufen werden.

Elektronische Übermittlung im Betreibungswesen. V des EJPD

b.

281.112.1

den technischen und organisatorischen Vorschriften für den elektronischen
Datenaustausch im Betreibungswesen, Version 2.2.01 vom Oktober 20198.9

3 …10

Art. 5a11

Eingaben von ausserhalb des eSchKG-Verbundes

1 An ein Betreibungsamt gerichtete elektronische Eingaben von natürlichen Perso-

nen oder von juristischen Personen des privaten und des öffentlichen Rechts, die
keine Rolle im eSchKG-Verbund wahrnehmen, sind über die EasyGov-Plattform
des Staatssekretariats für Wirtschaft (SECO)12 oder über eine Plattform eines Kantons einzureichen.
2 Die

jeweilige Plattform übermittelt die Eingaben dem Betreibungsamt via
eSchKG-Verbund.

3. Abschnitt:13 Lieferung statistischer Daten
Art. 6

Allgemeine statistische Daten

1 Die Betreibungsämter übermitteln dem Bundesamt für Justiz oder einer von ihm

beauftragten Stelle auf deren elektronische Anfrage hin:
a.

die Zahl der nach dem eSchKG-Standard eingereichten Betreibungsbegehren;

b.

die Zahl der nach dem eSchKG-Standard eingereichten Begehren um einen
Auszug aus dem Betreibungsregister;

c.

die statistischen Daten nach dem Blue Book, Kapitel 9.

2 Die elektronische Anfrage bezeichnet die betreffende Periode und die zu liefernden

Daten.
3 Die Daten sind innert 10 Tagen elektronisch zu übermitteln.

8
9
10

11
12
13

Die technischen und organisatorischen Vorschriften können im Internet auf den Seiten
des Bundesamts für Justiz unter www.eschkg.ch kostenlos abgerufen werden.
Fassung gemäss Ziff. I der V des EJPD vom 23. Okt. 2019, in Kraft seit 1. Dez. 2019
(AS 2019 3455).
Eingefügt durch Ziff. I der V des EJPD vom 2. Juli 2013 (AS 2013 2391). Aufgehoben
durch Ziff. I der V des EJPD vom 23. Okt. 2019, mit Wirkung seit 1. Dez. 2019
(AS 2019 3455).
Eingefügt durch Ziff. I der V des EJPD vom 23. Okt. 2019, in Kraft seit 1. Dez. 2019
(AS 2019 3455).
www.easygov.swiss
Fassung gemäss Ziff. I der V vom 7. Nov. 2017, in Kraft seit 1. Jan. 2018
(AS 2017 7327).

3

281.112.1
Art. 6a

Ordentliches Verfahren bei Schuldbetreibung und Konkurs

Gebührenerhebung

1 Als Grundlage für die Erhebung der mit der Nutzung des eSchKG-Verbundes

zusammenhängenden Gebühren bereiten die Betreibungsämter die statistischen
Daten bis spätestens am 5. Dezember des betreffenden Jahres auf.
2 Die elektronische Anfrage erfolgt am ersten Werktag nach dem 5. Dezember.

4. Abschnitt: Teilnahme am eSchKG-Verbund
Art. 7

Beitritt

1 Sämtliche Betreibungs- und Konkursämter sind verpflichtet, dem eSchKG-Ver-

bund beizutreten.
2 Natürliche und juristische Personen können beantragen, dem eSchKG-Verbund

beizutreten. Für den Antrag ist das entsprechende Formular auf www.eschkg.ch zu
verwenden.14
Art. 815

Ausschluss

Natürliche und juristische Personen, die gegen die in dieser Verordnung aufgestellten Pflichten verstossen oder bei der Bezahlung der mit der Nutzung des eSchKGVerbundes zusammenhängenden Gebühren oder Auslagen in Verzug sind, können
vom Bundesamt für Justiz aus dem eSchKG-Verbund ausgeschlossen werden.

5. Abschnitt: Schlussbestimmungen
Art. 916

Übergangsbestimmungen zur Änderung vom 23. Oktober 2019

1 Die Betreibungsämter passen ihre Software bis zum 30. September 2020 an den

verbindlichen eSchKG-Standard gemäss Artikel 5 Absatz 2 an.
2 Sie sind bis zum 31. Dezember 2022 weiterhin verpflichtet, von natürlichen und

von juristischen Personen, die vor dem 30. September 2020 in den eSchKG-Verbund
aufgenommen wurden, Eingaben gemäss eSchKG-Standard 2.1.01 zu verarbeiten
und zu beantworten. Der eSchKG-Standard 2.1.01 setzt sich zusammen aus:
a.

14
15
16
17

4

dem XML-Schema für eSchKG, Version 2.1.01 vom August 201517;

Fassung gemäss Ziff. I der V des EJPD vom 7. Nov. 2017, in Kraft seit 1. Jan. 2018
(AS 2017 7327).
Fassung gemäss Ziff. I der V des EJPD vom 7. Nov. 2017, in Kraft seit 1. Jan. 2018
(AS 2017 7327).
Fassung gemäss Ziff. I der V des EJPD vom 23. Okt. 2019, in Kraft seit 1. Dez. 2019
(AS 2019 3455).
Das XML-Schema kann im Internet auf den Seiten des Bundesamts für Justiz unter
www.eschkg.ch kostenlos abgerufen werden.

Elektronische Übermittlung im Betreibungswesen. V des EJPD

b.

281.112.1

dem Blue Book (Technical Specification eSchKG 2.1.01) vom September
2017, inkl. Appendix (XML Reference eSchKG 2.1.01 vom Sept. 2017)18.

Art. 9a19
Art. 9b20
Art. 10

Inkrafttreten

Diese Verordnung tritt am 1. März 2011 in Kraft.

18
19

20

Das Blue Book (inkl. Appendix) kann im Internet auf den Seiten des Bundesamts für
Justiz unter www.eschkg.ch kostenlos abgerufen werden.
Eingefügt durch Ziff. I der V des EJPD vom 2. Juli 2013 (AS 2013 2391). Aufgehoben
durch Ziff. I der V des EJPD vom 23. Okt. 2019, mit Wirkung seit 1. Dez. 2019
(AS 2019 3455).
Eingefügt durch Ziff. I der V des EJPD vom 6. Nov. 2015 (AS 2015 4489). Aufgehoben
durch Ziff. I der V des EJPD vom 23. Okt. 2019, mit Wirkung seit 1. Dez. 2019
(AS 2019 3455).

5

281.112.1

6

Ordentliches Verfahren bei Schuldbetreibung und Konkurs
