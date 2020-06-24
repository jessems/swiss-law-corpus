---
jurisdiction: "CH"
sr: "818.101.25"
eli: "https://fedlex.data.admin.ch/eli/cc/2020/468"
title: "Verordnung vom 24. Juni 2020 über das Proximity-Tracing-System für das Coronavirus Sars-CoV-2 (VPTS)"
lang: "en"
version: "2020-06-25"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2020/468/20200625/en/pdf-a/fedlex-data-admin-ch-eli-cc-2020-468-20200625-en-pdf-a.pdf"
format: "pdf"
---

818.101.25
English is not an official language of the Swiss Confederation. This translation is
provided for information purposes only, has no legal force and may not be relied on
in legal proceedings.

Ordinance
on the Proximity Tracing System
for the Sars-CoV-2 coronavirus
(PTSO)
of 24 June 2020 (Status as of 25 June 2020)

The Swiss Federal Council,
on the basis of Article 60a paragraph 7 of the Epidemics Act of 28 September 20121
(EpidA),
ordains:

Art. 1

Subject matter

This Ordinance regulates the details of the organisation, operation and data processing of the Proximity Tracing System for the Sars-CoV-2 coronavirus under
Article 60a EpidA (PT System).
Art. 2

Structure

1 The PT System comprises the following components:

a.

a proximity data management system (the PDM System), consisting of a
software application that users install on their smartphones (the SwissCovid
app), and a back end (PDM back end);

b.

a system for managing codes for releasing the notifications (the code management system), consisting of a web-based front end and a back end.

2 The PDM back end and the code management system are operated as a central
server by the Federal Office of Public Health (FOPH).

Art. 3

Voluntary nature

1 Installation and use of the SwissCovid app are voluntary.
2 The express consent of the infected person is required before a notification is sent

to app users who have potentially been exposed to the coronavirus.

AS 2020 2553
1
SR 818.101

1

818.101.25
Art. 4

Disease Control

Federal authority responsible

The FOPH is the federal authority responsible for all components of the PT System
under data protection law.
Art. 5

Basic operation procedure

1 During basic operations, the PDM back end makes its content available online to

the SwissCovid apps. The content comprises a list with the following data:
a.

the private keys of infected app users which were effective in the period in
which other app users were potentially exposed to the coronavirus (“the relevant period”);

b.

the date of each key.

2 The SwissCovid app carries out the following functions via an interface to the

mobile phone’s operating system:
a.

It generates a new private key at least every day that does not permit the
SwissCovid app, the mobile telephone or the user to be traced.

b.

It exchanges a variable identification code at least every half-hour with all
compatible apps within Bluetooth range; the identification code is derived
from the current private key but may not be traced back to that key and does
not permit the SwissCovid app, the mobile telephone or the user to be traced.

c.

It stores the identification codes received, details of the strength of the signal, the date and the estimated duration of the encounter.

d.

It periodically retrieves the list of private keys belonging to infected app users from the PDM back end and checks whether any of the identification
codes it has stored locally were generated using a private key on the list.

e.

If it establishes that any one of the locally stored identification codes was
generated using a private key on the list, and if the encounter requirements
set out in the Annex are met, the app issues a notification; the distance of the
encounter is estimated based on the strength of the signal received.

3 The operating systems’ functions used via the interface must meet the requirements

of Article 60a EpidA and this Ordinance; this does not apply to the rule relating to
the source code under Article 60a paragraph 5 letter e EpidA. The FOPH shall
ensure that these requirements are met, in particular by obtaining related assurances.
4 The Federal Department of Home Affairs (FDHA) shall update the Annex accord-

ing to the current state of the art.
Art. 6

Procedure following an infection

1 If a user tests positive for the coronavirus, a specialist with rights of access to the

code management system generates a unique activation code with time-limited
validity. In addition the specialist records the date on which the first symptoms
occurred in the code management system or, if the infected person has not displayed
any symptoms, the date of the test.
2

Proximity-Tracing-System für das Coronavirus Sars-CoV-2. O

818.101.25

2 The specialist gives the activation code to the infected person. The infected person
may choose to enter the activation code into their SwissCovid app.
3 The code management back end sends confirmation to the SwissCovid app that the

code entered is valid. It deducts two days from the date that the specialist has entered. The resulting date is the start of the relevant period. The code management
back end sends this date to the infected person’s SwissCovid app.
4 The infected person’s SwissCovid app sends the private keys that were effective in

the relevant period to the PDM back end, together with their dates.

5 The PDM back end records the received private keys with their dates on its list.
6 After the private keys have been sent, the SwissCovid app generates a new private

key. This key cannot be used to identify earlier private keys.
Art. 7

Content of the notification

1 The notification contains:

a.

the information that the app user has potentially been exposed to the coronavirus;

b.

a note of most recent day on which exposure may have occurred;

c.

the information that the FOPH operates an infoline that provides advice free
of charge;

d.

recommendations from the FOPH on what to do.

2 The PT System does not issue any instructions to app users.

Art. 8

Content of the code management system

1 The code management system contains the following data:

a.

the activation codes;

b.

the date on which the first symptoms occurred, or, if the infected person has
not displayed any symptoms, the date of the test;

c.

the time when the data in accordance with letters a and b will be destroyed.

2 These data cannot be used to identify app users.

Art. 9

Rights of access to the code management system

1 The activation code may be disclosed to the following persons:

a.

cantonal medical officers;

b.

the Armed Forces Surgeon General;

c.

other employees of the cantonal medical services or of the Armed Forces
medical services;

d.

third parties acting on behalf of the cantonal medical services or the Armed
Forces medical services;
3

818.101.25
e.

Disease Control

the doctor in attendance and his or her auxiliary personnel.

2 The code management system is accessed via the Federal Administration’s Central

Access and Permission System for web applications. The provisions of the Ordinance of 19 October 20162 on Federal Identity Management Systems and Directory
Services apply.

3 The FOPH assigns and manages access rights to the code management system. It

may authorise cantonal medical officers and the Armed Forces Surgeon General or a
specific member of their auxiliary personnel to grant access rights to auxiliary
personnel.
Art. 10

Services from third parties

1 The FOPH may instruct third parties to provide the SwissCovid app with online

access to the list of data required for notifications.
2 It may the assign the task of granting rights of access to the code management

system to third parties. The third party concerned must guarantee that the authorisation of specialists is verified reliably and in accordance with the law.
3 The third parties must be contractually required to comply with the requirements of

Article 60a EpidA and of this Ordinance; this does not apply to the regulation relating to the source code under Article 60a paragraph 5 letter e EpidA. The FOPH shall
verify compliance with the requirements.
Art. 11

Records of access

1 Articles 57i–57q

of the Government and Administration Organisation Act of
21 March 19973 and the Ordinance of 22 February 20124 on the Processing of
Personal Data accumulated through the Use of the Confederation’s Electronic Infrastructure apply to the storing and the evaluation of the records of access to the PDM
back end, the code management system and the list under Article 10 paragraph 1.
2 Apart from these records and records of encounters, the PT System does not main-

tain any record of the activities of the front end of the code management system and
the SwissCovid app.
Art. 12

Disclosure for statistical purposes

The FOPH shall regularly provide the Swiss Federal Statistical Office (FSO) with
the latest collection of data in the two back ends in a completely anonymised form
for statistical assessment.
Art. 13

Destruction of the data

1 The data in the PDM System shall be destroyed both on the smartphones and in the

PDM back end 14 days after they are recorded.

2
3
4

4

SR 172.010.59
SR 172.010
SR 172.010.442

Proximity-Tracing-System für das Coronavirus Sars-CoV-2. O

818.101.25

2 The data in the code management system shall be destroyed 24 hours after they are

recorded.
3 The record data of third parties assigned tasks under Article 10 paragraph 1 shall

be destroyed 7 days after they are recorded.
4 In addition, the destruction of record data is governed by Article 4 paragraph 1

letter b the Ordinance of 22 February 20125 on the Processing of Personal Data
accumulated through the Use of the Confederations Electronic Infrastructure.
5 The data made available to the FSO shall also be destroyed in accordance with this

Article.
Art. 14

Verification of the source code

1 The FOPH shall publish the data that allows verification of whether the machine

readable programmes of all components of the PT System have been produced using
the published source code.
2 It shall also verify this itself.

Art. 15

Deactivation of the SwissCovid app and reporting

1 When this Ordinance ceases to apply, the FOPH shall deactivate the SwissCovid

app and instruct users of the SwissCovid app to remove the app from their mobile
phones.
2 The FOPH shall submit a report to the Federal Council within six months of this

Ordinance ceasing to apply.
Art. 16

Repeal of other legislation

The COVID-19 Ordinance of 13 May 20206 on the Proximity Tracing Pilot Trial is
repealed.
Art. 17

Commencement and duration

This Ordinance comes into force on 25 June 2020 at 00.00 and applies until
30 June 2022.

5
6

SR 172.010.442
[AS 2020 1589]

5

818.101.25

Disease Control

Annex
(Art. 5 para. 2 let. e and 4)

Epidemiological conditions for an encounter
The epidemiological conditions for an encounter to have taken place are fulfilled if
the following requirements are met:

6

a.

There has been physical proximity of 1.5 metres or less to at least one mobile phone that pertains to an infected user.

b.

The sum of the duration of all encounters in terms of letter a within any single day is equal to or in excess of fifteen minutes.
