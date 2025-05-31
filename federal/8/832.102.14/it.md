---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordinanza del DFI del 20 novembre 2012 sugli insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni e assicuratori"
lang: "it"
version: "2025-06-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20250601/it/xml/fedlex-data-admin-ch-eli-cc-2012-867-20250601-it-xml.xml"
format: "akn"
---

832.102.14

Ordinanza del DFI<br>sugli insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni e assicuratori

del 20 novembre 2012 (Stato 1° giugno 2025)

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

| Denominazione | Variabile della statistica medica | Contenuto |
|---|---|---|
| Peso alla nascita | 2.2.V04 | In grammi |
| Diagnosi principale | 4.2.V010 | Codice ICD-10-GM |
| Complemento alla diagnosi principale | 4.2.V020 | Codice ICD-10-GM |
| 1<sup>a</sup> – 49<sup>a</sup> diagnosi secondaria | 4.2.V030, 4.2.V040 ecc. fino a 4.2.V510 | Codice ICD-10-GM |
| Trattamento principale | 4.3.V010 | Codice CHOP |
| Lateralità del trattamento principale | 4.3.V011 | 0 = da ambo i lati 1 = unilaterale a destra 2 = unilaterale a sinistra 3 = unilaterale, lato <br> sconosciuto 9 = sconosciuto vuoto = non applicabile |
| Inizio del trattamento principale | 4.3.V015 | Data (con indicazione dell’ora) |
| 1° – 99° trattamento secondario | 4.3.V020, 4.3.V030 ecc. fino a 4.3.V1000 | Codice CHOP |
| 1° – 99° trattamento secondario, lateralità | 4.3.V021, 4.3.V031 ecc. fino a 4.3.V1001 | 0 = da ambo i lati 1 = unilaterale a destra 2 = unilaterale a sinistra 3 = unilaterale, lato <br> sconosciuto 9 = sconosciuto vuoto = non applicabile |
| 1° – 99° trattamento secondario, inizio | 4.3.V025, 4.3.V035 ecc. fino a 4.3.V1005 | Data (con indicazione dell’ora) |
| Durata della respirazione artificiale | 4.4.V01 | Numero di ore |
| Peso all’ammissione | 4.5.V01 | In grammi |
| Chiarimento garante | 2.2.V06 | 0 = no 1 = sì 9 = sconosciuto |
| Motivazione della degenza in ospedale | – | Secondo la colonna «N.» dell’allegato 1*a* cifra II dell’ordinanza del 29 settembre 1995[^4] sulle prestazioni |

### 1.3 Insieme di dati amministrativi

| Denominazione | Variabile della<br>statistica medica | Descrizione |
|---|---|---|
| Sesso | 1.1.V01 | 1 = uomo2 = donna |
| Data di nascita | 1.1.V02 | Indicazione della data |
| Età all’ammissione | 1.1.V03 | Età esatta |
| Data e ora di ammissione | 1.2.V01 |  |
| Luogo di soggiorno prima <br>dell’ammissione | 1.2.V02 | 1 = domicilio2 = domicilio con assistenza Spitex3 = casa di cura4 = casa per anziani, altro stabilimento sanitario non ospedaliero5 = clinica psichiatrica, altro istituto55 = reparto psichiatrico / clinica psichiatrica, stesso istituto6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / ospedale acuto, stesso istituto7 = penitenziario8 = altro83 = clinica di riabilitazione, altro istituto84 = reparto di riabilitazione / clinica di riabilitazione, stesso istituto9 = sconosciuto |
| Genere di ricovero | 1.2.V03 | 1 = urgenza (necessità di trattamento entro 12 ore)2 = annunciato, pianificato3 = parto (bambino nato nello stabilimento)4 = trasferimento interno5 = trasferimento entro 24 ore8 = altro9 = sconosciuto |
| Congedo amministrativo e vacanze | 1.3.V04 | Ore complete |
| Centro di costo principale | 1.4.V01 | M000 = specializzazioni mediche (in generale)M050 = medicina intensivaM100 = medicina internaM200 = chirurgiaM300 = ginecologia e ostetriciaM400 = pediatriaM500 = psichiatria e psicoterapiaM600 = oftalmologiaM700 = otorinolaringoiatriaM800 = dermatologia e venereologiaM850 = radiologia medicaM900 = geriatriaM950 = medicina fisica e riabilitazioneM960 = centro di pronto soccorsoM970 = ambulatorio medico d’urgenzaM990 = altri ambiti di attività |
| Data e ora di uscita | 1.5.V01 |  |
| Decisione dell’uscita | 1.5.V02 | 1 = su iniziativa del responsabile del trattamento2 = su iniziativa del paziente (contro il parere del responsabile del trattamento)3 = su iniziativa di terzi4 = trasferimento interno5 = defunto8 = altro9 = sconosciuto |
| Destinazione dopo l’uscita | 1.5.V03 | 1 = domicilio2 = casa di cura3 = casa per anziani, altro stabilimento sanitario non ospedaliero4 = clinica psichiatrica, altro istituto44 = reparto psichiatrico / clinica psichiatrica, stesso istituto5 = clinica di riabilitazione, altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, stesso istituto6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / ospedale acuto, stesso istituto7 = penitenziario8 = altro9 = sconosciuto0 = decesso |
| 1<sup>a</sup> uscita intermedia | 4.7.V01 | Data (senza l’ora) |
| 1<sup>a</sup> riammissione | 4.7.V02 | Data (senza l’ora) |
| 2<sup>a</sup>–4<sup>a</sup> uscita intermedia | 4.7.V11, 4.7.V21 risp. 4.7.V31 | Data (senza l’ora) |
| 2<sup>a</sup>–4<sup>a</sup> riammissione | 4.7.V12, 4.7.V22 risp. 4.7.V32 | Data (senza l’ora) |
| Altre riammissioni | 4.7.V41 | 0 = (default) non più di cinque degenze o quattro riammissioni1 = più di cinque degenze o quattro riammissioni |
| Età di gestazione | 4.8.V16 | Codificato |
| Luogo di soggiorno dopo 1<sup>a</sup> uscita intermedia | 4.8.V17 | 1 = domicilio2 = casa di cura3 = casa per anziani, altro stabilimento sanitario non ospedaliero4 = clinica psichiatrica, in un altro istituto44 = reparto psichiatrico / clinica psichiatrica, nello stesso istituto5 = clinica di riabilitazione, in un altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, nello stesso istituto6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / clinica acuta, nello stesso istituto7 = penitenziario8 = altro9 = sconosciuto0 = decesso |
| Luogo di soggiorno dopo 2<sup>a</sup> uscita intermedia | 4.8.V18 | 1 = domicilio2 = casa di cura3 = casa per anziani, altro stabilimento sanitario non ospedaliero4 = clinica psichiatrica, in un altro istituto44 = reparto psichiatrico / clinica psichiatrica, nello stesso istituto5 = clinica di riabilitazione, in un altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, nello stesso istituto6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / clinica acuta, nello stesso istituto7 = penitenziario8 = altro9 = sconosciuto0 = decesso |
| Luogo di soggiorno dopo 3<sup>a</sup> uscita intermedia | 4.8.V19 | 1 = domicilio2 = casa di cura3 = casa per anziani, altro stabilimento sanitario non ospedaliero4 = clinica psichiatrica, in un altro istituto44 = reparto psichiatrico / clinica psichiatrica, nello stesso istituto5 = clinica di riabilitazione, in un altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, nello stesso istituto6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / clinica acuta, nello stesso istituto7 = penitenziario8 = altro9 = sconosciuto0 = decesso |
| Luogo di soggiorno dopo 4<sup>a</sup> uscita intermedia | 4.8.V20 | 1 = domicilio2 = casa di cura3 = casa per anziani, altro stabilimento sanitario non ospedaliero4 = clinica psichiatrica, in un altro istituto44 = reparto psichiatrico / clinica psichiatrica, nello stesso istituto5 = clinica di riabilitazione, in un altro istituto55 = reparto di riabilitazione / clinica di riabilitazione, nello stesso istituto6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti66 = reparto acuto / clinica acuta, nello stesso istituto7 = penitenziario8 = altro9 = sconosciuto0 = decesso |
| Istanza ricoverante | 1.2.V04 | 1 = paziente stesso, familiare2 = servizio di soccorso (ambulanza, polizia)3 = medico4 = terapista non medico8 = altro9 = sconosciuto |
| Genere di trattamento | 1.3.V01 | 1 = ambulatoriale3 = stazionario9 = sconosciuto |
| Classe | 1.3.V02 | 1 = comune2 = semiprivata3 = privata9 = sconosciuto |
| Data di nascita della madre | 2.3.V01 | Indicazione della data (anno e mese) |

[^1]: RS 832.102
[^2]: RS 832.10
[^3]: RS 832.102
[^4]: RS 832.112.31
