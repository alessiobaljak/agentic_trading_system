# Controllo dei dati (prova 90)

* Azioni-giorno dell'universo (dal giorno 2016-02-09): 1119500; con CIK 1067240 (95.3%); con CIK e almeno un 8-K nell'anno prima (classificabili) 964329 (86.1%).
* Simboli dei prezzi con CIK 1300 su 1472; con un file SEC e almeno un 8-K 1112.
* Balzi (|a| >= 4% e >= 2,5 sigma20, nell'universo, dal giorno 2016-02-03): 21189; con classe nota (con o senza) 17682; ne' l'una ne' l'altra 35; senza CIK o senza 8-K nell'anno 3472.
* Balzi con |a| oltre il 50% (possibili errori di dati o fusioni): 49; senza prezzo di apertura il giorno dopo: 4.

## Balzi per anno e classe (verso: su/giu)

| anno | con su | con giu | senza su | senza giu | nessuna classe |
|---|---|---|---|---|---|
| 2016 | 275 | 285 | 404 | 441 | 421 |
| 2017 | 301 | 300 | 314 | 375 | 424 |
| 2018 | 339 | 375 | 360 | 525 | 469 |
| 2019 | 376 | 322 | 339 | 475 | 380 |
| 2020 | 321 | 328 | 1170 | 1107 | 527 |
| 2021 | 324 | 310 | 785 | 557 | 404 |
| 2022 | 381 | 403 | 781 | 877 | 361 |
| 2023 | 408 | 416 | 680 | 679 | 238 |
| 2024 | 494 | 452 | 745 | 658 | 283 |

## Depositi 8-K per ora di accettazione (New York, tutti i depositi 2014-2024)

| ora | depositi |
|---|---|
| 06 | 10987 |
| 07 | 13725 |
| 08 | 12365 |
| 09 | 6856 |
| 10 | 2202 |
| 11 | 2058 |
| 12 | 1976 |
| 13 | 1867 |
| 14 | 2116 |
| 15 | 2311 |
| 16 | 58193 |
| 17 | 18338 |
| 18 | 2138 |
| 19 | 1365 |
| 20 | 1117 |
| 21 | 1240 |
| 22 | 8 |

Test: `test_prova090_regole.py` (nessun deposito dopo le 16:00 di t, entrata all'apertura di t+1, ora legale, voci 9.01 sola e 5.07 sola escluse, copertura SPY, controllo 6 a 30 giorni, nessun dato dal 2025).
