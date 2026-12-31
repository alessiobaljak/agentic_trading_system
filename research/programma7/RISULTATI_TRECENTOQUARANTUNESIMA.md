# Prova 341 — risultati (31 dicembre 2026, solo 2021-2024)

## Riepilogo

**Nessuna delle tre versioni passa l'esame scritto nelle regole**: tutte in perdita. Il 2025-2026 non è stato aperto.

Rendimento = utile diviso il conto di 1.000 USDT, quota fissa e somma delle settimane (senza composto). Una perdita oltre il 100% vuol dire che il conto si sarebbe azzerato prima.

| Versione | Medio l'anno | 2021 / 2022 / 2023 / 2024 | Discesa peggiore | t robusto | Probabilità | Conto azzerato dal (settimana) | Esito |
|---|---|---|---|---|---|---|---|
| A (1,5%) | -163,9% | -25,3% / -288,3% / -87,3% / -254,8% | 659,0% | -3,64 | 0,000 | 2022-09-12 | non passa |
| B (0,7%) | -1.123,6% | -199,5% / -1.651,4% / -751,8% / -1.891,8% | 4.494,5% | -5,43 | 0,000 | 2021-09-20 | non passa |
| C (3%) | -34,2% | 3,7% / -69,3% / -10,2% / -61,0% | 144,7% | -2,15 | 0,000 | 2024-06-03 | non passa |

Condizioni dell'esame, uguali per le tre: netto positivo NO; ogni anno positivo NO; t robusto da 3 NO; probabilità da 0,80 NO.

## La prova come è scritta

`TRECENTOQUARANTUNESIMA.md`, con il «Chiuso prima del calcolo» (commit daaea762).

## Implementazione

`trecentoquarantunesima.py` (programma unico, serve anche la 342), prove su dati inventati `trecentoquarantunesima_prove.py` (19 superate). La prima versione del programma è già in git; le modifiche del calcolo non ancora. Dati in `research/data/x341/` (fuori da git), pubblici di Binance fino al 31 dicembre 2024. Nessun numero casuale.

Rifare: `python3 -m research.programma7.trecentoquarantunesima candele|funding|scambi|cancello|calcolo`.

## Versioni provate

Tre (A, B, C), più i controlli accanto. Tutte le righe, cancello compreso, in `research/trials/trecentoquarantunesima.csv`. Elenchi delle operazioni (`libro_A`, `libro_C`; il nome non comincia con «operazioni» perché il controllo del periodo chiuso legge quei file come serie) in `risultati_trecentoquarantunesima/`; quello di B, grande, in `research/data/x341/libri/` (`libro_B`, si rifà con `calcolo`).

## Risultati per versione (dollari)

| Versione | Entrate | Lordo | Spese | Funding | Netto | Vinte | Vincita media | Perdita media | Durata (minuti) | Senza i 10 giorni migliori |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 21.108 | -2.328 | 4.224 | -5 | -6.558 | 40,5% | 0,680 | -0,984 | 1,4 | -6.697 |
| B | 178.835 | -9.928 | 35.014 | -3 | -44.945 | 26,2% | 0,330 | -0,458 | 1,5 | -44.976 |
| C | 3.790 | -598 | 766 | -2 | -1.367 | 49,2% | 1,344 | -2,011 | 1,6 | -1.586 |

## Per anno (dollari)

| Versione | Anno | Entrate | Lordo | Spese | Funding | Netto operazioni | Vinte | Durata |
|---|---|---|---|---|---|---|---|---|
| A | 2021 | 1.100 | -54 | 199 | -0 | -253 | 42,5% | 1,2 |
| A | 2022 | 9.298 | -1.025 | 1.853 | -5 | -2.883 | 42,1% | 1,6 |
| A | 2023 | 4.435 | 38 | 912 | -0 | -874 | 45,3% | 1,6 |
| A | 2024 | 6.275 | -1.287 | 1.261 | 0 | -2.548 | 34,2% | 1,1 |
| B | 2021 | 9.635 | -266 | 1.728 | -0 | -1.994 | 28,8% | 1,3 |
| B | 2022 | 67.609 | -3.409 | 13.098 | -2 | -16.508 | 28,6% | 1,5 |
| B | 2023 | 33.051 | -885 | 6.639 | -1 | -7.525 | 28,0% | 1,9 |
| B | 2024 | 68.540 | -5.368 | 13.550 | -0 | -18.918 | 22,6% | 1,3 |
| C | 2021 | 212 | 77 | 39 | 0 | 37 | 50,5% | 1,4 |
| C | 2022 | 1.775 | -329 | 362 | -2 | -692 | 49,7% | 2,2 |
| C | 2023 | 773 | 56 | 159 | 0 | -102 | 51,7% | 1,1 |
| C | 2024 | 1.030 | -403 | 207 | -0 | -610 | 46,1% | 1,0 |

## Uscite, perdite peggiori, prezzi peggiori

| Versione | Limite | Mercato all'apertura | Scadenza | Fine dati | Cinque perdite peggiori | Peggiore perdita aperta | Somma delle perdite aperte peggiori |
|---|---|---|---|---|---|---|---|
| A | 10.953 | 10.072 | 75 | 8 | -211,2, -78,6, -35,4, -30,7, -24,0 | -250,1 | -27.341 |
| B | 105.882 | 72.671 | 270 | 12 | -213,7, -36,5, -31,5, -20,3, -19,4 | -252,8 | -101.040 |
| C | 1.902 | 1.856 | 27 | 5 | -206,4, -76,2, -33,4, -28,7, -18,3 | -244,7 | -9.648 |

## Controlli scritti prima e risultati accanto (non decidono)

| Versione | Controllo | Entrate | Netto | 2021 / 2022 / 2023 / 2024 |
|---|---|---|---|---|
| A | 20 volte l'ordine oltre il livello | 19.994 | -6.883 | -26,0% / -301,5% / -94,4% / -266,3% |
| A | copertura un minuto più tardi | 18.849 | -4.863 | -26,2% / -219,2% / -107,2% / -133,7% |
| A | uscita al livello | 21.108 | -7.761 | -39,2% / -329,5% / -102,9% / -304,5% |
| A | senza acquisto e vendita nello stesso minuto | 20.846 | -6.928 | -28,4% / -313,7% / -93,1% / -257,6% |
| A | senza i 20 giorni con più entrate | 14.546 | -3.862 | -21,1% / -126,6% / -68,9% / -169,7% |
| B | 20 volte l'ordine oltre il livello | 159.958 | -43.708 | -198,7% / -1.647,3% / -751,8% / -1.773,0% |
| B | copertura un minuto più tardi | 157.602 | -40.209 | -196,5% / -1.522,6% / -771,5% / -1.530,4% |
| B | uscita al livello | 178.835 | -47.951 | -219,5% / -1.775,8% / -734,4% / -2.065,4% |
| B | senza acquisto e vendita nello stesso minuto | 176.941 | -45.832 | -201,5% / -1.705,8% / -768,9% / -1.907,0% |
| B | senza i 20 giorni con più entrate | 143.457 | -35.185 | -199,5% / -1.172,3% / -724,3% / -1.422,4% |
| C | 20 volte l'ordine oltre il livello | 3.671 | -1.455 | 3,4% / -70,9% / -12,3% / -65,7% |
| C | copertura un minuto più tardi | 3.391 | -497 | -5,7% / -65,0% / 7,5% / 13,4% |
| C | uscita al livello | 3.790 | -1.983 | -1,7% / -78,6% / -25,3% / -92,7% |
| C | senza acquisto e vendita nello stesso minuto | 3.756 | -1.438 | 3,3% / -72,1% / -12,1% / -62,9% |
| C | senza i 20 giorni con più entrate | 2.097 | -190 | 0,2% / -14,3% / -5,4% / 0,5% |

Movimento di tutta la moneta (anche il fratello oltre il livello nello stesso minuto) contro stacco del solo contratto sottile (netto delle operazioni):

| Versione | Tutta la moneta: entrate, netto | Solo il sottile: entrate, netto | Acquisti, netto | Vendite, netto |
|---|---|---|---|---|
| A | 18.361, -7.469 | 2.747, 911 | -3.297 | -3.261 |
| B | 150.885, -44.087 | 27.950, -857 | -21.374 | -23.571 |
| C | 3.255, -2.012 | 535, 645 | -812 | -555 |

La divisione si conosce solo a minuto finito: il gruppo «solo il sottile» ha per costruzione un prezzo di copertura favorevole. Il suo netto positivo non dimostra un vantaggio utilizzabile.

BUSD (2021-2023) e USDC (2024), netto: A: BUSD -4.010, USDC -2.548; B: BUSD -26.027, USDC -18.918; C: BUSD -757, USDC -610.

## Anomalie e possibili errori

* Lordo negativo in tutte e tre le versioni: si perde anche senza spese.
* Entrate con acquisto e vendita nello stesso minuto (vale l'acquisto): A 262, B 1894, C 34. Uscite con il fratello senza scambi in quel minuto: A 1, B 2, C 1.
* Coppie aperte insieme al massimo: A 31, B 33, C 27 (i riempimenti dello stesso minuto valgono tutti).
* Margine massimo stimato a leva 20 (prudente, ordini sui due lati): 330 USDT.
* 1 giorno di scambi non pubblicato da Binance.
* I cinque giorni mancanti del 2022 non sono riempiti. Candele e file degli scambi differiscono di poco in meno dello 0,3% dei minuti (controllate 3 coppie).
## Versioni non previste che proporrei

Nessuna.

## Domande aperte

Nessuna sulle regole.

## Cosa non è verificato

Posizione nella coda del libro (ignota); nessuna revisione indipendente del programma; il conto non ricontrollato operazione per operazione su un secondo programma; i numeri di margine sono una stima dall'alto.

## Letture delle regole scelte qui (oltre a quelle chiuse prima)

Scadenza = minuto del riempimento + 61; «oltre» in uscita è stretto; «uscita al livello» = gemello al livello con ordine limite e fratello alla chiusura di quel minuto; quantità della garanzia arrotondata al passo per eccesso (per difetto andrebbe sotto il minimo); spese della garanzia fuori dalle settimane dell'esame messe nella prima o nell'ultima; funding mancante controllato alle 00, 08 e 16 su tutte le gambe; i controlli «senza» tolgono operazioni dall'elenco già scelto, senza rifare la scelta.
