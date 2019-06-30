---
jurisdiction: "CH"
sr: "832.102.14"
eli: "https://fedlex.data.admin.ch/eli/cc/2012/867"
title: "Ordinanza del DFI del 20 novembre 2012 sugli insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni e assicuratori"
lang: "it"
version: "2019-07-01"
source: "https://fedlex.data.admin.ch/filestore/fedlex.data.admin.ch/eli/cc/2012/867/20190701/it/pdf-a/fedlex-data-admin-ch-eli-cc-2012-867-20190701-it-pdf-a.pdf"
format: "pdf"
---

832.102.14
Ordinanza del DFI
sugli insiemi di dati per la trasmissione dei dati tra fornitori
di prestazioni e assicuratori
del 20 novembre 2012 (Stato 1° luglio 2019)

Il Dipartimento federale dell’interno (DFI),
visto l’articolo 59a capoverso 1 dell’ordinanza del 27 giugno 19951
sull’assicurazione malattie (OAMal),
ordina:

Art. 1
La struttura degli insiemi di dati di cui all’articolo 59a capoverso 1 OAMal è definita nell’allegato 1.
Art. 2
La presente ordinanza entra in vigore il 1° gennaio 2013.

RU 2012 7159
1
RS 832.102

1

832.102.14

Assicurazione contro le malattie e gli infortuni

Allegato2
(art. 1)

Struttura uniforme degli insiemi di dati valida in tutta
la Svizzera
1
1.1

In generale
Abbreviazioni e definizioni

CHOP

Classificazione svizzera degli interventi chirurgici

GM

German Modification

Statistica medica

Statistica medica degli stabilimenti ospedalieri di cui al
numero 62 dell’allegato dell’ordinanza del 30 giugno
19933 sull’esecuzione di rilevazioni statistiche federali

ICD-10

Classificazione statistica internazionale delle malattie e
dei problemi sanitari correlati

1.2

Insieme di dati medici

Denominazione

Variabile della statistica medica Contenuto

Peso alla nascita
Diagnosi principale
Complemento alla diagnosi principale
1a – 49a diagnosi secondaria
Trattamento principale
Lateralità del trattamento principale

2.2.V04
4.2.V010
4.2.V020
4.2.V030, 4.2.V040 ecc.
fino a 4.2.V510
4.3.V010
4.3.V011

Inizio del trattamento principale

4.3.V015

1° – 99° trattamento secondario

4.3.V020, 4.3.V030 ecc.
fino a 4.3.V1000
4.3.V021, 4.3.V031 ecc.
fino a 4.3.V1001

1° – 99° trattamento secondario,
lateralità

2

3

2

In grammi
Codice ICD-10-GM
Codice ICD-10-GM
Codice ICD-10-GM
Codice CHOP
0 = da ambo i lati
1 = unilaterale a destra
2 = unilaterale a sinistra
3 = unilaterale, lato
sconosciuto
9 = sconosciuto
vuoto = non applicabile
Data (con indicazione
dell’ora)
Codice CHOP
0 = da ambo i lati
1 = unilaterale a destra
2 = unilaterale a sinistra

Aggiornato dal n. I dell’O del DFI del 25 ott. 2017 (RU 2017 6341), dall’all. dell’O del
DFI del 30 nov. 2018 (RU 2018 5085) e dal n. III dell’O del DFI del 6 giu. 2019, in
vigore dal 1° lug. 2019 (RU 2019 1931).
RS 431.012.1

Insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni
e assicuratori. O del DFI

Denominazione

Variabile della statistica medica Contenuto

1° – 99° trattamento secondario, inizio 4.3.V025, 4.3.V035 ecc.
fino a 4.3.V1005
Durata della respirazione artificiale
4.4.V01
Peso all’ammissione
4.5.V01
Chiarimento garante
2.2.V06
Motivazione della degenza in ospedale –

1.3

3 = unilaterale, lato
sconosciuto
9 = sconosciuto
vuoto = non applicabile
Data (con indicazione
dell’ora)
Numero di ore
In grammi
0 = no
1 = sì
9 = sconosciuto
1-994

Insieme di dati amministrativi

Denominazione

Variabile della
statistica medica

Descrizione

Sesso

1.1.V01

Data di nascita
Età all’ammissione
Data e ora di ammissione
Luogo di soggiorno prima
dell’ammissione

1.1.V02
1.1.V03
1.2.V01
1.2.V02

1 = uomo
2 = donna
Indicazione della data
Età esatta

Genere di ricovero

1.2.V03

Congedo amministrativo e
vacanze

1.3.V04

4

832.102.14

1 = domicilio
2 = domicilio con assistenza Spitex
3 = casa di cura
4 = casa per anziani, altro stabilimento
sanitario non ospedaliero
5 = clinica psichiatrica
6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti
8 = altro
9 = sconosciuto
1 = urgenza (necessità di trattamento
entro 12 ore)
2 = annunciato, pianificato
3 = parto (bambino nato nello stabilimento)
4 = trasferimento interno
5 = trasferimento entro 24 ore
8 = altro
9 = sconosciuto
Ore complete

Secondo l’all. 1a OPre cifra II. Criteri a favore di un’esecuzione stazionaria
(RS 832.112.31).

3

832.102.14

Assicurazione contro le malattie e gli infortuni

Denominazione

Variabile della
statistica medica

Descrizione

Centro di costo principale

1.4.V01

M000 = specializzazioni mediche
(in generale)
M050 = medicina intensiva
M100 = medicina interna
M200 = chirurgia
M300 = ginecologia e ostetricia
M400 = pediatria
M500 = psichiatria e psicoterapia
M600 = oftalmologia
M700 = otorinolaringoiatria
M800 = dermatologia e venereologia
M850 = radiologia medica
M900 = geriatria
M950 = medicina fisica e riabilitazione
M960 = centro di pronto soccorso
M970 = ambulatorio medico d’urgenza
M990 = altri ambiti di attività

Data e ora di uscita
Decisione dell’uscita

1.5.V01
1.5.V02

Destinazione dopo l’uscita

1a uscita intermedia
1a riammissione
2a – 4a uscita intermedia
2a – 4a riammissione
Altre riammissioni

4

1 = su iniziativa del responsabile del
trattamento
2 = su iniziativa del paziente (contro il
parere del responsabile del trattamento)
3 = su iniziativa di terzi
4 = trasferimento interno
5 = defunto
8 = altro
9 = sconosciuto
1.5.V03
1 = domicilio
2 = casa di cura
3 = casa per anziani, altro stabilimento
sanitario non ospedaliero
4 = clinica psichiatrica
5 = clinica di riabilitazione
6 = altro stabilimento ospedaliero (ospedale acuto) o casa per partorienti
8 = altro
9 = sconosciuto
0 = decesso
4.7.V01
Data (senza l’ora)
4.7.V02
Data (senza l’ora)
4.7.V11, 4.7.V21 Data (senza l’ora)
risp. 4.7.V31
4.7.V12, 4.7.V22 Data (senza l’ora)
risp. 4.7.V32
4.7.V41
0 = (default) non più di cinque degenze
o quattro riammissioni
1 = più di cinque degenze o quattro
riammissioni

Insiemi di dati per la trasmissione dei dati tra fornitori di prestazioni
e assicuratori. O del DFI

832.102.14

Denominazione

Variabile della
statistica medica

Descrizione

Istanza ricoverante

1.2.V04

Genere di trattamento

1.3.V01

Classe

1.3.V02

Data di nascita della madre

2.3.V01

1 = paziente stesso, familiare
2 = servizio di soccorso (ambulanza,
polizia)
3 = medico
4 = terapista non medico
8 = altro
9 = sconosciuto
1 = ambulatoriale
3 = stazionario
9 = sconosciuto
1 = comune
2 = semiprivata
3 = privata
9 = sconosciuto
Indicazione della data (anno e mese)

5

832.102.14

6

Assicurazione contro le malattie e gli infortuni
