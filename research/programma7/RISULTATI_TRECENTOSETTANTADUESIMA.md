# Prova 372 — risultati (2021-2024)

## Riepilogo

Nessuna versione passa l'esame: tutte e tre hanno il netto negativo. Il periodo chiuso non è stato letto. Conto da 1.000 USDT, composto, con commissioni, scarto e funding.

| Versione | Netto composto | Somma delle settimane | Sharpe (52 settimane) | Sharpe (365 giorni) | Discesa sulle chiusure orarie | Discesa ai prezzi peggiori | Conto finale (USDT) |
|---|---|---|---|---|---|---|---|
| A | -48,2% | -31,3% | -0,19 | -0,20 | -60,5% | -60,8% | 518 |
| B | -80,3% | -139,2% | -1,14 | -1,23 | -92,7% | -112,7% | 197 |
| C | -43,3% | -52,9% | -0,80 | -0,98 | -45,2% | -45,6% | 567 |

## La prova come è scritta

Regole in `TRECENTOSETTANTADUESIMA.md`, compresi i sei punti chiusi prima del calcolo. Candela di un'ora del Bitcoin con calo di almeno il 2% (B: 3%); vendita delle 10 monete più scambiate, senza Bitcoin, all'apertura dell'ora dopo; ricompra 6 ore dopo. A e B un decimo per moneta; C un ventesimo per moneta e Bitcoin comprato per lo stesso valore.

## Implementazione

`trecentosettantaduesima.py` (commit di partenza a0ceb8a4, programma non ancora salvato in git). Dati solo da `lettori`. Seme 372. File in `risultati_trecentosettantaduesima/`.

## Versioni provate

Tre: A (principale), B, C. Registro: `research/trials/trecentosettantaduesima.csv`, una riga per versione.

## L'esame

| Versione | Netto positivo | Ogni anno positivo (somma delle settimane: 2021 / 2022 / 2023 / 2024) | t robusto (serve 3) | Probabilità che non sia fortuna (serve 0,80) | Esito |
|---|---|---|---|---|---|
| A | no | no: -59,0% / +51,5% / -21,7% / -2,0% | -0,39 | 0,359 | non passa |
| B | no | no: -106,3% / -41,3% / -13,8% / +22,3% | -2,06 | 0,002 | non passa |
| C | no | no: -34,3% / +2,3% / -9,3% / -11,6% | -1,62 | 0,122 | non passa |

## Risultati per anno

Netto composto sui giorni veri; netto, lordo, spese e funding anche come somma di frazioni del conto del giorno prima. Spese = commissione più scarto. Funding positivo = pagato.

### Versione A

| Anno | Netto composto | Netto (somma) | Lordo | Spese | Funding | Eventi | Operazioni | Ore medie | Quota vinte | Vincita media | Perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -51,1% | -57,5% | -42,3% | +17,0% | -1,8% | 127 | 1244 | 6,0 | 40,4% | +4,3% | -3,7% |
| 2022 | +37,7% | +46,8% | +58,9% | +10,1% | +2,0% | 77 | 766 | 6,0 | 51,8% | +3,9% | -3,1% |
| 2023 (pochi casi) | -20,1% | -21,7% | -18,2% | +3,4% | +0,1% | 25 | 250 | 6,0 | 28,4% | +2,4% | -2,2% |
| 2024 | -3,8% | -1,2% | +4,5% | +6,0% | -0,2% | 45 | 450 | 6,0 | 49,8% | +3,4% | -3,4% |

Tutto il periodo: 367 ore con segnale, 274 eventi dopo un paniere alla volta, 2710 operazioni. Lordo medio per operazione 0,01%, costo medio (commissione e scarto, entrata e uscita) 0,14%, netto medio -0,13%. Uscite: {'tempo': 2709, 'fine contratto': 1}. Ordini sotto il minimo: 30; monete senza candela all'entrata: 0; funding stimato: 0; panieri senza Bitcoin: 0. 1-3 gennaio 2021: -4,6%; 30-31 dicembre 2024: +0,2%. Peggiore paniere ai prezzi peggiori: -18,9% del conto.

Peggiori operazioni (giorno d'uscita, moneta, sul valore): 2024-11-14 1000PEPEUSDT -36,0%; 2024-08-05 1000SATSUSDT -29,7%; 2021-05-09 DOGEUSDT -27,5%; 2022-06-15 APEUSDT -26,2%; 2021-02-24 UNIUSDT -23,6%.

Peggiori panieri (giorno d'entrata, sul conto): 2022-06-15 -15,3%; 2024-08-05 -13,9%; 2021-02-23 -13,4%; 2021-05-23 -12,2%; 2021-05-30 -11,0%.

### Versione B

| Anno | Netto composto | Netto (somma) | Lordo | Spese | Funding | Eventi | Operazioni | Ore medie | Quota vinte | Vincita media | Perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -69,4% | -109,1% | -102,7% | +6,3% | +0,1% | 47 | 462 | 6,0 | 32,9% | +4,2% | -5,7% |
| 2022 (pochi casi) | -40,2% | -43,3% | -38,9% | +3,2% | +1,2% | 28 | 242 | 6,0 | 46,7% | +3,8% | -7,0% |
| 2023 (pochi casi) | -13,1% | -13,8% | -13,0% | +0,8% | +0,1% | 7 | 55 | 6,0 | 1,8% | +0,9% | -2,6% |
| 2024 (pochi casi) | +23,9% | +22,4% | +23,7% | +1,4% | -0,1% | 13 | 109 | 6,0 | 66,1% | +4,2% | -1,9% |

Tutto il periodo: 112 ore con segnale, 95 eventi dopo un paniere alla volta, 868 operazioni. Lordo medio per operazione -1,58%, costo medio (commissione e scarto, entrata e uscita) 0,14%, netto medio -1,73%. Uscite: {'tempo': 867, 'fine contratto': 1}. Ordini sotto il minimo: 82; monete senza candela all'entrata: 0; funding stimato: 0; panieri senza Bitcoin: 0. 1-3 gennaio 2021: -1,1%; 30-31 dicembre 2024: +0,0%. Peggiore paniere ai prezzi peggiori: -147,0% del conto.

Peggiori operazioni (giorno d'uscita, moneta, sul valore): 2022-05-11 LUNAUSDT -169,1%; 2021-05-19 ADAUSDT -32,2%; 2021-05-19 ETCUSDT -30,1%; 2021-05-19 DOGEUSDT -27,8%; 2022-06-15 APEUSDT -26,2%.

Peggiori panieri (giorno d'entrata, sul conto): 2022-05-11 -21,3%; 2021-05-19 -19,1%; 2022-06-15 -13,4%; 2021-05-23 -12,2%; 2021-06-22 -11,4%.

### Versione C

| Anno | Netto composto | Netto (somma) | Lordo | Spese | Funding | Eventi | Operazioni | Ore medie | Quota vinte | Vincita media | Perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -29,0% | -33,0% | -17,5% | +15,3% | +0,3% | 127 | 1238 | 6,0 | 38,9% | +2,4% | -2,5% |
| 2022 | -1,4% | +0,5% | +10,6% | +9,2% | +0,9% | 77 | 761 | 6,0 | 41,4% | +3,0% | -2,2% |
| 2023 (pochi casi) | -9,0% | -9,3% | -6,2% | +3,1% | +0,1% | 25 | 249 | 6,0 | 34,9% | +1,4% | -1,9% |
| 2024 | -10,9% | -11,3% | -6,1% | +5,2% | +0,0% | 45 | 442 | 6,0 | 41,2% | +2,4% | -2,5% |

Tutto il periodo: 367 ore con segnale, 274 eventi dopo un paniere alla volta, 2690 operazioni. Lordo medio per operazione -0,16%, costo medio (commissione e scarto, entrata e uscita) 0,25%, netto medio -0,42%. Uscite: {'tempo': 2689, 'fine contratto': 1}. Ordini sotto il minimo: 50; monete senza candela all'entrata: 0; funding stimato: 0; panieri senza Bitcoin: 0. 1-3 gennaio 2021: +1,0%; 30-31 dicembre 2024: +0,3%. Peggiore paniere ai prezzi peggiori: -8,8% del conto.

Peggiori operazioni (giorno d'uscita, moneta, sul valore): 2024-11-14 1000PEPEUSDT -35,9%; 2021-05-09 DOGEUSDT -26,0%; 2024-08-05 1000SATSUSDT -24,8%; 2022-06-15 APEUSDT -18,1%; 2021-01-08 SUSHIUSDT -17,9%.

Peggiori panieri (giorno d'entrata, sul conto): 2024-08-05 -4,5%; 2021-05-23 -3,9%; 2022-06-15 -3,6%; 2022-06-13 -3,1%; 2024-11-13 -3,0%.

## Controlli scritti prima (informano)

| Versione | Conto | Netto composto | Somma | Sharpe (52) | Discesa giornaliera | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | come scritta | -48,2% | -31,3% | -0,19 | -58,4% | -51,1% | +37,7% | -20,1% | -3,8% |
| A | ritardo di un'ora | -58,9% | -62,5% | -0,42 | -59,9% | -47,9% | +18,2% | -15,4% | -21,2% |
| A | conto severo | -67,9% | -80,0% | -0,49 | -68,4% | -60,5% | +21,0% | -23,6% | -12,2% |
| A | senza i 5 giorni migliori | -82,3% | -155,4% | -1,58 | -82,6% | -71,0% | -20,7% | -20,1% | -3,8% |
| B | come scritta | -80,3% | -139,2% | -1,14 | -84,9% | -69,4% | -40,2% | -13,1% | +23,9% |
| B | ritardo di un'ora | -64,6% | -87,8% | -0,82 | -68,7% | -58,6% | -11,8% | -5,8% | +3,1% |
| B | conto severo | -82,7% | -150,8% | -1,21 | -86,2% | -71,6% | -41,9% | -13,8% | +22,0% |
| B | senza i 5 giorni migliori | -87,7% | -180,5% | -1,36 | -89,3% | -74,4% | -50,4% | -13,1% | +11,8% |
| C | come scritta | -43,3% | -52,9% | -0,80 | -44,6% | -29,0% | -1,4% | -9,0% | -10,9% |
| C | ritardo di un'ora | -47,6% | -61,4% | -1,09 | -48,3% | -31,6% | -2,7% | -7,9% | -14,5% |
| C | conto severo | -62,8% | -94,5% | -1,46 | -63,4% | -42,4% | -13,9% | -12,8% | -13,9% |
| C | senza i 5 giorni migliori | -61,4% | -94,7% | -2,61 | -62,3% | -39,4% | -21,6% | -9,0% | -10,9% |

Controllo a caso: 200 scorrimenti circolari diversi delle ore con segnale, seme 372.

| Versione | Scorrimenti con netto composto almeno pari al vero | Con Sharpe settimanale almeno pari | Netto composto: mediana / 95 su 100 | Sharpe: mediana / 95 su 100 |
|---|---|---|---|---|
| A | 129 su 200 | 42 su 200 | -40,8% / +8,3% | -0,59 / 0,19 |
| B | 200 su 200 | 191 su 200 | -14,7% / +16,0% | -0,34 / 0,45 |
| C | 195 su 200 | 30 su 200 | -28,9% / -14,2% | -1,37 / -0,45 |

## Sensibilità alle versioni vicine

Con la soglia al 3% (B) gli eventi scendono da 274 a 95 e il risultato peggiora: lordo medio per operazione negativo. Con la copertura in Bitcoin (C) il lordo medio resta negativo e le spese si pagano anche sul Bitcoin. In nessuna delle tre le monete vendute rendono abbastanza da coprire le spese.

## Anomalie e possibili errori

1. LUNA, 11 maggio 2022, ore 13:00 UTC (versione B): il massimo dentro le 6 ore è 13,7 volte l'apertura (0,503 contro 6,91). Con un decimo del conto venduto, ai prezzi peggiori il conto va sotto zero (paniere -147%). La liquidazione non è simulata: il risultato di B sulle chiusure è più favorevole di quello che si sarebbe potuto avere.
2. I casi contati nelle regole erano 137 / 83 / 25 / 47 (A e C) e 50 / 30 / 7 / 13 (B). Dopo un paniere alla volta: 127 / 77 / 25 / 45 e 47 / 28 / 7 / 13. La differenza sta nella regola sui blocchi, chiusa dopo il conteggio.
3. La somma delle settimane e il conto composto sono distanti in B: l'esame usa la somma, il conto vero è il composto.
4. Controllo indipendente sulle operazioni di A e B: segnali tutti oltre soglia, lordo delle uscite a tempo uguale a quello rifatto dalle candele, almeno 7 ore fra due panieri, mai più di 10 monete.
5. Durante il lavoro risultavano modificati in git tre file in `research/programma6/` (`buchi_archivio.json`, `scarico_giorni.json`, `tipi_contratto.json`), con ora 06:18-06:21, prima dell'avvio di questa prova: non sono di questa prova e non li ho toccati.

## Versioni non previste che proporrei (non eseguite)

Nessuna.

## Domande aperte

Nessuna.

## Letture delle regole scelte in esecuzione

1. «Serie delle ore con segnale» del controllo a caso: tutte le ore oltre soglia dalle 23:00 del 31 dicembre 2020 alle 22:00 del 31 dicembre 2024, scorse in cerchio; poi la regola di un paniere alla volta.
2. Col ritardo di un'ora restano gli stessi segnali presi; entrata e uscita slittano di un'ora.
3. Arrotondamento delle quantità e minimi calcolati sul prezzo d'apertura, senza lo scarto.
4. Se tutte le monete di un paniere sono saltate, non c'è posizione, ma il segnale blocca comunque le 6 ore (non è mai successo: nessuna moneta senza candela).
5. Gli anni 2018-2020 non si fanno: la prova usa candele di un'ora.
6. Discesa al minuto (punto 43) e scarico dei minuti: solo per chi passa, quindi non fatti.

## Fatti per la scheda

- LUNA perpetuo, 11 maggio 2022 ore 13-18 UTC: nelle candele orarie il massimo arriva a circa 13,7 volte l'apertura delle 13:00.
