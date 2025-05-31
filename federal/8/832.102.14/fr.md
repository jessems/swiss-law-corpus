---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordonnance du DFI du 20 novembre 2012 sur les fichiers de données pour la transmission des données entre fournisseurs de prestations et assureurs"
lang: "fr"
version: "2025-06-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20250601/fr/xml/fedlex-data-admin-ch-eli-cc-2012-867-20250601-fr-xml.xml"
format: "akn"
---

832.102.14

Ordonnance du DFI<br>sur les fichiers de données pour la transmission <br>des données entre fournisseurs de prestations et assureurs

du 20 novembre 2012 (État le 1<sup>er</sup> juin 2025)

Le Département fédéral de l’intérieur (DFI),

vu l’art. 59*a*, al. 1, de l’ordonnance du 27 juin 1995 sur l’assurance-maladie (OAmal)[^1],

arrête:

###### Art. 1

La structure des fichiers de données visée à l’art. 59*a*, al. 1, OAMal est définie à l’annexe.

###### Art. 2

La présente ordonnance entre en vigueur le 1<sup>er</sup> janvier 2013.

Annexe

(art. 1)

# Structure uniforme au niveau suisse des fichiers de données

## 1 Généralités

### 1.1 Abréviations et définitions

- CHOP Classification suisse des interventions chirurgicales
- GM German Modification
- SpiGes Relevé des données des fournisseurs de prestations au sens de l’art. 59*a* de la loi fédérale du 18 mars 1994 sur l’assurance-maladie[^2] et de l’art. 30 de l’ordonnance du 27 juin 1995 sur l’assurance-maladie[^3] dans le domaine des services de santé en cas de séjour hospitalier
- CIM-10 Classification statistique internationale des maladies et des problèmes de santé connexes

### 1.2 Fichier de données médicales

| Intitulé | Variable de la statistique médicale | Teneur |
|---|---|---|
| Poids à la naissance | 2.2.V04 | En grammes |
| Diagnostic principal | 4.2.V010 | Code CIM-10-GM |
| Complément au diagnostic principal | 4.2.V020 | Code CIM-10-GM |
| 1<sup>er</sup> au 49<sup>e</sup> diagnostic supplémentaire | 4.2.V030, 4.2.V040 etc. jusqu’à 4.2.V510 | Code CIM-10-GM |
| Traitement principal | 4.3.V010 | Code CHOP |
| Latéralité pour le traitement principal | 4.3.V011 | 0 = bilatéral 1 = unilatéral droit 2 = unilatéral gauche 3 = unilatéral côté inconnu 9 = inconnu Vide = la question ne se pose pas |
| Début du traitement principal | 4.3.V015 | Date (avec indication de l’heure) |
| 1<sup>er</sup> au 99<sup>e</sup> traitement supplémentaire | 4.3.V020, 4.3.V030 etc. jusqu’à 4.3.V1000 | Code CHOP |
| Latéralité 1<sup>er</sup> au 99<sup>e</sup> traitement supplémentaire | 4.3.V021, 4.3.V031 etc. jusqu’à 4.3.V1001 | 0 = bilatéral 1 = unilatéral droit 2 = unilatéral gauche 3 = unilatéral côté inconnu 9 = inconnu Vide = la question ne se pose pas |
| Début du 1<sup>er</sup> au 99<sup>e</sup> traitement supplémentaire | 4.3.V025, 4.3.V035 etc. jusqu’à 4.3.V1005 | Date (avec indication de l’heure) |
| Durée de la ventilation artificielle | 4.4.V01 | Nombre d’heures |
| Poids à l’admission | 4.5.V01 | En grammes |
| Prise en charge | 2.2.V06 | 0 = non 1 = oui 9 = inconnu |
| Justification pour le séjour <br>à l’hôpital | – | Selon colonne «N<sup>o</sup>» de l’annexe 1*a*, ch. II, de l’ordonnance du 29 septembre 1995 sur les prestations de l’assurance des soins[^4] |

### 1.3 Fichier de données administratives

| Intitulé selon la statistique médicale | Variable de la statistique médicale | Teneur |
|---|---|---|
| Sexe | 1.1.V01 | 1 = masculin2 = féminin |
| Date de naissance | 1.1.V02 | Indication de la date |
| Âge à l’admission | 1.1.V03 | Âge exact |
| Date et heure d’admission | 1.2.V01 |  |
| Séjour avant l’admission | 1.2.V02 | 1 = domicile2 = domicile avec soins à domicile3 = établissement de santé non hospitalier médicalisé4 = établissement de santé non hospitalier non médicalisé5 = hôpital psychiatrique, autre établissement55 = division/clinique psychiatrique, même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance66 = division/clinique de soins aigus, même établissement7 = institution d’exécution des peines8 = autre83 = clinique de réadaptation, autre établissement84 = division/clinique de réadaptation, même établissement9 = inconnu |
| Mode d’admission | 1.2.V03 | 1 = urgence (nécessité d’un traitement dans les 12 heures)2 = annoncé, planifié3 = naissance (enfant né intra-muros)4 = transfert interne5 = transfert dans les 24 heures8 = autre9 = inconnu |
| Vacances, congés administratifs | 1.3.V04 | Heures révolues |
| Centre de prise en charge <br>des coûts | 1.4.V01 | M000 = Disciplines médicales (en général) M050 = Soins intensifs M100 = Médecine interne M200 = Chirurgie M300 = Gynécologie et obstétrique M400 = Pédiatrie M500 = Psychiatrie et psychothérapie M600 = OphtalmologieM700 = Oto-rhino-laryngologie M800 = Dermatologie et vénérologieM850 = Radiologie médicaleM900 = GériatrieM950 = Médecine physique et réadaptation M960 = Centres d’urgenceM970 = Cabinet d’urgences des médecins M990 = Autres domaines d’activités |
| Date et heure de sortie | 1.5.V01 |  |
| Décision de sortie | 1.5.V02 | 1 = sur l’initiative du traitant2 = sur l’initiative du patient (contre l’avis du traitant)3 = sur l’initiative d’une tierce personne4 = transfert interne5 = décédé8 = autre9 = inconnu |
| Séjour après la sortie | 1.5.V03 | 1 = domicile2 = établissement de santé non hospitalier médicalisé3 = établissement de santé non hospitalier non médicalisé4 = institution psychiatrique, autre établissement44 = division/clinique psychiatrique, même établissement5 = institution de réadaptation, autre établissement55 = division/clinique de réadaptation, même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance 66 = division/clinique de soins aigus, même établissement7 = institution d’exécution des peines8 = autre9 = inconnu0 = décédé |
| 1<sup>re</sup> interruption, sortie | 4.7.V01 | Date (sans heure) |
| 1<sup>re</sup> interruption, réadmission | 4.7.V02 | Date (sans heure) |
| 2<sup>e</sup> à 4<sup>e</sup> interruptions, sortie | 4.7.V11, 4.7.V21 resp. 4.7.V31 | Date (sans heure) |
| 2<sup>e</sup> à 4<sup>e</sup> interruptions, réadmission | 4.7.V12, 4.7.V22 resp. 4.7.V32 | Date (sans heure) |
| Réadmissions ultérieures | 4.7.V41 | 0 = (défaut), pas plus de 5 séjours (soit 4 réadmissions)1 = plus de 5 séjours (4 réadmissions) |
| Durée de la grossesse | 4.8.V16 | Sous forme chiffrée |
| Séjour après première <br>interruption | 4.8.V17 | 1 = domicile 2 = établissement de santé non hospitalier médicalisé 3 = établissement de santé non hospitalier non médicalisé 4 = institution psychiatrique, dans un autre établissement 44 = division/institution psychiatrique, dans le même établissement5 = institution de réadaptation, dans un autre établissement 55 = division/institution de réadaptation, dans le même établissement 6 = autre institution hospitalière (soins aigus) ou maison de naissance 66 = division/clinique de soins aigus, dans le même établissement 7 = institution d’exécution des peines 8 = autre 9 = inconnu 0 = décédé |
| Séjour après deuxième interruption | 4.8.V18 | 1 = domicile2 = établissement de santé non hospitalier médicalisé3 = établissement de santé non hospitalier non médicalisé4 = institution psychiatrique, dans un autre établissement44 = division/institution psychiatrique, dans le même établissement5 = institution de réadaptation, dans un autre établissement55 = division/institution de réadaptation, dans le même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance66 = division/clinique de soins aigus, dans le même établissement7 = institution d’exécution des peines8 = autre9 = inconnu0 = décédé |
| Séjour après troisième <br>interruption | 4.8.V19 | 1 = domicile 2 = établissement de santé non hospitalier médicalisé3 = établissement de santé non hospitalier non médicalisé4 = institution psychiatrique, dans un autre établissement44 = division/institution psychiatrique, dans le même établissement5 = institution de réadaptation, dans un autre établissement55 = division/institution de réadaptation, dans le même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance66 = division/clinique de soins aigus, dans le même établissement7 = institution d’exécution des peines8 = autre9 = inconnu0 = décédé |
| Séjour après quatrième interruption | 4.8.V20 | 1 = domicile2 = établissement de santé non hospitalier médicalisé 3 = établissement de santé non hospitalier non médicalisé 4 = institution psychiatrique, dans un autre établissement 44 = division/institution psychiatrique, dans le même établissement 5 = institution de réadaptation, dans un autre établissement 55 = division/institution de réadaptation, dans le même établissement 6 = autre institution hospitalière (soins aigus) ou maison de naissance 66 = division/clinique de soins aigus, dans le même établissement7 = institution d’exécution des peines8 = autre9 = inconnu 0 = décédé |
| Décision d’envoi | 1.2.V04 | 1 = initiative propre, proches2 = service de sauvetage (ambulance, police)3 = médecin4 = thérapeute non médecin8 = autre9 = inconnu |
| Type de prise en charge | 1.3.V01 | 1 = ambulatoire3 = hospitalisation9 = inconnu |
| Classe | 1.3.V02 | 1 = chambre commune2 = semi-privé3 = privé9 = inconnu |
| Date de naissance de la mère | 2.3.V01 | Date (année et mois) |

[^1]: RS 832.102
[^2]: RS 832.10
[^3]: RS 832.102
[^4]: RS 832.112.31
