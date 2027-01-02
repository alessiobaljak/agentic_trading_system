# Prova 81: il giudizio sul 2021-2024

Calcolato da un ricercatore diverso da chi ha cercato, sulle tre ricette congelate (salvataggio `489a36a9`). Niente è stato cambiato. Il 2025-2026 non è stato letto.

## Controlli fatti PRIMA del lancio (scritti il 2027-01-02T13:52:04Z)

**Impronte.** `ricette.py`, `base.py`, `conto.py`, `coppie_giuste.py` coincidono con `giudizi.json`.

**Sguardo in avanti, letto nel codice.** Nessun errore trovato.

| Dato o passaggio | Che cosa fa il programma | Esito |
|---|---|---|
| Borsa americana | chiusure fino al giorno di calendario prima; le date combaciano con l'indice a un minuto ogni anno 2016-2024 (legame nello stesso giorno 0,95-1,00; sul giorno accanto non positivo in modo utile) | a posto |
| Sondaggi economici | somma fino al giorno prima; la sorpresa si divide per la media delle sole uscite precedenti | a posto |
| Posizioni dei fondi | fotografia del martedì usata dal martedì dopo; ritardi del 2019 e del 2023 rispettati | a posto |
| Cambi della Banca centrale europea | valore del giorno prima | a posto |
| Modello che si riallena | a ogni riallenamento usa solo esiti che finiscono almeno due giorni prima | a posto |
| Calendario dei giorni | feste fisse di Londra, note in anticipo | a posto (vedi sotto) |
| Scelta delle coppie | ogni giorno usa solo la quota di oggi e le coppie di ieri; costi tondi fissi | a posto |
| Covarianze e volatilità | medie pesate sul passato, fino al prezzo delle 16:09 di Londra | a posto |
| Segnale e scambio | segnale: chiusura del minuto prima delle 16:10 di Londra; scambio: apertura del primo minuto da allora, entro 5 minuti | a posto |

**Prova di taglio.** Le quote delle tre ricette calcolate con i dati fermati al 31 dicembre 2022 sono identiche (differenza massima 0) a quelle calcolate con i dati fino al 2024, su tutti i 1.817 giorni comuni. Nessun avviso di dati mancanti.

**Spese di `forex/README.md`.** Differenza con commissione (`spese.differenza` all'ora vera, tutta sull'acquisto), scarto a ogni ordine, interessi della notte con notte tripla e margine nei due versi, conversione in dollari al momento, conto da 10.000 $ con taglie da 1.000, quote al massimo 4,6 volte: ci sono. Spesa per 3: nessuno scambio cade nelle finestre elencate. Ordini in attesa, lira turca ed emergenti: non usati.

**Cose piccole trovate, non corrette (non rendono falso il conto).**
1. Il segnale e lo scambio sono quasi nello stesso istante: si presume che il calcolo e l'ordine non chiedano tempo.
2. Le feste spostate o straordinarie di Londra non ci sono (8 maggio 2020, giugno 2022, 19 settembre 2022, 8 maggio 2023). `AMBIGUITA.md` dice che non cadono a fine mese: il 30 maggio 2022 però il programma lo tratta da festa ed era un giorno lavorativo a ridosso della fine del mese. Non è uno sguardo in avanti.
3. Posizioni dei fondi e calendario economico sono le copie di oggi (con eventuali correzioni e con l'importanza dei dati assegnata da chi ha raccolto il calendario), non quelle viste allora.
4. `dati.pulisci` (strumento comune) toglie i prezzi isolati guardando anche i 5 minuti dopo.
5. Una posizione venduta ancora aperta alla fine non ha pagato il riacquisto.
6. L'esame intero comprende il 2016-2020, dove le ricette sono state cercate: quella parte non è una prova indipendente. Il solo pezzo pulito è il 2021-2024.

**Nota sul blocco delle prove indipendenti.** Una lettura è stata fermata perché avevo scritto il percorso della mia prova in forma breve; l'ho rifatta con il percorso intero (solo file di questa prova). Inoltre il primo comando ha mostrato `forex/ricerca/aperture.json`, che contiene una riga su un'altra prova: non l'ho usata (il programma era già congelato).

## Risultato (scritto dopo il lancio, 2 gennaio 2027, circa 14:00 UTC)

Nessuna ricetta passa, né l'esame sul 2016-2024 né il giudizio sul 2021-2024.

**Controllo del 2016-2020.** Per tutte e tre la serie e il diario di ogni giorno rifatti sono identici a quelli messi da parte (1.297 giorni, differenza massima 0); le operazioni chiuse nel 2016-2020 sono identiche (1.385, 386, 389). Cambiano solo le 10, 3 e 11 ancora aperte a fine 2020, che ora hanno un seguito.

## Righe esatte

| Ricetta | Esame 2016-2024 (`scritta`, 3 versioni) | Giudizio 2021-2024 (`motivi`) |
|---|---|---|
| 1 | esame intero: no (anni in perdita 2021, 2022, 2023) | no: ['anni in perdita 2021, 2022, 2023', 'probabilità 0,13 sotto 0,95'] |
| 2 | esame intero: no (anni in perdita 2022, 2023, 2024; t robusto 2.72 sotto 3) | no: ['anni in perdita 2022, 2023, 2024', 'probabilità 0,13 sotto 0,95'] |
| 3 | esame intero: no (anni in perdita 2021, 2022, 2023; t robusto 2.80 sotto 3) | no: ['anni in perdita 2021, 2022, 2023', 'probabilità 0,59 sotto 0,95'] |

| Condizione | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| Netto l'anno 2016-2024 (%) | 20,9 | 16,0 | 13,7 |
| t robusto 2016-2024 | 3,35 | 2,72 | 2,80 |
| Probabilità 2016-2024 | 0,995 | 0,976 | 0,975 |
| Sharpe 2016-2024 | 1,27 | 1,04 | 0,94 |
| Discesa più grande (%) | -56,2 | -50,2 | -35,3 |
| Mesi in guadagno su 100 | 67,6 | 64,8 | 60,2 |
| Netto l'anno 2021-2024 (%) | -10,5 | -10,4 | 0,5 |
| Sharpe 2021-2024 | -0,58 | -0,59 | 0,11 |
| t robusto 2021-2024 | -1,11 | -1,10 | 0,22 |
| Probabilità 2021-2024 | 0,132 | 0,133 | 0,588 |

Il t e la probabilità sul 2016-2024 sono alti solo grazie al 2016-2020, dove le ricette sono state cercate.

## Anno per anno

Netto e, fra parentesi, guadagno di solo prezzo prima di tutte le spese (differenza, scarto, interessi), in %.

| Anno | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| 2016 | 43,7 (47,9) | 31,2 (33,6) | 16,7 (18,4) |
| 2017 | 96,3 (103,5) | 70,3 (73,2) | 40,9 (45,4) |
| 2018 | 57,9 (64,4) | 35,4 (38,5) | 50,7 (55,4) |
| 2019 | 37,5 (43,0) | 36,7 (39,9) | 16,2 (19,5) |
| 2020 | 39,8 (46,6) | 42,6 (46,6) | 7,8 (11,3) |
| 2021 | -0,2 (4,9) | 3,7 (6,9) | -5,3 (-1,5) |
| 2022 | -37,1 (-34,2) | -31,9 (-30,1) | -15,9 (-13,8) |
| 2023 | -11,6 (-7,7) | -6,8 (-4,6) | -4,2 (-0,9) |
| 2024 | 15,4 (22,2) | -2,0 (0,5) | 33,9 (42,4) |

### Ricetta 1

| Anno | netto % | discesa % | mesi in guadagno su 100 | operazioni | per operazione prima / dopo (centesimi di percento) | differenza % | scarto % | interessi incassati / pagati % | leva media / massima all'apertura | differenza doppia % | un giorno di ritardo % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 43,7 | -7,0 | 67 | 249 | 64,1 / 59,7 | -1,5 | -0,4 | 0,4 / -1,4 | 1,9 / 4,67 | 41,2 | 26,3 |
| 2017 | 96,3 | -4,8 | 100 | 259 | 75,0 / 69,2 | -2,0 | -0,4 | 0,8 / -2,0 | 2,9 / 4,74 | 92,6 | 43,9 |
| 2018 | 57,9 | -5,5 | 92 | 298 | 53,5 / 47,9 | -2,2 | -0,5 | 1,3 / -2,6 | 3,0 / 4,71 | 54,5 | 47,5 |
| 2019 | 37,5 | -8,0 | 83 | 287 | 31,2 / 25,5 | -2,1 | -0,5 | 1,7 / -3,0 | 2,9 / 4,66 | 34,4 | 43,1 |
| 2020 | 39,8 | -11,4 | 83 | 302 | 24,7 / 17,7 | -2,2 | -0,5 | 0,2 / -2,2 | 2,7 / 4,63 | 36,9 | 29,1 |
| 2021 | -0,2 | -17,4 | 42 | 305 | 8,9 / 1,9 | -2,2 | -0,5 | 0,1 / -2,4 | 2,8 / 4,63 | -2,5 | -4,0 |
| 2022 | -37,1 | -42,0 | 33 | 277 | -31,7 / -38,3 | -2,6 | -0,4 | 0,9 / -2,3 | 2,6 / 4,64 | -38,7 | -20,0 |
| 2023 | -11,6 | -26,3 | 50 | 276 | 9,0 / 2,8 | -2,1 | -0,5 | 1,8 / -3,4 | 2,8 / 4,68 | -13,2 | 3,6 |
| 2024 | 15,4 | -11,0 | 58 | 328 | 28,8 / 21,9 | -2,4 | -0,6 | 1,9 / -4,6 | 3,0 / 4,68 | 13,5 | 10,0 |

### Ricetta 2

| Anno | netto % | discesa % | mesi in guadagno su 100 | operazioni | per operazione prima / dopo (centesimi di percento) | differenza % | scarto % | interessi incassati / pagati % | leva media / massima all'apertura | differenza doppia % | un giorno di ritardo % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 31,2 | -9,9 | 67 | 87 | 38,9 / 36,0 | -0,9 | -0,3 | 0,1 / -0,7 | 0,9 / 3,64 | 30,1 | 15,5 |
| 2017 | 70,3 | -5,4 | 92 | 74 | 53,9 / 51,9 | -1,1 | -0,3 | 0,5 / -0,7 | 1,2 / 4,60 | 68,8 | 22,6 |
| 2018 | 35,4 | -6,6 | 67 | 78 | 34,8 / 32,2 | -1,4 | -0,4 | 1,1 / -1,6 | 1,4 / 4,65 | 33,6 | 22,9 |
| 2019 | 36,7 | -5,9 | 83 | 72 | 34,4 / 32,5 | -1,5 | -0,4 | 1,7 / -2,2 | 1,7 / 4,65 | 34,6 | 40,0 |
| 2020 | 42,6 | -9,8 | 83 | 78 | 30,5 / 27,3 | -1,3 | -0,4 | 0,2 / -1,2 | 1,3 / 4,62 | 40,6 | 27,5 |
| 2021 | 3,7 | -17,7 | 67 | 78 | 4,2 / 1,4 | -1,5 | -0,5 | 0,0 / -1,1 | 1,6 / 4,63 | 2,3 | -0,3 |
| 2022 | -31,9 | -36,7 | 33 | 72 | -48,3 / -51,7 | -1,4 | -0,3 | 0,4 / -1,3 | 1,3 / 4,62 | -32,8 | -14,6 |
| 2023 | -6,8 | -23,7 | 42 | 72 | -12,5 / -14,8 | -1,2 | -0,3 | 0,9 / -1,6 | 1,3 / 4,55 | -8,0 | 10,1 |
| 2024 | -2,0 | -15,3 | 50 | 81 | -2,4 / -4,8 | -1,5 | -0,4 | 1,3 / -1,9 | 1,6 / 4,65 | -3,5 | -7,0 |

### Ricetta 3

| Anno | netto % | discesa % | mesi in guadagno su 100 | operazioni | per operazione prima / dopo (centesimi di percento) | differenza % | scarto % | interessi incassati / pagati % | leva media / massima all'apertura | differenza doppia % | un giorno di ritardo % |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2016 | 16,7 | -6,9 | 58 | 84 | 125,3 / 115,8 | -0,5 | -0,1 | 0,7 / -1,7 | 2,4 / 4,80 | 15,6 | 18,8 |
| 2017 | 40,9 | -5,3 | 83 | 74 | 189,9 / 174,9 | -0,7 | -0,1 | 0,8 / -3,3 | 3,9 / 4,83 | 39,7 | 41,3 |
| 2018 | 50,7 | -9,8 | 75 | 86 | 198,1 / 185,4 | -0,8 | -0,1 | 1,2 / -3,3 | 3,9 / 4,81 | 48,5 | 50,6 |
| 2019 | 16,2 | -13,0 | 67 | 85 | 106,8 / 93,1 | -0,6 | -0,1 | 1,2 / -3,2 | 3,6 / 4,67 | 14,9 | 16,0 |
| 2020 | 7,8 | -12,7 | 67 | 71 | 74,6 / 57,6 | -0,8 | -0,1 | 0,2 / -2,5 | 3,2 / 4,70 | 7,5 | 7,4 |
| 2021 | -5,3 | -13,3 | 50 | 74 | 17,5 / -2,8 | -0,7 | -0,1 | 0,0 / -3,1 | 3,1 / 4,72 | -6,7 | -6,3 |
| 2022 | -15,9 | -20,2 | 42 | 86 | -6,1 / -16,9 | -1,0 | -0,1 | 1,1 / -2,5 | 3,1 / 4,68 | -16,2 | -16,5 |
| 2023 | -4,2 | -17,8 | 33 | 108 | 77,3 / 65,8 | -0,9 | -0,1 | 2,0 / -4,4 | 3,5 / 4,75 | -5,3 | -4,9 |
| 2024 | 33,9 | -9,3 | 67 | 134 | 101,2 / 87,1 | -1,0 | -0,2 | 2,0 / -7,0 | 3,7 / 4,73 | 32,3 | 35,3 |

Un'operazione è una coppia tenuta dallo stesso lato dall'apertura alla chiusura, contata nell'anno in cui si apre; la media è semplice, sul valore medio tenuto. Il guadagno medio per operazione in percento del conto è in `giudizio.csv`.

## I pezzi e i 10 giorni migliori

|  | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| 2016-2020: netto l'anno % / Sharpe / discesa % / mesi | 53,8 / 2,95 / -11,4 / 85 | 42,7 / 2,52 / -10,1 / 78 | 25,5 / 1,63 / -13,0 / 70 |
| 2021-2022: netto l'anno % / Sharpe / discesa % / mesi | -20,8 / -1,26 / -43,0 / 38 | -16,0 / -0,97 / -38,6 / 50 | -10,8 / -0,64 / -21,8 / 46 |
| 2023-2024: netto l'anno % / Sharpe / discesa % / mesi | 1,0 / 0,14 / -26,3 / 54 | -4,4 / -0,20 / -23,7 / 46 | 13,3 / 0,93 / -17,8 / 50 |
| 2021-2024: netto l'anno % / Sharpe / discesa % / mesi | -10,5 / -0,58 / -56,2 / 46 | -10,4 / -0,59 / -50,2 / 48 | 0,5 / 0,11 / -34,3 / 48 |
| 2016-2024: netto l'anno % / Sharpe / discesa % / mesi | 20,9 / 1,27 / -56,2 / 68 | 16,0 / 1,04 / -50,2 / 65 | 13,7 / 0,94 / -35,3 / 60 |
| 2021-2024: operazioni, per operazione prima / dopo | 1186, 4,9 / -1,7 | 303, -14,0 / -16,7 | 402, 56,4 / 42,6 |
| 2021-2024: somma dei giorni %, di cui 10 migliori % | -39, 35 | -38, 36 | 7, 34 |
| 2021-2024: netto l'anno senza i 10 giorni migliori % | -18,1 | -18,2 | -7,5 |
| 2016-2024: operazioni, per operazione prima / dopo | 2581, 28,5 / 22,4 | 692, 15,4 / 12,8 | 802, 98,1 / 84,5 |
| 2016-2024: somma dei giorni %, di cui 10 migliori % | 182, 43 | 144, 43 | 125, 35 |
| 2016-2024: netto l'anno senza i 10 giorni migliori % | 15,4 | 10,7 | 9,5 |

## Prove di resistenza (informano, non sono versioni)

|  | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| Differenza doppia, 2016-2024: netto l'anno % / t / discesa % | 18,4 / 3,01 / -58,6 | 14,5 / 2,50 / -51,9 | 12,6 / 2,61 / -36,9 |
| Differenza doppia, 2021-2024: netto l'anno % / t / discesa % | -12,4 / -1,35 / -58,6 | -11,7 / -1,27 / -51,9 | -0,5 / 0,08 / -35,8 |
| Un giorno di ritardo, 2016-2024: netto l'anno % / t / discesa % | 17,7 / 3,29 / -37,9 | 11,7 / 2,39 / -27,6 | 13,7 / 2,81 / -37,1 |
| Un giorno di ritardo, 2021-2024: netto l'anno % / t / discesa % | -3,3 / -0,23 / -37,9 | -3,4 / -0,25 / -27,6 | 0,2 / 0,17 / -36,0 |

Con la differenza doppia o con un giorno di ritardo nessuna ricetta passa.

**Perdita peggiore dentro il giorno** (`dentro_il_giorno.py`: prezzi di chiusura di ogni minuto, senza conversione né interessi): ricetta 1 -6,4% (5 maggio 2022), discesa contando i minuti -56,6%; ricetta 2 -8,2% (6 novembre 2024), discesa -50,7%; ricetta 3 -5,0% (9 marzo 2020), discesa -35,5%. Tutte oltre la discesa del 30% chiesta dal terreno. Leva sotto 5 (massimo all'apertura 4,83).

## Per valuta e per coppia

Guadagno di solo prezzo attribuito a ogni valuta contro il dollaro (posizione della sera per il movimento del giorno dopo; somma dei giorni in % del conto; è un'approssimazione, per questo in fondo c'è anche il totale vero).

| Ricetta, periodo | Per valuta | Attribuito / vero |
|---|---|---|
| 1, 2016-2024 | GBP 76, CHF 47, EUR 21, NOK 17, CAD 16, AUD 14, NZD 11, JPY -3, SEK -11 | 189 / 220 |
| 1, 2021-2024 | CAD 10, CHF 7, NZD 6, AUD 6, NOK 2, GBP -5, SEK -6, JPY -12, EUR -25 | -18 / -19 |
| 2, 2016-2024 | GBP 51, CHF 44, EUR 37 | 132 / 166 |
| 2, 2021-2024 | CHF 6, EUR -11, GBP -21 | -26 / -28 |
| 3, 2016-2024 | GBP 69, NOK 32, CAD 30, AUD 26, CHF 21, NZD 19, JPY -7, EUR -15, SEK -19 | 154 / 155 |
| 3, 2021-2024 | GBP 29, CAD 21, AUD 10, NZD 10, CHF 9, NOK 3, SEK -9, JPY -25, EUR -26 | 22 / 23 |

La valuta che pesa di più sul 2016-2024 è la sterlina: 76 su 189 nella ricetta 1 (40%), 51 su 132 nella 2 (39%), 69 su 154 nella 3 (45%). Nel 2021-2024 il totale delle ricette 1 e 2 è negativo.

Netto per coppia, dopo tutte le spese (somma dei giorni in % del conto).

| Ricetta, periodo | Migliori | Peggiori |
|---|---|---|
| 1, 2016-2024 | GBPUSD 47,7, USDCHF 40,5, EURUSD 31,8, USDNOK 9,0 | USDSEK -5,8, CADJPY -3,8, EURGBP -0,9, GBPJPY -0,9 |
| 1, 2021-2024 | USDCHF 3,9, GBPNZD 3,7, USDNOK 2,5, AUDJPY 2,0 | GBPUSD -20,5, EURUSD -10,4, USDSEK -7,5, CADJPY -6,7 |
| 2, 2016-2024 | GBPUSD 52,7, USDCHF 51,5, EURUSD 40,1 | (usa solo tre coppie) |
| 2, 2021-2024 | USDCHF 2,2, EURUSD -14,8, GBPUSD -25,8 | (usa solo tre coppie) |
| 3, 2016-2024 | GBPNZD 13,7, GBPCAD 13,5, GBPCHF 10,9, CADCHF 9,9 | USDSEK -12,9, EURCAD -4,3, USDCHF -3,2, GBPJPY -0,9 |
| 3, 2021-2024 | GBPNZD 8,6, AUDJPY 5,1, EURNZD 4,4, EURGBP 3,9 | CADJPY -8,3, USDSEK -8,0, EURCAD -5,7, CHFJPY -4,4 |

## Giorni da ricordare

Il 15 gennaio 2015 è fuori dal calcolo (prima del 2016).

| Giorno | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| 2016-10-07 | -1,19% | -0,05% | -2,23% |
| 2019-01-03 | 1,17% | 1,40% | -0,06% |
| 2024-08-02 | -4,39% | -5,11% | -2,92% |
| 2024-08-05 | -1,24% | -1,28% | -1,06% |
| 2024-08-06 | 1,73% | 1,16% | 2,40% |

**Il 5 agosto 2024.** La sera prima le ricette 1 e 2 erano comprate di dollari e vendute di euro, sterlina e franco (blocco mese dei primi giorni del mese): nella ricetta 2 circa 1,5 volte il conto per valuta, 4,6 in dollari. Lo yen pesava quasi niente. La perdita grande è del 2 agosto (-4,4% e -5,1%), poi -1,2% e -1,3% il 5 e un recupero il 6. La ricetta 3 era comprata soprattutto di dollaro canadese (2 volte il conto) e venduta di euro e sterlina.

## Scambi rimandati e 2023

Ricetta 2: un solo giorno rimandato (nel 2020).

Ricetta 1: 33 giorni (1 nel 2016, 1 nel 2020, 28 nel 2023, 3 nel 2024). Nel 2023: 28/2, 1/3, 6/3, 8/3, 15/3, 23/3, 24/3, 27/3, 30/3, 31/3, 3/4, 4/4, 4/5, 9/5, 10/5, 30/5, 31/5, 1/6, 2/6, 5/6, 28/6, 30/6, 3/7, 4/7, 7/7, 10/7, 13/7, 27/7. Nel 2024: 31/10, 1/11, 8/11.

Ricetta 3: 53 giorni (1 nel 2016, 1 nel 2020, 1 il 31/5/2021, 50 nel 2023). Nel 2023: 20/2, 23/2, 24/2, 27/2, 28/2, 1/3, 2/3, 3/3, 10/3, 13/3, 14/3, 15/3, 4/4, 5/4, 6/4, 7/4, 10/4, 11/4, 12/4, 18/4, 19/4, 20/4, 21/4, 24/4, 25/4, 28/4, 2/5, 9/5, 10/5, 19/5, 22/5, 29/5, 30/5, 31/5, 1/6, 2/6, 5/6, 13/6, 27/6, 3/7, 4/7, 5/7, 6/7, 7/7, 10/7, 12/7, 13/7, 21/7, 26/7, 27/7.

| 2023 | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| netto 20/2-28/7 | -21,2% | -16,6% | -10,5% |
| netto resto | 12,2% | 11,8% | 7,0% |

La finestra dei buchi del 2023 è in perdita per tutte e tre, il resto dell'anno in guadagno. La ricetta 2 usa solo EURUSD, GBPUSD e USDCHF, riempite con la seconda fonte, e perde lo stesso: lì i buchi non spiegano la perdita. Le ricette 1 e 3 usano anche EURSEK, EURNOK, USDSEK e USDNOK, che non sono riempite: la chiusura delle 17:00 di New York con cui si valuta il conto è lì spesso vecchia di oltre 30 minuti. Non ho misurato quanto questo sposti il 2023. Il bocciato non dipende dal 2023: le ricette 1 e 3 perdono anche nel 2021 e nel 2022, la 2 nel 2022 e nel 2024. Il 10 marzo 2023: ricetta 1 -0,4%, ricetta 2 zero, ricetta 3 -0,7%.

## Che cosa non è verificato

* Prezzi, spese, calendario, posizioni dei fondi e tassi del 2021-2024 non sono stati ricontrollati contro le fonti (solo: date della borsa americana, copertura per anno, nessun vuoto segnalato).
* Non ho rifatto i conti sui segnali mescolati e non ho letto il rapporto di chi ha cercato.
* Niente controllo a mano di un singolo acquisto, vendita e notte di interessi; ho verificato che prezzo, spese e interessi sommati danno esattamente la serie.
* Lo scarto di 0,002% e il margine sugli interessi sono quelli scritti per l'area, non misurati.

## Fatti per la scheda

* Nel 2023, su 260 giorni, il prezzo delle 17:00 di New York è più vecchio di 30 minuti in 62 giorni per EURSEK, 49 per EURNOK, 52 per USDSEK, 60 per USDNOK (5 per EURUSD e GBPUSD; nel 2022 al massimo 1).
* Le feste spostate di Londra (8 maggio 2020, 2 e 3 giugno 2022, 19 settembre 2022, 8 maggio 2023) non si ricavano dalle regole delle feste fisse: un programma che conta i giorni lavorativi deve averle scritte.

File: `giudizio.py` (rifà tutti i numeri), `giudizio.csv`. I file `serie_ricetta_*`, `operazioni_ricetta_*` e `giorni_ricetta_*` ora arrivano al 2024.

