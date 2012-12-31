---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordonnance du DFI du 20 novembre 2012 sur les fichiers de données pour la transmission des données entre fournisseurs de prestations et assureurs"
lang: "fr"
version: "2013-01-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20130101/fr/pdf-a/fedlex-data-admin-ch-eli-cc-2012-867-20130101-fr-pdf-a.pdf"
format: "pdf"
---

832.102.14
Ordonnance du DFI
sur les fichiers de données pour la transmission des données
entre fournisseurs de prestations et assureurs
du 20 novembre 2012 (Etat le 1er janvier 2013)

Le Département fédéral de l’intérieur (DFI),
vu l’art. 59a, al. 1, de l’ordonnance du 27 juin 1995 sur l’assurance-maladie
(OAmal)1,
arrête:
Art. 1
La structure des fichiers de données visée à l’art. 59a, al. 1, OAMal est définie à
l’annexe.
Art. 2
La présente ordonnance entre en vigueur le 1er janvier 2013.

RO 2012 7159
1
RS 832.102

1

832.102.14

Assurance en cas de maladie et d’accidents

Annexe
(art. 1)

Structure uniforme au niveau suisse des fichiers de données
1
1.1

Généralités
Abréviations et définitions

CHOP

Classification suisse des interventions chirurgicales

GM

German Modification

Statistique médicale

Statistique médicale des hôpitaux visée au ch. 62 de
l’annexe de l’ordonnance du 30 juin 1993 concernant
l’exécution des relevés statistiques fédéraux2

CIM-10

Classification statistique internationale des maladies et
des problèmes de santé connexes

1.2

Fichier de données médicales

Intitulé selon la statistique médicale

Variable de la statistique
médicale

Teneur

Poids à la naissance
Diagnostic principal
Complément au diagnostic principal
1er au 49e diagnostic supplémentaire

2.2.V04
4.2.V010
4.2.V020
4.2.V030, 4.2.V040 etc.
jusqu’à 4.2.V510
4.3.V010
4.3.V011

En grammes
Code CIM-10-GM
Code CIM-10-GM
Code CIM-10-GM

Traitement principal
Latéralité pour le traitement
principal

Début du traitement principal

4.3.V015

1er au 99e traitement supplémentaire 4.3.V020, 4.3.V030 etc.
jusqu’à 4.3.V1000

2

2

RS 431.012.1

Code CHOP
0 = bilatéral
1 = unilatéral droit
2 = unilatéral gauche
3 = unilatéral côté inconnu
9 = inconnu
Vide = la question ne se
pose pas
Date (avec indication
de l’heure)
Code CHOP

832.102.14

Fichiers de données pour la transmission des données
entre fournisseurs de prestations et assureurs

Intitulé selon la statistique médicale

Variable de la statistique
médicale

Teneur

Latéralité 1er au 99e traitement
supplémentaire

4.3.V021, 4.3.V031 etc.
jusqu’à 4.3.V1001

Début du 1er au 99e traitement
supplémentaire
Durée de la ventilation artificielle
Poids à l’admission
Prise en charge

4.3.V025, 4.3.V035 etc.
jusqu’à 4.3.V1005
4.4.V01
4.5.V01
2.2.V06

0 = bilatéral
1 = unilatéral droit
2 = unilatéral gauche
3 = unilatéral côté inconnu
9 = inconnu
Vide = la question ne se
pose pas
Date (avec indication de
l’heure)
Nombre d’heures
En grammes
0 = non
1 = oui
9 = inconnu

1.3

Fichier de données administratives

Intitulé selon la statistique médicale

Variable de la statistique
médicale

Teneur

Sexe

1.1.V01

Date de naissance
Age à l’admission
Date et heure d’admission
Séjour avant l’admission

1.1.V02
1.1.V03
1.2.V01
1.2.V02

1 = masculin
2 = féminin
Indication de la date
Age exact

Mode d’admission

1.2.V03

Vacances, congés administratifs
Date et heure de sortie

1.3.V04
1.5.V01

1 = domicile
2 = domicile avec soins à domicile
3 = établissement de santé non
hospitalier médicalisé
4 = établissement de santé non
hospitalier non médicalisé
5 = hôpital psychiatrique
6 = autre institution hospitalière
(soins aigus) ou maison de
naissance
8 = autre
9 = inconnu
1 = urgence (nécessité d’un traitement dans les 12 heures)
2 = annoncé, planifié
3 = naissance (enfant né
intra-muros)
4 = transfert interne
5 = transfert dans les 24 heures
8 = autre
9 = inconnu
Heures révolues

3

832.102.14

Assurance en cas de maladie et d’accidents

Intitulé selon la statistique médicale

Variable de la statistique
médicale

Teneur

Décision de sortie

1.5.V02

Séjour après la sortie

1.5.V03

1re interruption, sortie
1re interruption, réadmission
2e à 4e interruption, sortie

Réadmissions ultérieures

4.7.V01
4.7.V02
4.7.V11, 4.7.V21
resp. 4.7.V31
4.7.V12, 4.7.V22
resp. 4.7.V32
4.7.V41

1 = sur l’initiative du traitant
2 = sur l’initiative du patient
(contre l’avis du traitant)
3 = sur l’initiative d’une tierce
personne
4 = transfert interne
5 = décédé
8 = autre
9 = inconnu
1 = domicile
2 = établissement de santé non
hospitalier médicalisé
3 = établissement de santé non
hospitalier non médicalisé
4 = institution psychiatrique
5 = institution de réadaptation
6 = autre institution hospitalière
(soins aigus) ou maison de
naissance
8 = autre
9 = inconnu
0 = décédé
Date (sans heure)
Date (sans heure)
Date (sans heure)

Décision d’envoi

1.2.V04

Type de prise en charge

1.3.V01

Classe

1.3.V02

Date de naissance de la mère

2.3.V01

2e à 4e interruption, réadmission

4

Date (sans heure)
0 = (défaut), pas plus de 5 séjours
(soit 4 réadmissions)
1 = plus de 5 séjours (4 réadmissions)
1 = initiative propre, proches
2 = service de sauvetage
(ambulance, police)
3 = médecin
4 = thérapeute non médecin
8 = autre
9 = inconnu
1 = ambulatoire
3 = hospitalisation
9 = inconnu
1 = chambre commune
2 = semi-privé
3 = privé
9 = inconnu
Date (année et mois)
