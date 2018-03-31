---
jurisdiction: "CH"
sr: "816.111"
eli: "https://fedlex.data.admin.ch/eli/cc/2017/205"
title: "Verordnung des EDI vom 22. März 2017 über das elektronische Patientendossier (EPDV-EDI)"
short: "EPDV-EDI"
lang: "de"
version: "2018-04-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2017/205/20180401/de/pdf-a/fedlex-data-admin-ch-eli-cc-2017-205-20180401-de-pdf-a.pdf"
format: "pdf"
---

Verordnung des EDI
über das elektronische Patientendossier

816.111

(EPDV-EDI)
vom 22. März 2017 (Stand am 1. April 2018)

Das Eidgenössische Departement des Innern (EDI),
gestützt auf die Artikel 5 Absatz 2, 10 Absätze 3–5, 11, 12 Absatz 4, 18, 19, 22
Absatz 2, 28 Absatz 5, 30 Absätze 2 und 3, 31 Absätze 2 und 3 sowie 41 Absatz 2
der Verordnung vom 22. März 20171 über das elektronische Patientendossier
(EPDV),
verordnet:

Art. 1

Patientenidentifikationsnummer

Der Aufbau der Patientenidentifikationsnummer und die Berechnung der Prüfziffer
nach Artikel 5 Absatz 2 EPDV sind in Anhang 1 festgelegt.
Art. 2

Technische und organisatorische Zertifizierungsvoraussetzungen
für Gemeinschaften und Stammgemeinschaften

1 Die

technischen und organisatorischen Zertifizierungsvoraussetzungen für Gemeinschaften und Stammgemeinschaften nach Artikel 30 Absatz 2 EPDV sind in
Anhang 2 festgelegt.

2 Das Bundesamt für Gesundheit (BAG) kann die technischen und organisatorischen

Zertifizierungsvoraussetzungen für Gemeinschaften und Stammgemeinschaften dem
Stand der Technik anpassen.
Art. 3

Metadaten

1 Die Metadaten nach Artikel 10 Absatz 3 Buchstabe a EPDV sind in Anhang 3

festgelegt.

2 Das BAG kann die Metadaten dem Stand der Technik anpassen.

Art. 4

Austauschformate

1 Die Austauschformate nach Artikel 10 Absatz 3 Buchstabe b EPDV sind in An-

hang 4 festgelegt.

2 Das BAG kann die Austauschformate dem Stand der Technik anpassen.

AS 2017 2225
1
SR 816.11

1

816.111
Art. 5

Gesundheit

Integrationsprofile

1 Anhang 5 legt in Anwendung von Artikel 10 Absatz 3 Buchstaben c und d EPDV

fest:

a.

die Integrationsprofile;

b.

die nationalen Anpassungen der Integrationsprofile;

c.

die nationalen Integrationsprofile.

2 Das BAG kann die Anforderungen nach Absatz 1 dem Stand der Technik anpas-

sen.

Art. 6

Evaluation und Forschung

1 Anhang 6 enthält die nach Artikel 22 Absatz 2 EPDV durch Gemeinschaften und

Stammgemeinschaften zu liefernden Daten und die einzuhaltenden Fristen.

2 Das BAG kann die Daten nach Absatz 1 dem Stand der Technik anpassen.

Art. 7

Mindestanforderungen an das Personal

Die Mindestanforderungen an die Qualifikation des Personals nach Artikel 28 Absatz 5 EPDV, das Zertifizierungen durchführt, sind in Anhang 7 festgelegt.
Art. 8

Technische und organisatorische Zertifizierungsvoraussetzungen
für Herausgeber von Identifikationsmitteln

1 Die technischen und organisatorischen Zertifizierungsvoraussetzungen für Heraus-

geber von Identifikationsmitteln nach Artikel 31 Absatz 2 EPDV sind in Anhang 8
festgelegt.

2 Das BAG kann die technischen und organisatorischen Zertifizierungsvorausset-

zungen für Herausgeber von Identifikationsmitteln dem Stand der Technik anpassen.
Art. 9

Inkrafttreten

Diese Verordnung tritt am 15. April 2017 in Kraft.

2

816.111

Elektronisches Patientendossier. V des EDI

Anhang 1
(Art. 1)

Patientenidentifikationsnummer
1

Aufbau der Patientenidentifikationsnummer

1.1

Die Patientenidentifikationsnummer besteht aus:
1.1.1 einem zweistelligen Ländercode;
1.1.2 einer fünfstelligen Nummer für die Bezeichnung des registrierten
Teilnehmers «Bundesamt für Gesundheit»;
1.1.3 einer einstelligen Nummer für die Bezeichnung des Anwendungsbereichs «Elektronisches Patientendossier»;
1.1.4 einer neunstelligen Nummer für die Identifikation der Patientin oder
des Patienten;
1.1.5 einer einstelligen Prüfziffer.

Stelle

N1 N2 N3 N4 N5 N6 N7

N8

N9 N10 N11 N12 N13 N14 N15 N16 N17

N18

Bezeichnung

Länder- Teilnehmernummer
code

EPD

Identifikationsnummer

Prüfziffer

Wert

7

1

6

1

3

3

7

6

I1

I2

I3

I4

I5

I6

I7

I8

I9

P

2

Berechnung der Prüfziffer

2.1

Die Prüfziffer ist die letzte Ziffer (N18) der Patientenidentifikationsnummer.
Sie wird wie folgt berechnet:
2.1.1 In einem ersten Schritt werden die Ziffern von rechts nach links, beginnend mit der vorletzten (Nn-1), abwechselnd mit 3 und 1 multipliziert;
2.1.2 In einem zweiten Schritt werden die Produkte aus 2.1.1 addiert:
Zwischensumme = (3·Nn-1) + (1·Nn-2) + (3·Nn-3) …;
2.1.3 In einem dritten Schritt wird die Zwischensumme so ergänzt, dass
die Gesamtsumme dem nächsthöheren Vielfachen der Zahl 10 entspricht: Die ergänzende Zahl ist die Prüfziffer xn.

2.2

Ist die Zwischensumme ein Vielfaches von 10, so ist die Prüfziffer 0.

3

816.111

Gesundheit

3

Illustration des Prinzips

Position

N1

N2

N3

N4

N5

N6

N7

N8

N9

N10

N11

N12

N13

N14

N15

N16

N17

Nummer ohne Prüfziffer

7

6

1

3

3

7

6

1

1

2

3

4

5

6

7

8

9

N18

Schritt 1:

x

x

x

x

x

x

x

x

x

x

x

x

x

x

x

x

x

Multiplikation mit den
Faktoren

3

1

3

1

3

1

3

1

3

1

3

1

3

1

3

1

3

Schritt 2:

=

=

=

=

=

=

=

=

=

=

=

=

=

=

=

=

=

Addition der Produkte zur
Summe aller Produkte

21

6

3

3

9

7

18

1

3

2

9

4

15

6

21

8

27

= 163

5

6

7

8

9

7

Schritt 3: Subtraktion der Summe aller Produkte vom nächst höheren Vielfachen von Zehn (170) = Prüfziffer (7)
Nummer mit Prüfziffer

4

7

6

1

3

3

7

6

1

1

2

3

4

Elektronisches Patientendossier. V des EDI

816.111
Anhang 2
(Art. 2)

Technische und organisatorische Zertifizierungsvoraussetzungen
für Gemeinschaften und Stammgemeinschaften2

2

Dieser Text wird in der AS nicht publiziert. Er kann beim BAG,
Schwarzenburgstrasse 157, 3003 Bern bezogen oder im Internet unter
www.ehealth.admin.ch abgerufen werden

5

816.111

Patientendossier

Anhang 3
(Art. 3)

Metadaten3

3

6

Dieser Text wird in der AS nicht publiziert. Er kann beim BAG, Schwarzenburgstrasse 157, 3003 Bern bezogen oder im Internet unter www.ehealth.admin.ch > abgerufen werden. Auf eine Übersetzung in die Amtssprachen wird verzichtet.

Elektronisches Patientendossier. V des EDI

816.111
Anhang 4
(Art. 4)

Austauschformate4

4

Dieser Text wird in der AS nicht publiziert. Er kann beim BAG, Schwarzenburgstrasse 157, 3003 Bern bezogen oder im Internet unter www.ehealth.admin.ch abgerufen
werden.

7

816.111

Patientendossier

Anhang 5
(Art. 5)

Integrationsprofile5
1

IHE6 Integrationsprofile

Integrationsprofil

Technisches Dokument

Transaktionen

Nationale Anpassungen

ATNA

IHE IT Infrastructure
Authenticate Node
Technical Framework, [ITI-19]
Volume 2a (ITI TF-2a), Record Audit Event
Revision 13.0
[ITI-20]

Ja

CT

IHE IT Infrastructure
Maintain Time [ITI-1]
Technical Framework,
Volume 2a (ITI TF-2a),
Revision 13.0

Ja

HPD

IHE IT Infrastructure
Provider Information
Technical Framework, Query [ITI-58]
Supplement, Healthcare Provider Information
Provider Directory
Feed [ITI-59]
(HPD), Revision 1.6–
Provider Information
2015-08-31
Delta Download

Ja

(CH:PIDD)

PDQV3

IHE IT Infrastructure
Patient Demographics Ja
Technical Framework, Query HL7 V3 [ITI-47]
Volume 2b (ITI TF-2b),
Revision 13.0

PIXV3

Ja
IHE IT Infrastructure
Patient Identity Feed
Technical Framework, HL7 V3 [ITI-44]
Volume 2b (ITI TF-2b), PIXV3 Query [ITI-45]
Revision 13.0
PIXV3 Update Notification [ITI-46]

5

6

8

Die aufgeführten Integrationsprofile können kostenlos eingesehen werden beim BAG,
Schwarzenburgstrasse 157, 3003 Bern, www.ehealth.admin.ch oder bei IHE Suisse,
Oberstrasse 222, 9014 St. Gallen, www.ihe-suisse.ch. Der Text der nationalen Anpassungen der Integrationsprofile und der nationalen Integrationsprofile wird in der AS nicht
publiziert. Er kann beim BAG, Schwarzenburgstrasse 157, 3003 Bern bezogen oder im
Internet unter www.ehealth.admin.ch abgerufen werden. Auf eine Übersetzung in die
Amtssprachen wird verzichtet.
Integrating the Healthcare Enterprise

816.111

Elektronisches Patientendossier. V des EDI

Integrationsprofil

Technisches Dokument

Transaktionen

Nationale Anpassungen

SVS

IHE IT Infrastructure
Retrieve Value Set
Nein
Technical Framework, [ITI-48]
Volume 2b (ITI TF-2b), Retrieve Multiple Value
Revision 13.0
Sets [ITI-60]

XCA

IHE IT Infrastructure
Cross Gateway Query Nein
Technical Framework, [ITI-38]
Volume 2b (ITI TF-2b), Cross Gateway Retrieve
Revision 13.0
[ITI-39]

XCA-I

IHE Radiology Techni- Cross Gateway Retrieve Nein
cal Framework, Volume Image Document Set
3 (RAD-TF-3), Revision [RAD-75]
15.0

XCPD

IHE IT Infrastructure
Cross Gateway Patient
Technical Framework, Discovery [ITI-55]
Volume 2b (ITI TF-2b),
Revision 13.0

Ja

XDS.b

IHE IT Infrastructure
Registry Stored Query
Technical Framework, [ITI-18]
Volume 2a (ITI TF-2a),
Revision 13.0

Ja

IHE IT Infrastructure
Provide and Register
Technical Framework, Document Set-b
Volume 2b (ITI TF-2b), [ITI-41]
Revision 13.0
Register Document
Set-b [ITI-42]
Retrieve Document Set
[ITI-43]
Patient Identity Feed
HL7v3 [ITI-44]
Register On-Demand
Document Entry
[ITI-61]
XDS-I

IHE Radiology Techni- WADO Retrieve
Nein
cal Framework, Volume [RAD-55]
2 (RAD-TF-2), Revision Retrieve Imaging
15.0
Document Set [RAD-69]

XDM

IHE IT Infrastructure
Distribute Document
Technical Framework, Set on Media [ITI-32]
Volume 2a (ITI TF-2b),
Revision 13.0

Nein

9

816.111

Patientendossier

Integrationsprofil

Technisches Dokument

XDS Metadata
Update

Update Document Set
IHE IT Infrastructure
Technical Framework [ITI-57]
Supplement – XDS
Delete Document Set
Metadata Update, Revi- [ITI-62]
sion 1.8–2016-09-09

XUA

IHE IT Infrastructure
Authenticate User
Ja
Technical Framework, Get X-User Assertion
Volume 2b (ITI TF-2b), Provide X-User AssertiRevision 13.0
on [ITI-40]

2

Transaktionen

Nationale Integrationsprofile

CH:ADR

Authorization Decision Authorization Decision
Request
Request (CH:ADR)

CH:PPQ

Privacy Policy Query

10

Privacy Policy Query
(CH:PPQ)

Nationale Anpassungen

Nein

Elektronisches Patientendossier. V des EDI

816.111
Anhang 6
(Art. 6)

Evaluation und Forschung7

7

Die Vorgaben für die zu übermittelnden Daten für Evaluation und Forschung werden in
der AS nicht publiziert. Sie können beim BAG, Schwarzenburgstrasse 157, 3003 Bern
bezogen oder im Internet unter www.ehealth.admin.ch abgerufen werden.

11

816.111

Patientendossier

Anhang 7
(Art. 7)

Mindestanforderungen an die Qualifikation des Personals
der Zertifizierungsstellen
1

Zertifizierung von Gemeinschaften und Stammgemeinschaften
oder Zugangsportalen

1.1

Die Zertifizierungsstelle muss nachweisen, dass Personen verfügbar sind
mit:
1.1.1 Kenntnissen der Medizininformatik: Nachzuweisen ist eine mindestens zweijährige praktische Tätigkeit im Bereich der Medizininformatik oder eine erfolgreich abgeschlossene Ausbildung an einer
Hochschule oder Fachhochschule von mindestens einem Jahr Dauer
mit Schwerpunkt Medizininformatik;
1.1.2 Kenntnissen des Datenschutzrechts: Nachzuweisen ist eine mindestens zweijährige praktische Tätigkeit im Bereich des Datenschutzes
oder eine erfolgreich abgeschlossene Ausbildung an einer Hochschule oder Fachhochschule von mindestens einem Jahr Dauer mit
Schwerpunkt Datenschutzrecht;
1.1.3 Kenntnissen im Bereich der Informatiksicherheit: Nachzuweisen ist
eine mindestens zweijährige praktische Tätigkeit im Bereich der Informatiksicherheit oder eine erfolgreich abgeschlossene Ausbildung
an einer Hochschule oder Fachhochschule von mindestens einem
Jahr Dauer mit Schwerpunkt Informatiksicherheit;
1.1.4 Ausbildung als Auditorin oder Auditor nach ISO/IEC 17021:20068;
1.1.5 Ausbildung als Auditorin oder Auditor nach ISO/IEC 27006:20119.

1.2

Die Zertifizierungsstelle muss nachweisen, dass sie jeweils für die einzelnen
Teilbereiche über qualifiziertes Personal verfügt. Die Begutachtung durch
ein interdisziplinäres Team ist zulässig.

2

Zertifizierung von Herausgebern von Identifikationsmitteln

2.1

Die Zertifizierungsstelle muss nachweisen, dass Personen verfügbar sind
mit:
2.1.1 Kenntnissen im Bereich von Identifikation und Authentifizierung:
Nachzuweisen ist eine mindestens zweijährige praktische Tätigkeit
im Bereich der Identifikation und Authentifizierung oder eine erfolgreich abgeschlossene Ausbildung an einer Hochschule oder Fach-

8
9

12

Die aufgeführte Norm kann eingesehen werden beim BAG, Schwarzenburgstrasse 157,
3003 Bern
Die aufgeführte Norm kann eingesehen werden beim BAG, Schwarzenburgstrasse 157,
3003 Bern

Elektronisches Patientendossier. V des EDI

2.1.2

2.1.3

2.1.4
2.1.5
2.2

10

11

816.111

hochschule von mindestens einem Jahr Dauer mit Schwerpunkt
Identifikation und Authentifizierung;
Kenntnissen des Datenschutzrechts: Nachzuweisen ist eine mindestens zweijährige praktische Tätigkeit im Bereich des Datenschutzes
oder eine erfolgreich abgeschlossene Ausbildung an einer Hochschule oder Fachhochschule von mindestens einem Jahr Dauer mit
Schwerpunkt Datenschutzrecht;
Kenntnissen im Bereich der Informatiksicherheit: Nachzuweisen ist
eine mindestens zweijährige praktische Tätigkeit im Bereich der Informatiksicherheit oder eine erfolgreich abgeschlossene Ausbildung
an einer Hochschule oder Fachhochschule von mindestens einem
Jahr Dauer mit Schwerpunkt Informatiksicherheit;
Ausbildung als Auditorin oder Auditor nach ISO/IEC 17021:200610;
Ausbildung als Auditorin oder Auditor nach ISO/IEC 27006:201111.

Die Zertifizierungsstelle muss nachweisen, dass sie jeweils für die einzelnen
Teilbereiche über qualifiziertes Personal verfügt. Die Begutachtung durch
ein interdisziplinäres Team ist zulässig.

Die aufgeführte Norm kann bei der Schweizerischen Normen-Vereinigung (SNV,
www.snv.ch) gegen Verrechnung bezogen oder beim BAG, Schwarzenburgstrasse 157,
3003 Bern kostenlos eingesehen werden.
Die aufgeführte Norm kann bei der Schweizerischen Normen-Vereinigung (SNV,
www.snv.ch) gegen Verrechnung bezogen oder beim BAG, Schwarzenburgstrasse 157,
3003 Bern kostenlos eingesehen werden.

13

816.111

Patientendossier

Anhang 8
(Art. 8)

Technische und organisatorische Zertifizierungsvoraussetzungen
für Herausgeber von Identifikationsmitteln12

12

14

Dieser Text wird in der AS nicht publiziert (AS 2018 1109). Er kann in englischer Sprache beim Bundesamt für Gesundheit (BAG), Schwarzenburgstrasse 157, 3003 Bern bezogen oder im Internet unter www.ehealth.admin.ch abgerufen werden. Auf eine Übersetzung in die Amtssprachen wird verzichtet.
