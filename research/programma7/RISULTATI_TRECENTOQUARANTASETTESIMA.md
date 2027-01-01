# Prova 347 — chi compra in contanti contro chi compra a leva, fra le monete: risultati

## Riepilogo

Nessuna delle tre versioni passa l'esame: tutte perdono sul 2021-2024 dopo spese e funding. Il periodo chiuso non è stato toccato.

| Versione | netto l'anno | composto 4 anni | discesa peggiore | Sharpe | t robusto | probabilità | esito |
|---|---|---|---|---|---|---|---|
| A (7 giorni, lunedì) | -4,7% | -25,5% | -59,5% | -0,20 | -0,33 | 0,37 | non passa |
| B (28 giorni, lunedì) | -5,6% | -29,0% | -49,9% | -0,23 | -0,44 | 0,33 | non passa |
| C (7 giorni, ogni giorno) | -14,4% | -47,8% | -64,5% | -0,76 | -1,25 | 0,11 | non passa |

Netto l'anno = media settimanale per 52, al 100% di esposizione (50% per lato). La discesa è sul conto composto, a fine settimana.

## La prova come è scritta

`TRECENTOQUARANTASETTESIMA.md`, compresa la sezione «Chiuso prima del calcolo». Sviluppo: 208 settimane dal 4 gennaio 2021, tutto chiuso il 30 dicembre 2024.

## Implementazione

Programma `research/programma7/trecentoquarantasettesima.py` (la versione della verifica è in git; le modifiche fatte per il calcolo non ancora, al momento del calcolo; regole chiuse nel commit 49ef4d9c). Serie `settimane_A/B/C.csv.gz`, operazioni `operazioni_A/B/C.csv.gz`, `esame.json`, `cancelli.json`, `scarico.json` (impronte) in `risultati_trecentoquarantasettesima/`. Il primo `tests/test_vault.py` è fallito perché i file delle operazioni avevano la data scritta come testo nella prima colonna: aggiunta davanti la colonna `giorno_uscita` (numero del giorno), senza ricalcolare niente. Nessuna estrazione a caso (seme 0 solo per il registro).

Scarico a pronti: 296 coppie con dati su 326 chieste, 10.401 file mensili fino a dicembre 2024, impronte verificate.

## Cancelli (versione A, prima dei rendimenti): passati

* Somiglianza per rango fra la differenza e il flusso a pronti: 0,561 (soglia 0,80).
* Con il segnale di F5: -0,078 (soglia 0,60); monete sullo stesso lato 18,2% (soglia 50%).
* Monete ogni lunedì: minimo 76, media 96,3 (soglia 60).

## Versioni provate

Tre (A, B, C), una volta ciascuna, registrate in `research/trials/trecentoquarantasettesima.csv`. Il primo lancio è stato fermato dal limite di 120 secondi della riga di comando (serie già salvate, esame non ancora fatto): registrato come tre righe «interrotta» e rilanciato con lo stesso codice.

## Risultati per versione e per anno

Somme delle settimane (come l'esame); composto a parte. «Lungo» e «corto» sono i due lati, ognuno con le sue spese e il suo funding.

### A (7 giorni, lunedì)

| Anno | netto | composto | lordo | spese | funding | lungo | corto | giro a settimana | entrate | quota vinte |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +35,6% | +33,0% | +42,5% | 2,7% | -4,1% | +117,9% | -82,3% | 75% | 642 | 51% |
| 2022 | -10,0% | -10,4% | -4,9% | 3,2% | -1,9% | -66,6% | +56,6% | 87% | 847 | 51% |
| 2023 | -41,4% | -35,0% | -32,6% | 3,2% | -5,6% | +26,8% | -68,3% | 88% | 812 | 51% |
| 2024 | -2,9% | -3,8% | +1,4% | 3,1% | -1,2% | +9,1% | -12,0% | 86% | 715 | 53% |

Media l'anno: lordo +1,6%, spese 3,1%, funding -3,2%, netto -4,7%; lato lungo +21,8%, lato corto -26,5%.
Giro medio 84% del capitale a settimana. Entrate 3016, durata media 18,3 giorni, vinte 51,3%, vincita media 0,48% e perdita media -0,52% del capitale.
Uscite: 2971 per fascia, 11 per moneta sparita, 34 a fine periodo. Settimana peggiore -15,7%, settimane positive 46%.
Operazioni peggiori (quota del capitale): DOGEUSDT -9,8% (2021-06-21), CKBUSDT -6,2% (2024-03-11), XRPUSDT -6,1% (2021-05-24), ADAUSDT -5,3% (2021-03-01), TRBUSDT -5,2% (2023-09-25).
Esame: NON PROMETTENTE: netto non positivo; anni non positivi 2022,2023,2024; t robusto -0.33 sotto 3; probabilita' che non sia fortuna 0.37 sotto 0,80.

### B (28 giorni, lunedì)

| Anno | netto | composto | lordo | spese | funding | lungo | corto | giro a settimana | entrate | quota vinte |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +2,4% | -6,2% | +6,0% | 1,6% | -2,1% | +115,5% | -113,1% | 44% | 293 | 53% |
| 2022 | +8,3% | +7,9% | +10,8% | 1,6% | -0,9% | -60,7% | +69,0% | 44% | 362 | 50% |
| 2023 | -38,6% | -32,6% | -32,6% | 1,5% | -4,5% | +22,7% | -61,3% | 42% | 341 | 50% |
| 2024 | +5,4% | +4,2% | +7,9% | 1,7% | -0,8% | +17,1% | -11,7% | 47% | 328 | 49% |

Media l'anno: lordo -2,0%, spese 1,6%, funding -2,1%, netto -5,6%; lato lungo +23,7%, lato corto -29,3%.
Giro medio 44% del capitale a settimana. Entrate 1324, durata media 41,6 giorni, vinte 50,3%, vincita media 0,79% e perdita media -0,83% del capitale.
Uscite: 1283 per fascia, 7 per moneta sparita, 34 a fine periodo. Settimana peggiore -20,0%, settimane positive 44%.
Operazioni peggiori (quota del capitale): DOGEUSDT -22,9% (2021-11-22), AXSUSDT -14,2% (2021-11-01), FTMUSDT -12,6% (2021-02-22), TRBUSDT -8,0% (2023-10-23), XRPUSDT -6,6% (2021-06-07).
Esame: NON PROMETTENTE: netto non positivo; anni non positivi 2023; t robusto -0.44 sotto 3; probabilita' che non sia fortuna 0.33 sotto 0,80.

### C (7 giorni, ogni giorno)

| Anno | netto | composto | lordo | spese | funding | lungo | corto | giro a settimana | entrate | quota vinte |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -22,1% | -23,1% | -12,6% | 4,4% | -5,0% | +97,1% | -119,2% | 122% | 1079 | 50% |
| 2022 | -14,1% | -14,2% | -5,8% | 5,4% | -2,9% | -70,2% | +56,0% | 148% | 1446 | 50% |
| 2023 | -18,6% | -17,6% | -7,8% | 5,3% | -5,5% | +27,0% | -45,7% | 145% | 1381 | 50% |
| 2024 | -2,8% | -3,8% | +4,5% | 5,4% | -1,8% | +11,7% | -14,4% | 149% | 1291 | 52% |

Media l'anno: lordo -5,5%, spese 5,1%, funding -3,8%, netto -14,4%; lato lungo +16,4%, lato corto -30,8%.
Giro medio 141% del capitale a settimana. Entrate 5197, durata media 10,6 giorni, vinte 50,3%, vincita media 0,35% e perdita media -0,38% del capitale.
Uscite: 5145 per fascia, 18 per moneta sparita, 34 a fine periodo. Settimana peggiore -15,7%, settimane positive 46%.
Operazioni peggiori (quota del capitale): DOGEUSDT -10,7% (2021-06-17), FTMUSDT -8,2% (2021-02-03), XRPUSDT -7,3% (2021-05-18), CKBUSDT -6,2% (2024-03-11), TRBUSDT -5,4% (2023-09-25).
Esame: NON PROMETTENTE: netto non positivo; anni non positivi 2021,2022,2023,2024; t robusto -1.25 sotto 3; probabilita' che non sia fortuna 0.11 sotto 0,80.

## Sensibilità alle versioni vicine

Allungare la finestra a 28 giorni (B) o decidere ogni giorno (C) non cambia il segno: tutte e tre negative. Con la decisione giornaliera spese e perdita lorda salgono.

## Anomalie e possibili errori

* Nessuna trovata nei motori o negli strumenti. Nessun prezzo a pronti lontano oltre il 5% dal perpetuo nell'universo.
* In A e B il lordo è piccolo e le spese più il funding pesano più del lordo; i due lati hanno segno opposto (il mercato salito o sceso domina ogni lato preso da solo).

## Versioni non previste che proporrei (non eseguite)

Nessuna.

## Domande aperte

Nessuna.

## Non verificato

* Nessuna revisione separata (backtest-auditor).
* Non calcolato il conto ai prezzi peggiori: le regole non lo definiscono per ordini a mercato.
* Il 2025-2026 non è stato visto né scaricato; il 2018-2020 a pronti non si applica (regole).

## Letture delle regole

Quelle chiuse prima del calcolo (punti 1-9). Due dettagli di esecuzione in più: in C una moneta che entra a metà settimana pesa 50% diviso i posti di quel giorno, sul capitale di quel momento; anno di un'operazione (entrate, quota vinte) = anno di entrata, e un'inversione di lato conta come uscita e nuova entrata.
