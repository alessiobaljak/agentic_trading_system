# Prova 282, periodo chiuso (aperto una volta per richiesta del proprietario)

Dal 30 dicembre 2024 al 2026-12-13: 714 giorni, capitale riportato a 1 al 30 dicembre 2024. Programma `research/programma7/duecentottantaduesima_chiuso.py`, commit 94651db. Il motore parte dal 4 gennaio 2021 (lo stato dello stop e della banda viene dal passato). 300%, stop del conto vero (-35% dal massimo) controllato al minuto sul prezzo mark. Nessuna decisione: i numeri vanno al proprietario.

| serie | composto 2025-2026 | 2025 | 2026 | Sharpe | discesa più grande (al minuto) | stop nel periodo | peso massimo lunedì | peso massimo in settimana |
|---|---|---|---|---|---|---|---|---|
| F5 com'è | +240.8% | +95.8% | +71.9% | 1.75 | -45.0% | 1 (2026-08-06) | 43.5% | 45.5% |
| F5 con la tendenza | +2397.2% | +392.9% | +400.3% | 2.85 | -36.6% | 1 (2026-09-02) | 82.8% | 99.6% |
| F5T tetto 50% | +2430.9% | +392.3% | +407.7% | 2.82 | -37.2% | 1 (2026-09-02) | 50.0% | 68.5% |
| F5T tetto 30% | +1800.7% | +456.4% | +237.3% | 2.36 | -55.7% | 4 (2025-03-23, 2026-07-03, 2026-08-06, 2026-09-02) | 30.0% | 54.0% |

## Dal 4 gennaio 2021 con il guadagno sempre reinvestito

| serie | da 1.000 USDT | da 10.000 USDT | discesa giornaliera più grande dal 2021 |
|---|---|---|---|
| F5 com'è | 99,369 | 993,693 | -43.7% |
| F5 con la tendenza | 2,307,714 | 23,077,136 | -36.9% |
| F5T tetto 50% | 2,300,444 | 23,004,437 | -37.6% |
| F5T tetto 30% | 1,684,244 | 16,842,444 | -52.8% |

## Accanto, solo da mostrare: lo stop come il bot (massimo del conto per eccesso x1,003; funding nel valore, monete senza candele orarie dalla chiusura del giorno prima)

| serie | composto 2025-2026 | 2025 | 2026 | Sharpe | discesa più grande (al minuto) | stop nel periodo | da 1.000 USDT dal 2021 | da 10.000 USDT dal 2021 |
|---|---|---|---|---|---|---|---|---|
| F5 com'è | +242.4% | +95.8% | +72.7% | 1.76 | -44.8% | 1 (2026-08-06) | 98,754 | 987,539 |
| F5 con la tendenza | +2434.5% | +392.9% | +407.7% | 2.87 | -35.7% | 1 (2026-09-02) | 2,341,120 | 23,411,202 |
| F5T tetto 50% | +2524.3% | +392.3% | +426.4% | 2.81 | -52.6% | 1 (2026-08-06) | 2,378,743 | 23,787,434 |
| F5T tetto 30% | +2337.2% | +441.5% | +344.4% | 2.51 | -47.6% | 3 (2025-03-24, 2026-08-06, 2026-09-02) | 1,962,480 | 19,624,802 |

## Accanto, solo da mostrare: lo stop come il bot (massimo del conto per eccesso x1,01; funding nel valore, monete senza candele orarie dalla chiusura del giorno prima)

| serie | composto 2025-2026 | 2025 | 2026 | Sharpe | discesa più grande (al minuto) | stop nel periodo | da 1.000 USDT dal 2021 | da 10.000 USDT dal 2021 |
|---|---|---|---|---|---|---|---|---|
| F5 com'è | +243.7% | +95.8% | +73.3% | 1.77 | -44.5% | 1 (2026-08-06) | 100,738 | 1,007,384 |
| F5 con la tendenza | +1760.0% | +392.9% | +272.6% | 2.58 | -52.8% | 2 (2026-08-06, 2026-09-02) | 1,758,400 | 17,584,000 |
| F5T tetto 50% | +1604.9% | +338.3% | +284.1% | 2.48 | -52.5% | 3 (2025-03-27, 2026-08-06, 2026-09-02) | 1,503,120 | 15,031,200 |
| F5T tetto 30% | +2381.1% | +445.2% | +349.4% | 2.52 | -47.0% | 3 (2025-03-24, 2026-08-06, 2026-09-02) | 2,043,984 | 20,439,835 |

Giorni a rischio letti al minuto: 568 (limite 650); file 26091 (limite 30000); scaricati 8495; inoltre giorni presi dai file mensili 272. Le serie dei giorni sono in `risultati_duecentottantaduesima_chiuso/giorni_*_chiuso.csv.gz` (colonne giorno, rendimento, capitale_fine_giorno); i numeri interi in `risultati_chiuso.json`.
