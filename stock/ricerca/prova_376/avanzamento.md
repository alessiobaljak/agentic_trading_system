# Prova 376: avanzamento

Una riga per prova, con le spese vere, sulla versione fissata. Le altre versioni sono in `varianti.csv`.

| ora | prova | versioni | fissata | guadagno l'anno del conto | discesa | SPY l'anno | discesa SPY | t robusto | probabilità con sconto | contro lo SPY | anni in perdita dal 2021 | condizioni 1 / 2 / 3 | mesi in guadagno su 100 | versioni che passano la 2 | nota |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 16:55 | 89  | 6 | V1 | 4.45% | -7.9% | 19.88% | -24.5% | 1.63 | 0.56 | 0.01/0.00 | nessuno | no / no / no | 56 | 1 | 5 versioni piu il controllo a caso contate come 6 |
| 16:56 | 68  | 6 | V1 | 3.10% | -7.5% | 14.83% | -33.7% | 1.01 | 0.72 | 0.09/0.02 | 2021 2023 | no / no / no | 85 | 0 |  |
| 16:56 | 8  | 6 | 3|1559 | -1.57% | -22.7% | 19.44% | -24.5% | -2.52 | 0.01 | 0.00/0.00 | 2021 2022 2023 2024 | no / no / no | 44 | 0 | fissata = migliore del 2016-2020 |
| 16:56 | 14 | 0 | | | | | | | | | | | | | non rifatta: tutte le versioni sono su azioni singole (50 lunghe e 50 corte fra le 500 piu scambiate), escluse dalle regole |
| 16:58 | 164  | 480 | SPY|verso30|p0.5|s1.0 | 2.58% | -22.3% | 14.41% | -33.7% | 0.33 | 0.00 | 0.04/0.00 | 2022 2023 2024 | no / no / no | 53 | 0 | fissata = criterio del codice d'origine sul 2016-2020 |
| 16:58 | 164 stop al prezzo esatto | 480 | SPY|verso30|p0.5|s1.0 | 2.62% | -22.7% | 14.41% | -33.7% | 0.34 | 0.00 | 0.04/0.00 | 2022 2023 2024 | no / no / no | 54 | 0 | accanto: prezzo dello stop d'origine, spese vere |
| 17:00 | 343 | 0 | | | | | | | | | | | | | non rifatta: le versioni operano su USO, UCO e SCO, non sui fondi di questa prova; nessuno scarto misurato per loro |
| 17:02 | 314 | 0 | | | | | | | | | | | | | non rifatta: le versioni operano su VIXY, fondo sulla volatilita, non sui fondi di questa prova |
| 17:02 | 1  | 3 | 2 QQQ | 10.06% | -27.6% | 14.41% | -33.7% | 2.04 | 0.96 | 0.38/0.11 | 2022 | no / no / no | 66 | 0 | fissata = migliore del 2016-2020 |
| 17:03 | 17  | 6 | v3 peso 1 | 4.81% | -3.6% | 14.60% | -33.7% | 2.97 | 1.00 | 0.79/0.02 | 2021 | no / no / no | 81 | 0 | fissata = migliore del 2016-2020 |
| 17:03 | 57  | 4 | V4_QQQ_tutte_le_riaperture | 8.09% | -22.6% | 14.41% | -33.7% | 2.39 | 0.97 | 0.60/0.07 | 2022 | no / no / no | 58 | 0 | fissata = migliore del 2016-2020 |
| 17:03 | 135  | 6 | V5 | 16.95% | -34.8% | 14.41% | -33.7% | 2.65 | 0.96 | 0.59/0.62 | 2022 | no / no / no | 69 | 0 | fissata = migliore del 2016-2020 |
| 17:03 | 222  | 3 | A | 4.17% | -7.8% | 14.61% | -33.7% | 1.15 | 0.57 | 0.13/0.00 | 2023 2024 | no / no / no | 67 | 0 | fissata nel codice |
| 17:03 | 239  | 3 | V1 | 6.57% | -11.7% | 14.41% | -33.7% | 1.96 | 0.90 | 0.21/0.00 | 2022 | no / no / no | 75 | 0 | fissata nel codice |
| 17:03 | 317  | 3 | A | 0.38% | -18.6% | 14.61% | -33.7% | -0.77 | 0.02 | 0.00/0.00 | 2021 2022 2023 2024 | no / no / no | 61 | 0 | fissata nel codice; spese d'origine già vere |
| 17:03 | 361  | 3 | V0 | 16.74% | -22.0% | 15.37% | -33.7% | 3.43 | 1.00 | 0.80/0.34 | 2022 | si / no / no | 70 | 0 | fissata nel codice; spese d'origine già vere |
| 17:05 | 126  | 6 | V4 | 7.51% | -36.9% | 14.41% | -33.7% | 1.37 | 0.26 | 0.14/0.03 | 2021 2022 2023 | no / no / no | 50 | 0 | fissata = criterio del codice d'origine sul 2016-2020 |
| 17:05 | 19 stretta | 3 | VWAP|forma=fondi_sempre_dentro|decisione=30|verso=con | 0.58% | -25.1% | 19.58% | -24.5% | -0.19 | 0.42 | 0.00/0.00 | 2022 2023 | no / no / no | 50 | 0 | le 3 versioni fatte solo sui fondi; fissata = migliore del 2016-2020 |
| 17:06 | 19 larga | 414 | IMPULSO|L=30|soglia=0.5|tenuta=60|verso=contro|volume=si | 2.63% | -1.5% | 19.58% | -24.5% | 1.51 | 0.01 | 0.03/0.00 | 2021 2024 | no / no / no | 91 | 0 | la parte sui fondi delle versioni titolo per titolo; fissata = migliore del 2016-2020 |
| 17:06 | 19 larga stop al prezzo esatto | 414 | IMPULSO|L=30|soglia=0.5|tenuta=60|verso=contro|volume=si | 2.63% | -1.5% | 19.58% | -24.5% | 1.51 | 0.01 | 0.03/0.00 | 2021 2024 | no / no / no | 91 | 0 | accanto: prezzo dello stop d'origine, spese vere |
| 17:07 | 84  | 6 | V6 | 2.62% | -13.2% | 15.36% | -33.7% | 0.45 | 0.28 | 0.02/0.00 | 2022 2023 | no / no / no | 64 | 0 | fissata = migliore del 2016-2020 |
| 17:18 | 126 stop al prezzo esatto | 6 | V4 | 7.51% | -36.9% | 14.41% | -33.7% | 1.37 | 0.30 | 0.14/0.03 | 2021 2022 2023 | no / no / no | 50 | 0 | accanto: prezzo dello stop d'origine, spese vere |
| 17:32 | 279  | 3 | B | 8.42% | -27.9% | 14.72% | -32.1% | 1.58 | 0.80 | 0.13/0.03 | 2022 | no / no / no | 60 | 0 | fissata nel codice; spese d'origine già vere |
