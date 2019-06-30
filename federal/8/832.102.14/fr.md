---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordonnance du DFI du 20 novembre 2012 sur les fichiers de données pour la transmission des données entre fournisseurs de prestations et assureurs"
lang: "fr"
version: "2019-07-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20190701/fr/pdf-a/fedlex-data-admin-ch-eli-cc-2012-867-20190701-fr-pdf-a.pdf"
format: "pdf"
---

832.102.14
Ordonnance du DFI
sur les fichiers de données pour la transmission
des données entre fournisseurs de prestations et assureurs
du 20 novembre 2012 (Etat le 1er juillet 2019)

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

Annexe2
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

Statistique médicale Statistique médicale des hôpitaux visée au ch. 62 de l’annexe
de l’ordonnance du 30 juin 1993 concernant l’exécution des relevés statistiques fédéraux3
CIM-10

1.2

Classification statistique internationale des maladies et des
problèmes de santé connexes

Fichier de données médicales

Intitulé

Variable de la statistique
médicale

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
Traitement principal
Latéralité pour le traitement principal 4.3.V011

Début du traitement principal

4.3.V015

1er au 99e traitement supplémentaire 4.3.V020, 4.3.V030 etc.
jusqu’à 4.3.V1000
4.3.V021, 4.3.V031 etc.
Latéralité 1er au 99e traitement
supplémentaire
jusqu’à 4.3.V1001

2

3

2

Teneur

En grammes
Code CIM-10-GM
Code CIM-10-GM
Code CIM-10-GM
Code CHOP
0 = bilatéral
1 = unilatéral droit
2 = unilatéral gauche
3 = unilatéral côté inconnu
9 = inconnu
Vide = la question ne se
pose pas
Date (avec indication de
l’heure)
Code CHOP
0 = bilatéral
1 = unilatéral droit
2 = unilatéral gauche
3 = unilatéral côté inconnu
9 = inconnu

Mise à jour selon le ch. I de l’O du DFI du 25 oct. 2017 (RO 2017 6341), l’annexe de
l’O du DFI du 30 nov. 2018 (RO 2018 5085) et le ch. III de l’O du DFI du 6 juin 2019, en
vigueur depuis le 1er juil. 2019 (RO 2019 1931).
RS 431.012.1

832.102.14

Fichiers de données pour la transmission des données
entre fournisseurs de prestations et assureurs. O du DFI

Intitulé

Variable de la statistique
médicale

Teneur

Début du 1er au 99e traitement supplémentaire
Durée de la ventilation artificielle
Poids à l’admission
Prise en charge

4.3.V025, 4.3.V035 etc.
jusqu’à 4.3.V1005
4.4.V01
4.5.V01
2.2.V06

Vide = la question ne se
pose pas
Date (avec indication de
l’heure)
Nombre d’heures
En grammes
0 = non
1 = oui
9 = inconnu

Justification pour le séjour
à l’hôpital

–

1-994

1.3

Fichier de données administratives

Intitulé

Variable
de la statistique
médicale

Teneur

Sexe

1.1.V01

Date de naissance
Âge à l’admission
Date et heure d’admission
Séjour avant l’admission

1.1.V02
1.1.V03
1.2.V01
1.2.V02

1 = masculin
2 = féminin
Indication de la date
Âge exact

Mode d’admission

1.2.V03

Vacances, congés administratifs 1.3.V04

4

1 = domicile
2 = domicile avec soins à domicile
3 = établissement de santé non hospitalier médicalisé
4 = établissement de santé non hospitalier non médicalisé
5 = hôpital psychiatrique
6 = autre institution hospitalière (soins
aigus) ou maison de naissance
8 = autre
9 = inconnu
1 = urgence (nécessité d’un traitement
dans les 12 heures)
2 = annoncé, planifié
3 = naissance (enfant né intra-muros)
4 = transfert interne
5 = transfert dans les 24 heures
8 = autre
9 = inconnu
Heures prises

Selon l’annexe 1a OPAS, ch. II. Critères à satisfaire pour un traitement en milieu
hospitalier (RS 832.112.31).

3

832.102.14

Assurance en cas de maladie et d’accidents

Intitulé

Variable
de la statistique
médicale

Teneur

Centre de prise en charge
des coûts

1.4.V01

M000 = Disciplines médicales
(en général)
M050 = Soins intensifs
M100 = Médecine interne
M200 = Chirurgie
M300 = Gynécologie et obstétrique
M400 = Pédiatrie
M500 = Psychiatrie et psychothérapie
M600 = Ophtalmologie
M700 = Oto-rhino-laryngologie
M800 = Dermatologie et vénérologie
M850 = Radiologie médicale
M900 = Gériatrie
M950 = Médecine physique et réadaptation
M960 = Centres d’urgence
M970 = Cabinet d’urgences des médecins
M990 = Autres domaines d’activités

Date et heure de sortie
Décision de sortie

1.5.V01
1.5.V02

1 = sur l’initiative du traitant
2 = sur l’initiative du patient (contre
l’avis du traitant )
3 = sur l’initiative d’une tierce personne
4 = transfert interne
5 = décédé
8 = autre
9 = inconnu
Séjour après la sortie
1.5.V03
1 = domicile
2 = établissement de santé non hospitalier médicalisé
3 = établissement de santé non hospitalier non médicalisé
4 = institution psychiatrique
5 = institution de réadaptation
6 = autre institution hospitalière (soins
aigus) ou maison de naissance
8 = autre
9 = inconnu
0 = décédé
4.7.V01
Date (sans heure)
1re interruption, sortie
1re interruption, réadmission
4.7.V02
Date (sans heure)
4.7.V11, 4.7.V21 Date (sans heure)
2e à 4e interruption, sortie
resp. 4.7.V31
2e à 4e interruption, réadmission 4.7.V12, 4.7.V22 Date (sans heure)
resp. 4.7.V32
Réadmissions ultérieures
4.7.V41
0 = (défaut), pas plus de 5 séjours
(soit 4 réadmissions)
1 = plus de 5 séjours (4 réadmissions)

4

Fichiers de données pour la transmission des données
entre fournisseurs de prestations et assureurs. O du DFI

832.102.14

Intitulé

Variable
de la statistique
médicale

Teneur

Décision d’envoi

1.2.V04

Type de prise en charge

1.3.V01

Classe

1.3.V02

Date de naissance de la mère

2.3.V01

1 = initiative propre, proches
2 = service de sauvetage (ambulance,
police)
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

5

832.102.14

6

Assurance en cas de maladie et d’accidents
