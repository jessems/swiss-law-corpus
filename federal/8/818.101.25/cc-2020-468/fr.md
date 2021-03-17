---
jurisdiction: "CH"
sr: "818.101.25"
eli: "https://fedlex.data.admin.ch/eli/cc/2020/468"
title: "Ordonnance du 24 juin 2020 sur le système de traçage de proximité pour le coronavirus SARS-CoV-2 (OSTP)"
lang: "fr"
version: "2021-03-18"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2020/468/20210318/fr/xml/fedlex-data-admin-ch-eli-cc-2020-468-20210318-fr-xml.xml"
format: "akn"
---

818.101.25

Ordonnance<br>sur le système de traçage de proximité pour le coronavirus SARS-CoV-2

(OSTP)

du 24 juin 2020 (Etat le 18 mars 2021)

Le Conseil fédéral suisse,

vu l’art. 60*a*, al. 7, de la loi du 28 septembre 2012 sur les épidémies (LEp)[^1],

arrête:

###### Art. 1 Objet

La présente ordonnance règle les modalités de l’organisation, de l’exploitation et du traitement des données du système de traçage de proximité pour le coronavirus SARS-CoV-2 au sens de l’art 60*a* LEp (système TP).

###### Art. 2 Structure

<sup>1</sup>

Le système TP est composé des éléments suivants:

- a. un système de gestion de données relatives aux situations de rapprochement (système GR), composé d’un logiciel que les participants installent sur leur téléphone portable (application SwissCovid) et d’un *back-end* (*back-end* GR);
- b. un système permettant de gérer les codes pour autoriser l’information (système de gestion des codes), composé d’un *front-end* en ligne et d’un *back-end*.

<sup>2</sup> Le *back-end* GR et le système de gestion des codes sont administrés comme des serveurs centraux par l’Office fédéral de la santé publique (OFSP).

###### Art. 3 Caractère volontaire

<sup>1</sup> L’installation et l’utilisation de l’application SwissCovid s’effectuent sur une base volontaire.

<sup>2</sup> Les participants sont informés qu’ils ont potentiellement été exposés au coronavirus uniquement si la personne infectée y a expressément consenti.

###### Art. 4 Organe fédéral responsable

L’OFSP est l’organe fédéral responsable du respect de la législation sur la protection des données pour tous les composants du système TP.

###### Art. 5 Fonctionnement de base

<sup>1</sup>

Dans le fonctionnement de base, le *back-end* GR donne aux applications SwissCovid un accès en ligne à son contenu. Le contenu consiste en une liste des données suivantes:

- a. les clés privées des participants infectés qui étaient actuelles au moment où d’autres personnes ont potentiellement été exposées au coronavirus (période pertinente);
- b. la date de chaque clé.

<sup>2</sup>

L’application SwissCovid remplit les fonctions suivantes à l’aide d’une interface avec le système d’exploitation du téléphone portable:

- a. elle génère au moins chaque jour une nouvelle clé privée qui ne permet pas d’identifier l’application SwissCovid, le téléphone portable ou le participant;
- b. elle échange un code d’identification, modifié au moins toutes les demi-heures, avec toutes les applications compatibles et à portée de Bluetooth; le code d’identification est généré à partir de la clé privée actuelle, mais ne permet ni de remonter à la clé, ni d’identifier l’application SwissCovid, le téléphone portable ou le participant;
- c. l’application SwissCovid enregistre les codes d’identification reçus, la force du signal, la date et la durée approximative du rapprochement;
- d. depuis le *back-end* GR, elle extrait à intervalles réguliers la liste des clés privées des participants infectés et vérifie si les codes d’identification qu’elle a enregistrés localement ont été générés avec une clé privée de la liste;
- e.[^2] si elle constate qu’au moins un code d’identification enregistré localement a été généré avec une clé privée de la liste et que les conditions relatives au rapprochement énumérées au ch. 1 de l’annexe sont remplies, elle émet une information; la distance du rapprochement est estimée à l’aide de la force des signaux reçus.

<sup>3</sup> Les fonctions des systèmes d’exploitation utilisées via l’interface doivent satisfaire aux prescriptions de l’art. 60*a* LEp et de la présente ordonnance; font exception la réglementation concernant le code source visé à l’art. 60*a*, al. 5, let. e, LEp. L’OFSP s’assure que ces prescriptions sont respectées, en particulier en se procurant les garanties appropriées.

<sup>4</sup> ...[^3]

###### Art. 6 Fonctionnement après une infection

<sup>1</sup> Si une infection est avérée, un service autorisé peut, avec le consentement de la personne infectée, demander un code d’autorisation unique et temporaire au système de gestion des codes; il transmet à ce système la date où les premiers symptômes sont apparus ou, si la personne infectée ne présente aucun symptôme, la date du test.[^4]

<sup>2</sup> Le service autorisé communique le code d’autorisation à la personne infectée.[^5] Celle-ci peut saisir le code d’autorisation dans son application SwissCovid.

<sup>3</sup> Le *back-end* de gestion des codes confirme à l’application SwissCovid la validité du code saisi. Il retranche de la date saisie le nombre de jours prévus au ch. 2 de l’annexe.[^6] La date qui en résulte est considérée comme le début de la période pertinente. Le *back-end* de gestion des codes communique cette date à l’application SwissCovid de la personne infectée.

<sup>4</sup> L’application SwissCovid de la personne infectée transmet au *back-end* GR les clés privées qui étaient actuelles durant la période pertinente ainsi que les dates correspondantes.

<sup>5</sup> Le *back-end* GR inscrit les clés privées reçues et les dates correspondantes dans sa liste.

<sup>6</sup> Après la transmission des clés privées, l’application SwissCovid génère une nouvelle clé privée. Celle-ci ne permet pas de remonter à d’anciennes clés privées.

###### Art. 7 Contenu de l’information

<sup>1</sup>

L’information comprend:

- a. une information selon laquelle le participant a potentiellement été exposé au coronavirus;
- b.[^7] une indication des jours où cela s’est produit;
- c. une mention que l’OFSP gère une ligne d’information offrant des conseils sans frais;
- d. les règles de conduite recommandées par l’OFSP.

<sup>2</sup> Le système TP ne donne aucune consigne aux participants.

###### Art. 8 Contenu du système de gestion des codes

<sup>1</sup>

Le système de gestion des codes contient les données suivantes:

- a. les codes d’autorisation;
- b. la date à laquelle les premiers symptômes sont apparus ou, si la personne infectée ne présente aucun symptôme, la date du test;
- c. la date de la destruction des données visées aux let. a et b.

<sup>2</sup> Ces données ne permettent pas de remonter aux participants.

###### Art. 8a[^8] Mode d’accès au système de gestion des codes

L’accès au système de gestion des codes peut s’effectuer au moyen:

- a. du *front-end*, utilisé par un professionnel du service autorisé, ou
- b. d’une interface entre le système de gestion des codes et un système employé par le service autorisé.

###### Art. 9 Accès au système de gestion des codes au moyen du front-end[^9]

<sup>1</sup>

Les personnes suivantes, agissant pour le service autorisé concerné, peuvent demander un code d’autorisation au moyen du *front-end*:[^10]

- a. les médecins cantonaux;
- b. le médecin en chef de l’armée;
- c. les autres collaborateurs des services des médecins cantonaux ou du service médico-militaire de l’armée;
- d. les tiers mandatés par les services des médecins cantonaux ou par le service médico-militaire de l’armée;
- e.[^11] les collaborateurs des cabinets médicaux;
- f.[^12] les collaborateurs des laboratoires titulaires de l’autorisation prévue à l’art. 16 LEp;
- g.[^13] les collaborateurs des établissements visés à l’art. 24, al. 1, let. b, de l’ordonnance 3 COVID-19 du 19 juin 2020[^14];
- h.[^15] les collaborateurs de la ligne d’information visée à l’art. 7, al. 1, let. c.

<sup>2</sup> L’inscription dans le système de gestion des codes passe par le système central de gestion des accès et des autorisations de l’administration fédérale pour les applications Web. Les dispositions de l’ordonnance du 19 octobre 2016 sur les systèmes de gestion des données d’identification et les services d’annuaires de la Confédération[^16] s’appliquent.

<sup>3</sup> L’OFSP attribue et gère les droits d’accès au système de gestion des codes. Il peut autoriser les médecins cantonaux, le médecin en chef de l’armée et certains membres de leur personnel assistant à attribuer des droits d’accès à du personnel assistant.

###### Art. 9a[^17] Accès au système de gestion des codes au moyen de l’interface

L’OFSP permet aux services autorisés visés à l’art. 9, al. 1, de raccorder leur système au système de gestion des codes au moyen de l’interface, pour autant que le système concerné présente un niveau de sécurité adéquat.

###### Art. 10 Prestations de tiers

<sup>1</sup> L’OFSP peut charger des tiers de donner aux applications SwissCovid un accès en ligne à la liste des données nécessaires aux informations.

<sup>2</sup> Il peut déléguer à des tiers l’attribution des droits d’accès au système de gestion des codes. Le tiers désigné doit garantir la vérification fiable et juridiquement correcte des droits accordés aux professionnels.

<sup>3</sup> Les tiers doivent être contractuellement tenus de respecter les prescriptions de l’art. 60*a* LEp et de la présente ordonnance; font exception la réglementation concernant le code source visé à l’art. 60*a*, al. 5, let. e, LEp. L’OFSP contrôle le respect des prescriptions.

###### Art. 11 Journaux des accès

<sup>1</sup> Les art. 57*i* à 57*q* de la loi du 21 mars 1997 sur l’organisation du gouvernement et de l’administration[^18] et l’ordonnance du 22 février 2012 sur le traitement des données personnelles liées à l’utilisation de l’infrastructure électronique de la Confédération[^19] sont applicables à l’enregistrement et à l’analyse des journaux des accès au *back-end* GR, au système de gestion des codes et à la liste visée à l’art. 10, al. 1.

<sup>2</sup> Hormis les journaux des accès et l’enregistrement des rapprochements, le système TP n’enregistre aucun journal des activités des *front-ends* du système de gestion des codes et des applications SwissCovid.

###### Art. 12 Communication à des fins statistiques

L’OFSP met régulièrement à la disposition de l’Office fédéral de la statistique (OFS) les données actuelles disponibles dans les deux *back-ends*, sous forme entièrement anonymisée, à des fins statistiques.

###### Art. 13 Destruction des données

<sup>1</sup> Les données du système GR sont détruites à la fois sur les téléphones portables et dans le *back-end* GR 14 jours après leur saisie.

<sup>2</sup> Les données du système de gestion des codes sont détruites 24 heures après leur saisie.

<sup>3</sup> Les données journalisées par des tiers mandatés au sens de l’art. 10, al. 1, sont détruites 7 jours après leur saisie.

<sup>4</sup> Pour le reste, les données journalisées sont détruites conformément à l’art. 4, al. 1, let. b, de l’ordonnance du 22 février 2012 sur le traitement des données personnelles liées à l’utilisation de l’infrastructure électronique de la Confédération[^20].

<sup>5</sup> Les données mises à la disposition de l’OFS sont également détruites conformément au présent article.

###### Art. 14 Vérification du code source

<sup>1</sup> L’OFSP publie les données qui servent à vérifier si, pour tous les éléments du système TP, les programmes lisibles par une machine ont été créés à partir du code source publié.

<sup>2</sup> Il effectue lui-même la vérification.

###### Art. 15 Désactivation de l’application SwissCovid et rapport

<sup>1</sup> Lors de l’abrogation de la présente ordonnance, l’OFSP désactive l’application SwissCovid et invite les participants à la désinstaller de leur téléphone portable.

<sup>2</sup> Il fait rapport au Conseil fédéral au plus tard six mois après l’abrogation.

###### Art. 15a[^21] Liaison du système TP avec des systèmes étrangers correspondants

<sup>1</sup> Le système TP ne peut être relié avec un système étranger (art. 62*a* LEp) que si celui-ci remplit les conditions visées à l’art. 60*a*, al. 5, let. a à d, LEp.

<sup>2</sup> Lors de la liaison, le *back-end* GR et le système étranger sont raccordés à un système de liaison pour permettre la transmission réciproque des clés privées des participants infectés.

<sup>3</sup>

Le système de liaison est soumis aux règles suivantes:

- a. il est administré par l’OFSP ou par l’autorité étrangère compétente;
- b. concernant le code source et les spécifications techniques des systèmes de liaison exploités par l’OFSP, l’art. 60*a*, al. 5, let. e, LEp et l’art. 14 de la présente ordonnance s’appliquent;
- c. les buts du traitement des données se fondent sur l’art. 60*a*, al. 2, LEp;
- d. les données du système peuvent être communiquées à l’OFS ou à l’autorité étrangère compétente à des fins statistiques, sous forme entièrement anonymisée;
- e. les données du système sont détruites dès qu’elles ne sont plus nécessaires pour informer les participants, mai au plus tard 14 jours après leur transmission au système.

<sup>4</sup>

Si le système TP est relié à un système étranger, les dispositions ci-après s’appliquent en plus des fonctionnements du système TP visés aux art. 5 et 6:

- a. dans le fonctionnement de base, le *back-end* GR extrait du système de liaison les clés privées des participants infectés du système étranger et la date des clés afin d’inscrire ces données sur sa liste;
- b. après une infection, le *back-end* GR transmet au système étranger, par le biais du système de liaison, les clés privées du participant infecté et la date de celles-ci.

###### Art. 16 Abrogation d’un autre acte

L’ordonnance COVID-19 du 13 mai 2020 essai pilote traçage de proximité[^22] est abrogée.

###### Art. 16a[^23] Actualisation de l’annexe

Le Département fédéral de l’intérieur (DFI) actualise l’annexe à la présente ordonnance en fonction de l’état actuel des connaissances scientifiques.

###### Art. 17 Entrée en vigueur et durée de validité

La présente ordonnance entre en vigueur le 25 juin 2020 à 0 h 00 et a effet jusqu’au 30 juin 2022.

Annexe

(art. 5, al. 2, let. e, et 6, al. 3)

# Conditions épidémiologiques relatives au rapprochement et période pertinente

## 1. Conditions épidémiologiques relatives au rapprochement

Les conditions épidémiologiques relatives au rapprochement sont remplies si les conditions suivantes sont remplies:

- a. il y a eu un rapprochement spatial de 1,5 mètre ou moins avec un téléphone portable au moins d’un participant infecté;
- b. la durée totale de tous les rapprochements au sens de la let. a atteint ou dépasse 15 minutes au cours de la même journée.

## 2. Début de la période pertinente sur le plan épidémiologique

- [tab] Nombre de jours à retrancher: deux.

[^1]: RS 818.101
[^2]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^3]: Abrogé par le ch. I de l’O du 18 nov. 2020, avec effet au 19 nov. 2020 (RO 2020 4733).
[^4]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^5]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^6]: Nouvelle teneur de la phrase selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^7]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^8]: Introduit par le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^9]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^10]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^11]: Nouvelle teneur selon le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^12]: Introduite par le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^13]: Introduite par le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^14]: RS 818.101.24
[^15]: Introduite par le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^16]: RS 172.010.59
[^17]: Introduit par le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
[^18]: RS 172.010
[^19]: RS 172.010.442
[^20]: RS 172.010.442
[^21]: Intrododuit par le ch. I de l’O du 12 mars 2021, en vigueur depuis le 18 mars 2021 (RO 2021 144).
[^22]: [RO 2020 1589]
[^23]: Introduit par le ch. I de l’O du 18 nov. 2020, en vigueur depuis le 19 nov. 2020 (RO 2020 4733).
