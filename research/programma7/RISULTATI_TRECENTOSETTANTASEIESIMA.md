# Risultati della prova 376 — l'altalena: le piccole al contrario delle cinque grandi

2 gennaio 2027. Solo 2021-2024 (2018-2020 a parte, informa). Il periodo 2025-2026 non è stato letto.

## Riepilogo
**Nessuna delle tre versioni passa l'esame**, né con 1.000 né con 10.000 USDT: tutte in perdita, con almeno due anni in perdita.

| versione | netto composto 1.000 | netto 10.000 | t robusto | probabilità | Sharpe sett. | discesa | discesa ai prezzi peggiori |
|---|---|---|---|---|---|---|---|
| A (principale) | -36,6% | -39,0% | -2,13 | 0,02 | -0,91 | -39,4% | -44,4% |
| B (solo dopo un calo) | -16,3% | -13,6% | -0,94 | 0,17 | -0,47 | -23,4% | -29,0% |
| C (a settimana) | -47,6% | -33,5% | -0,82 | 0,21 | -0,46 | -49,0% | -53,1% |

Condizioni dell'esame (1.000 USDT): netto positivo no, no, no; ogni anno positivo no (A 2021, 2022, 2024; B 2021, 2023, 2024; C 2021, 2024); t da 3 no; probabilità da 0,80 no.
Con 10.000 USDT: A t -2,25 e probabilità 0,01; B -0,74 e 0,23; C -0,46 e 0,32. Nessuna passa.

## La prova come è scritta
Regole in `TRECENTOSETTANTASEIESIMA.md`, con «Chiuso prima del calcolo» (commit 47de3dd9). Casi contati rifatti, giorni in su / in giù: 2021 52/33, 2022 33/47, 2023 45/40, 2024 60/46; B 33, 47, 40, 46; C 208 settimane (110 con piccole vendute, 98 comprate). **Tornano tutti con le regole.**

## Implementazione
`research/programma7/trecentosettantaseiesima.py` (motore proprio; legge solo con `lettori`; non ancora in git). Dati e serie in `research/programma7/risultati_trecentosettantaseiesima/`. Ultimo commit al momento del calcolo: 52d4810b. Seme 376. Il programma intero gira in circa 5 minuti.

## Versioni provate
Tre (A, B, C), una riga ciascuna in `research/trials/trecentosettantaseiesima.csv`. Nessun'altra.

## Risultati per versione e per anno (1.000 USDT)
Netto composto dell'anno sui giorni veri; lordo, spese e funding in punti percentuali del conto (somma dei giorni). Funding: positivo = pagato, negativo = incassato. P = lato piccole, G = lato grandi.

| | anno | netto | netto 10.000 | discesa | P lordo | P spese | P funding | G lordo | G spese | G funding |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -19,6 | -21,5 | -21,4 | 18,8 | 5,1 | -4,4 | -30,3 | 4,7 | 3,6 |
| A | 2022 | -6,5 | -5,6 | -11,2 | 10,9 | 4,6 | -0,6 | -5,6 | 4,1 | 3,1 |
| A | 2023 | 2,0 | 1,4 | -5,7 | 6,8 | 4,9 | -0,4 | 2,2 | 4,4 | -2,4 |
| A | 2024 | -17,3 | -18,8 | -20,7 | -13,3 | 5,7 | -1,1 | 5,8 | 5,2 | 0,8 |
| B | 2021 | -0,5 | 0,5 | -8,1 | 43,5 | 2,1 | 0,4 | -39,7 | 2,0 | -0,7 |
| B | 2022 | -0,4 | 1,1 | -8,1 | 11,9 | 2,6 | -0,6 | -3,7 | 2,5 | 3,4 |
| B | 2023 | -1,2 | -1,0 | -6,7 | 10,1 | 2,5 | 0,2 | -5,7 | 2,3 | 0,4 |
| B | 2024 | -14,5 | -14,2 | -16,1 | -10,5 | 2,4 | 0,4 | -0,7 | 2,2 | -0,7 |
| C | 2021 | -33,5 | -14,5 | -48,3 | -83,8 | 1,8 | -18,7 | 49,2 | 1,7 | 14,6 |
| C | 2022 | 5,8 | 0,5 | -15,1 | 7,3 | 1,7 | -1,1 | 3,0 | 1,6 | 0,1 |
| C | 2023 | -0,8 | -3,8 | -25,9 | -44,9 | 1,9 | -2,3 | 42,6 | 1,7 | -4,7 |
| C | 2024 | -25,0 | -19,6 | -30,7 | -27,9 | 1,9 | -2,3 | 3,9 | 1,8 | 1,1 |

| | A | B | C |
|---|---|---|---|
| operazioni (2021, 2022, 2023, 2024) | 16.062 (3.895, 3.642, 3.900, 4.625) | 7.791 (1.655, 2.115, 2.034, 1.987) | 5.717 (1.300, 1.361, 1.512, 1.544) |
| giorni in posizione | 356 | 166 | 1.457 |
| durata media (giorni) | 1,1 | 1,1 | 12,9 |
| quota vinte | 52,3% | 53,4% | 52,2% |
| vincita / perdita media (sul valore d'entrata) | 4,5% / -4,9% | 5,0% / -4,7% | 14,2% / -19,2% |
| uscite: a tempo, cambio di lato, moneta sparita, fine | 13.592, 2.466, 4, 0 | 7.787, 0, 4, 0 | 1.379, 4.289, 11, 38 |
| spese in USDT, costo medio per lato | 301, 0,068% | 183, 0,067% | 95, 0,068% |
| ordini saltati per il minimo, 1.000 / 10.000 | 2.192 / 1.034 | 920 / 251 | 4.339 / 1.541 |
| quantità scese a zero per il passo, 1.000 | 599 | 147 | 435 |
| monete per lato al massimo (comprate, vendute) | 50, 50 | 50, 5 | 51, 50 |
| moneta più grande sul conto | 15,5% | 15,1% | 22,3% |
| sbilancio medio fra comprato e venduto | 0,8% | 0,2% | 5,6% |

Funding stimato: un giorno-moneta per versione, effetto trascurabile (meno di 0,2 USDT).

Perdite peggiori (giorno d'uscita come numero, moneta, verso, USDT): A 19126 APE venduta -36,8; 18772 BNB -30,7, ETH -25,0, XRP -24,5; 18761 DOGE -23,4. B le stesse (-45,3; -34,1; -27,8; -27,4; -26,5). C 20038 NEIRO -62,4 e DOGE -61,2; 19716 SOL -40,2; 18659 DOGE -34,3; 18666 ALPHA -34,2. Tutte vendute.

## Controlli scritti prima (informano)
| | A | B | C |
|---|---|---|---|
| ritardo di un'ora, netto composto | -28,5% | -3,5% | -48,6% |
| conto severo | -48,7% | -32,4% | -48,7% |
| a caso (200 scorrimenti): quota di estrazioni sotto il vero, composto / Sharpe | 40% / 39% | 42% / 48% | 23% / 24% |
| mediana delle estrazioni, composto | -33,0% | -13,5% | -26,0% |

Con il ritardo A ha positivi 2022 e 2023; B 2021 e 2022; C 2022 e 2023. Nessuna diventa positiva nel totale. Il segnale vero sta dentro il mucchio del caso.

Lati: nella A il lordo delle piccole (+23,2 punti in quattro anni) è annullato da quello delle grandi (-27,9); lordo totale circa -5 punti, spese circa 39.

## 2018-2020 (prezzi a pronti, senza funding, 0,15% per lato, dal 6 novembre 2017)
Il lato venduto a pronti non si poteva fare. A e B restano fuori finché non ci sono i 90 giorni di G; C comincia subito.
A: -45,0% (2018 -31,6; 2019 -2,8; 2020 -17,2). B: -18,2% (-18,1; +7,0; -6,6). C: -72,7% (2017 -27,1; 2018 -24,7; 2019 -4,1; 2020 -48,1).

## Sensibilità alle versioni vicine
A, B e C sono tutte in perdita: togliere il lato dopo le salite o passare a settimana non cambia il segno.

## Controlli sul programma
* Pannello tagliato a varie date: stati e gruppi identici (zero differenze, nessuno sguardo nel futuro).
* Lordo di A rifatto a parte, senza spese, passi e minimi: -5,6 punti contro -4,9 del motore.
* `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 passati.

## Anomalie e possibili errori
* La liquidazione non è simulata. Nella C una moneta venduta può perdere più del 100% del valore d'entrata (DOGE, giorno 18659: -335%; ALPHA -260%).
* Con 1.000 USDT molti ordini stanno sotto il minimo o sotto il passo (la quota di una piccola è l'1% del conto): per la C il conto da 1.000 e quello da 10.000 differiscono di 14 punti.
* Nessun errore trovato nei motori comuni o nei dati.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte in più (non coperte da «Chiuso prima del calcolo»)
1. Funding valutato all'apertura dell'ora del regolamento.
2. Ritardo: quantità e prezzo alle 01:00; il funding del giorno resta quello dei regolamenti dopo le 00:00 fino alle 00:00 dopo.
3. Nella C una moneta ferma il lunedì si rivede il lunedì dopo, non alla prima apertura con scambi (un solo caso fra le monete scelte).
4. Controllo a caso della C: si scorrono i 208 stati dei lunedì.
5. Rendimento di un'operazione: netto in USDT sul valore della prima apertura.
6. Gli anni dell'esame contano la settimana nell'anno del lunedì; le tabelle qui usano i giorni veri.
Il punto 43 del metodo (minuti) non si applica: nessuna versione passa, niente è stato scaricato.

## Non verificato
Nessuna revisione separata. Il motore è nuovo e non ha prove automatiche proprie.

## Fatti per la scheda
Zero.
