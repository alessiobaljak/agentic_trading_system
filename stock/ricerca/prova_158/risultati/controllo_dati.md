# Controllo dei dati (prova 158)

## Yahoo

| Fondo | dal | al | righe | mancanti sul calendario di IEF | vuoti o <=0 | date doppie | giorni a volume zero |
|---|---|---|---|---|---|---|---|
| LQD | 2002-07-30 | 2024-12-31 | 5645 | 0 | 0 | 0 | 0 |
| MUB | 2007-09-10 | 2024-12-31 | 4358 | 0 | 0 | 0 | 0 |
| MBB | 2007-03-16 | 2024-12-31 | 4480 | 0 | 0 | 0 | 1 |
| TIP | 2003-12-05 | 2024-12-31 | 5303 | 0 | 0 | 0 | 0 |
| PFF | 2007-03-30 | 2024-12-31 | 4470 | 0 | 0 | 0 | 0 |
| IEF | 2002-07-30 | 2024-12-31 | 5645 | 0 | 0 | 0 | 0 |
| SPY | 2002-01-02 | 2024-12-31 | 5789 | 0 | 0 | 0 | 0 |

## Distribuzioni (Yahoo) rispetto alla finestra (giorni di rendimento T-2, T-1, T0)

| Fondo | periodo | stacchi | dentro la finestra | il primo giorno del mese | date dentro |
|---|---|---|---|---|---|
| LQD | 2008-2015 | 95 | 2 | 87 | 2008-12-29, 2009-12-29 |
| LQD | 2016-2024 | 108 | 0 | 99 |  |
| MUB | 2008-2015 | 95 | 2 | 87 | 2008-12-29, 2009-12-29 |
| MUB | 2016-2024 | 108 | 0 | 99 |  |
| MBB | 2008-2015 | 94 | 2 | 87 | 2008-12-29, 2009-12-29 |
| MBB | 2016-2024 | 102 | 0 | 96 |  |
| TIP | 2008-2015 | 67 | 1 | 63 | 2009-12-29 |
| TIP | 2016-2024 | 81 | 0 | 74 |  |
| PFF | 2008-2015 | 95 | 2 | 85 | 2008-12-29, 2009-12-29 |
| PFF | 2016-2024 | 108 | 0 | 92 |  |
| IEF | 2008-2015 | 96 | 2 | 88 | 2008-12-29, 2009-12-29 |
| IEF | 2016-2024 | 108 | 0 | 99 |  |
| SPY | 2008-2015 | 32 | 0 | 0 |  |
| SPY | 2016-2024 | 36 | 0 | 0 |  |

## Alpaca 2016-2024: stacchi ricavati dal rapporto rettificato/grezzo, contro Yahoo

| Fondo | stacchi Yahoo | stacchi Alpaca | solo Yahoo | solo Alpaca | frazionamenti Yahoo |
|---|---|---|---|---|---|
| LQD | 108 | 107 | 1 ['2016-08-01'] | 0 [] | 0 |
| MUB | 108 | 107 | 1 ['2016-08-01'] | 0 [] | 0 |
| MBB | 102 | 97 | 6 ['2016-08-01', '2018-12-18', '2019-12-19', '2021-08-02', '2021-09-01', '2021-10-01'] | 1 ['2016-03-01'] | 0 |
| TIP | 81 | 70 | 11 ['2016-06-01', '2016-08-01', '2017-10-02', '2018-02-01', '2018-11-01', '2019-05-01'] | 0 [] | 0 |
| PFF | 108 | 108 | 0 [] | 0 [] | 0 |
| IEF | 108 | 92 | 16 ['2016-08-01', '2020-09-01', '2020-10-01', '2020-11-02', '2020-12-01', '2020-12-17'] | 0 [] | 0 |
| SPY | 36 | 34 | 2 ['2016-03-18', '2018-06-15'] | 0 [] | 0 |

## Differenza fra le due fonti (rendimento aggiustato giornaliero Yahoo meno Alpaca), 2016-2024: solo le differenze

| Fondo | giorni confrontati | mancanti in Alpaca | media assoluta (punti base) | massima (punti) e data | giorni oltre 0,5 punti | scarto annuo massimo (punti) | di cui nella finestra: media assoluta (punti base), massima (punti) |
|---|---|---|---|---|---|---|---|
| LQD | 2263 | 0 | 1.0 | 4.09 il 2020-03-16 | 4 | 0.28 | 0.6; 0.20 |
| MUB | 2263 | 0 | 0.7 | 1.37 il 2020-03-12 | 4 | 0.27 | 0.4; 0.09 |
| MBB | 2263 | 0 | 0.4 | 0.19 il 2016-03-01 | 0 | 0.14 | 0.4; 0.01 |
| TIP | 2263 | 0 | 0.4 | 0.39 il 2016-08-01 | 0 | 0.40 | 0.3; 0.01 |
| PFF | 2263 | 0 | 1.4 | 0.11 il 2020-03-30 | 0 | 0.04 | 1.6; 0.11 |
| IEF | 2263 | 0 | 0.4 | 0.14 il 2016-08-01 | 0 | 0.13 | 0.4; 0.02 |
| SPY | 2263 | 0 | 2.1 | 2.69 il 2020-03-13 | 7 | 0.58 | 2.1; 0.32 |

## Scambiato mediano al giorno 2016-2024 (Alpaca, chiusura grezza per volume), milioni di dollari

| Fondo | mediano 2016-2024 | mediano dell'anno più basso | giorni senza barra |
|---|---|---|---|
| LQD | 1508 | 546 (2016) | 0 |
| MUB | 131 | 45 (2016) | 0 |
| MBB | 122 | 45 (2016) | 0 |
| TIP | 208 | 113 (2019) | 0 |
| PFF | 122 | 89 (2017) | 0 |
| IEF | 498 | 189 (2017) | 0 |
| SPY | 25636 | 16453 (2017) | 0 |
