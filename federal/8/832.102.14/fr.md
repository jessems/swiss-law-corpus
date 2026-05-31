---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordonnance du DFI du 20 novembre 2012 sur les fichiers de données pour la transmission des données entre fournisseurs de prestations et assureurs"
lang: "fr"
version: "2026-06-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20260601/fr/xml/fedlex-data-admin-ch-eli-cc-2012-867-20260601-fr-xml.xml"
format: "akn"
---

832.102.14

Ordonnance du DFI<br>sur les fichiers de données pour la transmission <br>des données entre fournisseurs de prestations et assureurs

du 20 novembre 2012 (État le 1<sup>er</sup> juin 2026)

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

| Désignation selon SpiGes | Variable selon SpiGes | Description |
|---|---|---|
| Poids à la naissance | geburtsgewicht | En grammes |
| Code diagnostic Classement du diagnostic | diagnose_kode diagnose_id | Code CIM-10-GM Numéro attribué au diagnostic. La catégorie 1 caractérise le diagnostic principal |
| Code de traitement ID du traitement | behandlung_chop behandlung_id | Code CHOP Numéro attribué au traitement, dans l’ordre |
| Latéralité pour le traitement | behandlung_seitigkeit | 0 = bilatéral1 = unilatéral droit2 = unilatéral gauche3 = unilatéral côté inconnu9 = inconnu Vide = la question ne se pose pas |
| Début du traitement | behandlung_beginn | Date (avec indication de l’heure) |
| Durée de la ventilation artificielle | beatmung | Nombre d’heures |
| Poids à l’admission | aufnahmegewicht | En grammes |
| Malformations congénitales | missbildungen | 0 = non1 = oui9 = inconnu |
| Justification pour le séjour à l’hôpital | – | Selon colonne «N<sup>o</sup>» de l’annexe 1*a*, ch. II, de l’ordonnance du 29 septembre 1995 sur les prestations de l’assurance des soins[^4] |
| ID du médicament | medi_id | Identificateur permettant de distinguer les médicaments |
| Code ATC du médicament | medi_atc | Code ATC des médicaments onéreux selon les directives de SwissDRG SA (ATC=*Anatomical**Therapeutic**Chemical*) |
| Indications supplémentaires | medi_zusatz | Indications supplémentaires pour les médicaments onéreux selon les directives de SwissDRG SA |
| Mode d’administration | medi_verabreichungsart | Mode d’administration des médicaments onéreux selon les directives de SwissDRG SA |
| Dosage | medi_dosis | Nombre (unité de mesure) pour les médicaments onéreux selon les directives de SwissDRG SA |
| Unité de mesure | medi_einheit | Unité de mesure pour les médicaments onéreux selon les directives de SwissDRG SA |

### 1.3 Fichier de données administratives

| Désignation selon SpiGes | Variable selon SpiGes | Description |
|---|---|---|
| Sexe | geschlecht | 1 = masculin2 = féminin |
| Date de naissance | geburtsdatum | Indication de la date |
| Âge à l’admission | alter | Âge exact |
| Âge en jours des enfants de moins d’un an | alter_U1 | Âge à l’entrée en jours |
| Date et heure d’admission | eintrittsdatum |  |
| Séjour avant l’admission | eintritt_aufenthalt | 1 = domicile2 = domicile avec soins à domicile3 = établissement de santé non hospitalier médicalisé4 = établissement de santé non hospitalier non médicalisé5 = hôpital psychiatrique, autre établissement55 = division/clinique psychiatrique, même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance66 = division/clinique de soins aigus, même établissement7 = institution d’exécution des peines8 = autre83 = clinique de réadaptation, autre établissement84 = division/clinique de réadaptation, même établissement9 = inconnu |
| Mode d’admission | eintrittsart | 1 = urgence (nécessité d’un traitement dans les 12 heures)2 = annoncé, planifié3 = naissance (enfant né lors de ce séjour stationnaire et dans cette clinique)4 = transfert interne5 = transfert dans les 24 heures[tab]6 = réhospitalisation[tab]7 = rapatriement8 = autre9 = inconnu |
| Vacances, congés administratifs | admin_urlaub | Heures révolues |
| Centre de prestations médicales principal | hauptleistungsstelle | M000 = Disciplines médicales (en général)M050 = Soins intensifsM100 = Médecine interneM200 = ChirurgieM300 = Gynécologie et obstétriqueM400 = PédiatrieM500 = Psychiatrie et psychothérapieM600 = OphtalmologieM700 = Oto-rhino-laryngologieM800 = Dermatologie et vénérologieM850 = Radiologie médicaleM900 = GériatrieM950 = Médecine physique et réadaptationM960 = Centres d’urgenceM970 = Cabinet d’urgences des médecins M990 = Autres domaines d’activités |
| Date et heure de sortie | austrittsdatum |  |
| Décision de sortie | austrittsentscheid | 1 = sur l’initiative du traitant2 = sur l’initiative du patient (contre l’avis du traitant)3 = sur l’initiative d’une tierce personne4 = transfert interne5 = décédé8 = autre9 = inconnu |
| Séjour après la sortie | austritt_aufenthalt | 1 = domicile2 = établissement de santé non hospitalier médicalisé3 = établissement de santé non hospitalier non médicalisé4 = institution psychiatrique, autre établissement44 = division/clinique psychiatrique, même établissement5 = institution de réadaptation, autre établissement55 = division/clinique de réadaptation, même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance66 = division/clinique de soins aigus, même établissement7 = institution d’exécution des peines8 = autre9 = inconnu0 = décédé |
| Début de l’épisode | episode_beginn | Date (sans heure), seulement pour séjours après interruption/réadmission (episode_art = 2) |
| Fin de l’épisode | episode_ende | Date (sans heure), seulement pour séjours après interruption/réadmission (episode_art = 2) |
| Séjour après interruption | wiedereintritt_<br>aufenthalt | 1 = domicile2 = établissement de santé non hospitalier médicalisé3 = établissement de santé non hospitalier non médicalisé4 = institution psychiatrique, dans un autre établissement44 = division/institution psychiatrique, dans le même établissement5 = institution de réadaptation, dans un autre établissement55 = division/institution de réadaptation, dans le même établissement6 = autre institution hospitalière (soins aigus) ou maison de naissance66 = division/clinique de soins aigus, dans le même établissement7 = institution d’exécution des peines8 = autre9 = inconnu |
| Durée de la grossesse en fonction des dernières menstruations | gestationsalter1 | Durée de la grossesse de la mère en fonction des dernières menstruation |
| Durée de la grossesse en fonction de l’échographie | gestationsalter2 | Durée de la grossesse de la mère en fonction de l’échographie |
| Décision d’envoi | einw_instanz | 1 = initiative propre, proches2 = service de sauvetage (ambulance, police)3 = médecin4 = thérapeute non médecin[tab]5 = services socio-médicaux[tab]6 = autorités judiciaires8 = autre9 = inconnu |
| Classe (de traitement) | liegeklasse | 1 = chambre commune2 = semi-privé3 = privé9 = inconnu |

[^1]: RS 832.102
[^2]: RS 832.10
[^3]: RS 832.102
[^4]: RS 832.112.31
