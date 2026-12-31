# Prova 342 — risultati (31 dicembre 2026, solo 2021-2024)

## Riepilogo

**Nessuna delle tre versioni passa l'esame scritto nelle regole**: tutte in perdita. Il 2025-2026 non è stato aperto.

Rendimento = utile diviso il conto di 1.000 USDT, quota fissa e somma delle settimane (senza composto). Una perdita oltre il 100% vuol dire che il conto si sarebbe azzerato prima.

| Versione | Medio l'anno | 2021 / 2022 / 2023 / 2024 | Discesa peggiore | t robusto | Probabilità | Conto azzerato dal (settimana) | Esito |
|---|---|---|---|---|---|---|---|
| A (1,5%) | -293,2% | -322,8% / -409,4% / -152,1% / -288,6% | 1.173,0% | -6,42 | 0,000 | 2021-04-12 | non passa |
| B (0,7%) | -2.774,3% | -3.798,2% / -3.640,8% / -1.284,0% / -2.374,2% | 11.097,1% | -7,30 | 0,000 | 2021-01-04 | non passa |
| C (3%) | -35,5% | 24,0% / -51,4% / -35,4% / -79,3% | 177,9% | -1,97 | 0,007 | 2024-04-08 | non passa |

Condizioni dell'esame, uguali per le tre: netto positivo NO; ogni anno positivo NO; t robusto da 3 NO; probabilità da 0,80 NO.

## La prova come è scritta

`TRECENTOQUARANTADUESIMA.md`, con il «Chiuso prima del calcolo» (commit daaea762).

## Implementazione

`trecentoquarantunesima.py` (la 342 entra da `trecentoquarantaduesima.py`, stesso programma), prove su dati inventati `trecentoquarantunesima_prove.py` (19 superate). La prima versione del programma è già in git; le modifiche del calcolo non ancora. Dati in `research/data/x341/` (fuori da git), pubblici di Binance fino al 31 dicembre 2024. Nessun numero casuale.

Rifare: `python3 -m research.programma7.trecentoquarantaduesima candele|funding|scambi|cancello|calcolo`.

## Versioni provate

Tre (A, B, C), più i controlli accanto. Tutte le righe, cancello compreso, in `research/trials/trecentoquarantaduesima.csv`. Elenchi delle operazioni (`libro_A`, `libro_C`; il nome non comincia con «operazioni» perché il controllo del periodo chiuso legge quei file come serie) in `risultati_trecentoquarantaduesima/`; quello di B, grande, in `research/data/x341/libri/` (`libro_B`, si rifà con `calcolo`).

## Risultati per versione (dollari)

| Versione | Entrate | Lordo | Spese | Funding | Netto | Vinte | Vincita media | Perdita media | Durata (minuti) | Senza i 10 giorni migliori |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 48.347 | -2.446 | 9.640 | -8 | -11.730 | 40,9% | 0,702 | -0,909 | 1,6 | -12.156 |
| B | 437.908 | -25.095 | 86.189 | -52 | -110.971 | 26,2% | 0,329 | -0,461 | 1,7 | -111.096 |
| C | 7.489 | -283 | 1.500 | -1 | -1.420 | 48,2% | 1,581 | -1,929 | 1,9 | -2.253 |

## Per anno (dollari)

| Versione | Anno | Entrate | Lordo | Spese | Funding | Netto operazioni | Vinte | Durata |
|---|---|---|---|---|---|---|---|---|
| A | 2021 | 17.806 | 20 | 3.514 | -4 | -3.498 | 42,0% | 1,4 |
| A | 2022 | 15.033 | -1.061 | 2.999 | -3 | -4.064 | 40,2% | 2,0 |
| A | 2023 | 6.375 | -260 | 1.288 | 0 | -1.548 | 43,1% | 1,6 |
| A | 2024 | 9.133 | -1.145 | 1.839 | -0 | -2.984 | 38,2% | 1,2 |
| B | 2021 | 163.443 | -6.216 | 31.986 | -35 | -38.238 | 27,7% | 1,5 |
| B | 2022 | 134.698 | -9.978 | 26.402 | -12 | -36.392 | 25,0% | 1,9 |
| B | 2023 | 48.326 | -3.167 | 9.699 | -0 | -12.867 | 26,9% | 2,1 |
| B | 2024 | 91.441 | -5.734 | 18.102 | -4 | -23.840 | 24,9% | 1,5 |
| C | 2021 | 2.411 | 447 | 477 | -0 | -30 | 49,4% | 1,7 |
| C | 2022 | 2.164 | -42 | 440 | -1 | -483 | 48,9% | 2,9 |
| C | 2023 | 1.199 | -141 | 240 | 0 | -381 | 46,7% | 1,6 |
| C | 2024 | 1.715 | -547 | 344 | -0 | -891 | 46,5% | 1,1 |

## Uscite, perdite peggiori, prezzi peggiori

| Versione | Limite | Mercato all'apertura | Scadenza | Fine dati | Cinque perdite peggiori | Peggiore perdita aperta | Somma delle perdite aperte peggiori |
|---|---|---|---|---|---|---|---|
| A | 29.005 | 19.194 | 147 | 1 | -71,5, -24,1, -23,5, -22,1, -22,0 | -99,4 | -58.739 |
| B | 282.434 | 154.748 | 723 | 3 | -72,9, -23,1, -22,6, -19,3, -18,5 | -99,4 | -245.326 |
| C | 4.445 | 2.998 | 46 | 0 | -68,7, -26,1, -22,3, -21,4, -20,8 | -99,4 | -20.189 |

## Controlli scritti prima e risultati accanto (non decidono)

| Versione | Controllo | Entrate | Netto | 2021 / 2022 / 2023 / 2024 |
|---|---|---|---|---|
| A | 20 volte l'ordine oltre il livello | 45.158 | -12.429 | -344,8% / -429,5% / -162,1% / -306,6% |
| A | copertura un minuto più tardi | 43.070 | -12.590 | -358,4% / -435,6% / -209,2% / -255,9% |
| A | uscita al livello | 48.347 | -15.405 | -467,0% / -534,0% / -185,8% / -353,7% |
| A | senza acquisto e vendita nello stesso minuto | 47.877 | -12.597 | -360,8% / -434,1% / -156,8% / -307,9% |
| A | senza i 20 giorni con più entrate | 35.482 | -8.381 | -200,4% / -259,4% / -152,1% / -226,2% |
| A | funding mancante a 0,15% | 48.347 | -11.738 | -323,3% / -409,7% / -152,1% / -288,6% |
| A | solo coperture fra 80% e 120% | 48.251 | -11.715 | -322,1% / -409,4% / -152,1% / -287,9% |
| B | 20 volte l'ordine oltre il livello | 390.897 | -106.537 | -3.748,3% / -3.434,8% / -1.220,8% / -2.249,8% |
| B | copertura un minuto più tardi | 382.963 | -101.964 | -3.576,6% / -3.375,4% / -1.157,5% / -2.087,0% |
| B | uscita al livello | 437.908 | -121.710 | -4.155,3% / -4.020,9% / -1.381,4% / -2.613,4% |
| B | senza acquisto e vendita nello stesso minuto | 434.045 | -113.158 | -3.912,2% / -3.709,7% / -1.300,5% / -2.393,5% |
| B | senza i 20 giorni con più entrate | 370.354 | -91.871 | -3.085,0% / -2.642,8% / -1.284,0% / -2.175,4% |
| B | funding mancante a 0,15% | 437.908 | -111.057 | -3.804,1% / -3.643,5% / -1.284,0% / -2.374,2% |
| B | solo coperture fra 80% e 120% | 436.568 | -110.704 | -3.794,4% / -3.622,8% / -1.284,0% / -2.369,2% |
| C | 20 volte l'ordine oltre il livello | 7.173 | -1.833 | 18,2% / -77,7% / -39,8% / -84,0% |
| C | copertura un minuto più tardi | 6.711 | -1.569 | -62,8% / -54,5% / -30,1% / -9,6% |
| C | uscita al livello | 7.489 | -3.396 | -42,6% / -104,2% / -58,5% / -134,3% |
| C | senza acquisto e vendita nello stesso minuto | 7.416 | -1.793 | 9,3% / -59,3% / -36,1% / -93,2% |
| C | senza i 20 giorni con più entrate | 4.491 | -513 | 16,5% / -21,8% / -47,6% / 1,6% |
| C | funding mancante a 0,15% | 7.489 | -1.422 | 24,0% / -51,5% / -35,4% / -79,3% |
| C | solo coperture fra 80% e 120% | 7.483 | -1.425 | 23,8% / -51,4% / -35,4% / -79,4% |

Movimento di tutta la moneta (anche il fratello oltre il livello nello stesso minuto) contro stacco del solo contratto sottile (netto delle operazioni):

| Versione | Tutta la moneta: entrate, netto | Solo il sottile: entrate, netto | Acquisti, netto | Vendite, netto |
|---|---|---|---|---|
| A | 39.861, -14.492 | 8.486, 2.398 | -5.968 | -6.126 |
| B | 354.498, -107.333 | 83.410, -4.003 | -49.839 | -61.496 |
| C | 5.985, -3.647 | 1.504, 1.863 | -1.271 | -513 |

La divisione si conosce solo a minuto finito: il gruppo «solo il sottile» ha per costruzione un prezzo di copertura favorevole. Il suo netto positivo non dimostra un vantaggio utilizzabile.

## Anomalie e possibili errori

* Lordo negativo in tutte e tre le versioni: si perde anche senza spese.
* Entrate con acquisto e vendita nello stesso minuto (vale l'acquisto): A 470, B 3863, C 73. Uscite con il fratello senza scambi in quel minuto: A 0, B 4, C 0.
* Coppie aperte insieme al massimo: A 42, B 43, C 40 (i riempimenti dello stesso minuto valgono tutti).
* Margine massimo stimato a leva 20 (prudente, ordini sui due lati): 1.270 USDT.
* **Il margine supera il conto di 1.000 USDT**: la sola garanzia vale 851 USDT all'inizio. La quota non si può abbassare abbastanza (i minimi e il contratto da 100 dollari sul Bitcoin lo impediscono): il conto NON è stato rifatto. Con un capitale più grande le percentuali si riducono in proporzione e i segni restano.
* La garanzia da sola rende: funding 368, costi -3,6 USDT. Il netto e l'esame la comprendono; le tabelle per anno e per versione delle operazioni no.
* Funding mancante pagato allo 0,05% (gambe di operazioni): A 86, B 857, C 22. Il caso a 0,15% cambia poco.
* 88 giorni di scambi non pubblicati da Binance: lì nessun riempimento.
* I cinque giorni mancanti del 2022 non sono riempiti. Candele e file degli scambi differiscono di poco in meno dello 0,3% dei minuti (controllate 3 coppie).
## Versioni non previste che proporrei

Nessuna.

## Domande aperte

Nessuna sulle regole.

## Cosa non è verificato

Posizione nella coda del libro (ignota); nessuna revisione indipendente del programma; il conto non ricontrollato operazione per operazione su un secondo programma; i numeri di margine sono una stima dall'alto.

## Letture delle regole scelte qui (oltre a quelle chiuse prima)

Scadenza = minuto del riempimento + 61; «oltre» in uscita è stretto; «uscita al livello» = gemello al livello con ordine limite e fratello alla chiusura di quel minuto; quantità della garanzia arrotondata al passo per eccesso (per difetto andrebbe sotto il minimo); spese della garanzia fuori dalle settimane dell'esame messe nella prima o nell'ultima; funding mancante controllato alle 00, 08 e 16 su tutte le gambe; i controlli «senza» tolgono operazioni dall'elenco già scelto, senza rifare la scelta.

## Insieme alla 341 (solo descrizione, dopo i due verdetti)

Somma delle due serie, ciascuna sul suo conto di 1.000 USDT, netto in dollari: A -18.287, B -155.916, C -2.787.
