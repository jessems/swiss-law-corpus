---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordinanza del DFI del 20 novembre 2012 sugli insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni e assicuratori"
lang: "it"
version: "2026-06-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20260601/it/xml/fedlex-data-admin-ch-eli-cc-2012-867-20260601-it-xml.xml"
format: "akn"
---

832.102.14

Ordinanza del DFI<br>sugli insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni e assicuratori

del 20 novembre 2012 (Stato 1° giugno 2026)

Il Dipartimento federale dell’interno (DFI),

visto l’articolo 59*a* capoverso 1 dell’ordinanza del 27 giugno 1995[^1] sull’assicurazione malattie (OAMal),

ordina:

###### Art. 1

La struttura degli insiemi di dati di cui all’articolo 59*a* capoverso 1 OAMal è definita nell’allegato 1.

###### Art. 2

La presente ordinanza entra in vigore il 1° gennaio 2013.

Allegato

(art. 1)

# Struttura uniforme degli insiemi di dati valida in tutta la Svizzera

## 1 In generale

### 1.1 Abbreviazioni e definizioni

- CHOP Classificazione svizzera degli interventi chirurgici
- GM German Modification
- SpiGes Rilevazione dei dati dei fornitori di prestazioni ai sensi dell’articolo 59*a* della legge federale del 18 marzo 1994[^2] sull’assicurazione malattie e dell’articolo 30 dell’ordinanza del 27 giugno 1995[^3] sull’assicurazione malattie nell’ambito dell’assistenza sanitaria in caso di degenza ospedaliera
- ICD-10 Classificazione statistica internazionale delle malattie e dei problemi sanitari correlati

### 1.2 Insieme di dati medici

| Denominazione secondo SpiGes | Variabile secondo SpiGes | Descrizione |
|---|---|---|
| Peso alla nascita | geburtsgewicht | In grammi |
| Codice della diagnosi Rango della diagnosi | diagnose_kode diagnose_id | Codice ICD-10-GM Numero della diagnosi. Il rango 1 corrisponde alla diagnosi principale. |
| Codice del trattamento ID trattamento | behandlung_chop behandlung_id | Codice CHOP Numero progressivo del trattamento |
| Lateralità del trattamento | behandlung_seitigkeit | 0 = bilaterale 1 = unilaterale, destra2 = unilaterale, sinistra3 = unilaterale, lato<br>sconosciuto9 = sconosciuto Vuoto = non applicabile |
| Inizio del trattamento | behandlung_beginn | Data (con indicazione dell’ora) |
| Durata della ventilazione artificiale | beatmung | Numero di ore |
| Peso all’ammissione | aufnahmegewicht | In grammi |
| Malformazioni congenite | missbildungen | 0 = no1 = sì9 = sconosciuto |
| Motivazione della degenza in <br>ospedale | – | Secondo la colonna «N.» dell’allegato 1*a* cifra II dell’ordinanza <br>del 29 settembre 1995[^4] sulle prestazioni |
| ID medicamento | medi_id | Identificatore per distinguere i medicamenti |
| Codice ATC del medicamento | medi_atc | Codice ATC dei medicamenti molto costosi secondo le direttive di SwissDRG SA (ATC=Anatomical Therapeutic Chemical) |
| Informazioni supplementari | medi_zusatz | Informazioni supplementari per i medicamenti molto costosi secondo le direttive di SwissDRG SA |
| Modo di somministrazione | medi_verabreichungsart | Modo di somministrazione dei medicamenti molto costosi secondo le direttive di SwissDRG SA |
| Dose | medi_dosis | Quantità (unità di misura) per i medicamenti molto costosi secondo le direttive di SwissDRG SA |
| Unità di misura | medi_einheit | Unità di misura per i medicamenti molto costosi secondo le direttive di SwissDRG SA |

### 1.3 Insieme di dati amministrativi

| Denominazione secondo SpiGes | Variabile secondo SpiGes | Descrizione |
|---|---|---|
| Sesso | geschlecht | 1 = uomo2 = donna |
| Data di nascita | geburtsdatum | Indicazione della data |
| Età all’ammissione | alter | Età esatta |
| Età in giorni dei bambini sotto 1 anno | alter_U1 | Età di ammissione in giorni |
| Data e ora di ammissione | eintrittsdatum |  |
| Luogo di residenza prima <br>dell’ammissione | eintritt_aufenthalt | 1 = domicilio2 = domicilio con assistenza Spitex3 = casa di cura (comprese case per anziani medicalizzate)4 = altro istituto sanitario non ospedaliero, non medicalizzato5 = clinica psichiatrica, altro istituto55 = reparto psichiatrico / clinica psichiatrica, stesso istituto6 = altro istituto ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / ospedale acuto, stesso istituto7 = penitenziario8 = altro83 = clinica di riabilitazione, altro istituto84 = reparto di riabilitazione / clinica di riabilitazione, stesso istituto9 = sconosciuto |
| Modalità di ammissione | eintrittsart | 1 = urgenza (necessità di trattamento entro 12 ore)2 = annunciata, programmata3 = nascita (neonato nato nell’istituto)4 = trasferimento interno5 = trasferimento entro 24 ore[tab]6 = paziente ritrasferito[tab]7 = rimpatrio8 = altro9 = sconosciuto |
| Congedo amministrativo <br>e vacanze | admin_urlaub | Ore intere |
| Centro di prestazione medica <br>principale | hauptleistungsstelle | M000 = specializzazioni mediche (in generale)M050 = cure intenseM100 = medicina internaM200 = chirurgiaM300 = ginecologia e ostetriciaM400 = pediatriaM500 = psichiatria e psicoterapiaM600 = oftalmologiaM700 = otorinolaringoiatriaM800 = dermatologia e venereologiaM850 = radiologia M900 = geriatriaM950 = medicina fisica e riabilitazioneM960 = centro di pronto soccorsoM970 = studio medico d’urgenzaM990 = altri settori di attività |
| Data e ora della dimissione | austrittsdatum |  |
| Decisione della dimissione | austrittsentscheid | 1 = su iniziativa del curante2 = su iniziativa del paziente (contro il parere del curante)3 = su iniziativa di terzi4 = trasferimento interno5 = decesso8 = altro9 = sconosciuto |
| Residenza dopo la dimissione | austritt_aufenthalt | 1 = domicilio2 = casa di cura (comprese case per anziani medicalizzate)3 = altro istituto sanitario non ospedaliero, non medicalizzato4 = clinica psichiatrica, altro istituto44 = reparto psichiatrico / clinica psichiatrica, stesso istituto5 = clinica di riabilitazione, altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, stesso istituto6 = altro istituto ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / ospedale acuto, stesso istituto7 = penitenziario8 = altro9 = sconosciuto0 = decesso |
| Inizio dell’episodio | episode_beginn | Data (senza l’ora), solo per dimissioni intermedie / riammissioni (episode_art = 2) |
| Fine dell’episodio | episode_ende | Data (senza l’ora), solo per dimissioni intermedie / riammissioni (episode_art = 2) |
| Luogo di residenza dopo la <br>dimissione intermedia | wiedereintritt aufenthalt | 1 = domicilio2 = casa di cura (comprese case per anziani medicalizzate)3 = altro istituto sanitario non ospedaliero, non medicalizzato4 = clinica psichiatrica, altro istituto44 = reparto psichiatrico / clinica psichiatrica, stesso istituto5 = clinica di riabilitazione, altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, stesso istituto6 = altro istituto ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / ospedale acuto, stesso istituto7 = penitenziario8 = altro9 = sconosciuto |
| Età di gestazione, mestruazione | gestationsalter1 | Età di gestazione della madre, mestruazione |
| Età di gestazione, ecografia | gestationsalter2 | [tab]Età di gestazione, ecografia |
| Istanza ricoverante | einw_instanz | 1 = paziente stesso, familiare2 = servizio di soccorso (ambulanza, polizia)3 = medico4 = terapista non medico5 = servizio sociosanitario6 = autorità giudiziarie8 = altro9 = sconosciuto |
| Classe di degenza | liegeklasse | 1 = comune2 = semiprivata3 = privata9 = sconosciuto |

[^1]: RS 832.102
[^2]: RS 832.10
[^3]: RS 832.102
[^4]: RS 832.112.31
