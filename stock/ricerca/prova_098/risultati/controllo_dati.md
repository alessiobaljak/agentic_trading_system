# Controllo dei dati (prova 98)

* Quota azioni-giorno con CIK 95.3%; con CIK e SIC 95.3% (limite scritto: societa' quotate oggi, SIC di oggi).
* Calendario: 2016-01-04 - 2024-12-31 (2264 giorni); ultimo giorno <= 31/12/2024: True.
* Eventi con |A| >= 5%: 4864.

| variante | eventi con colleghi | colleghi medio | colleghi con stima | conto vero prima dell'uscita | errore medio stima (gg) | giorni tetto | ordini |
|---|---|---|---|---|---|---|---|
| V1 | 2881 su 4864 | 8.0 | 80% | 24% | -0.2 | 0 | 18695 |
| V2 | 2924 su 4864 | 8.4 | 81% | 59% | -0.1 | 0 | 19602 |
| V3 | 2876 su 4864 | 8.0 | 86% | 33% | -0.1 | 0 | 18799 |
| V4 | 2946 su 4864 | 8.6 | 0% | 52% | nan | 8 | 26840 |
| V5 | 2554 su 4864 | 7.2 | 100% | 18% | -0.2 | 0 | 13160 |

Eventi con colleghi per anno: V1: 2016:189, 2017:205, 2018:260, 2019:278, 2020:322, 2021:334, 2022:402, 2023:400, 2024:491; V2: 2016:191, 2017:212, 2018:268, 2019:282, 2020:323, 2021:337, 2022:406, 2023:407, 2024:498; V3: 2016:188, 2017:207, 2018:263, 2019:277, 2020:314, 2021:329, 2022:403, 2023:398, 2024:497; V4: 2016:193, 2017:213, 2018:268, 2019:286, 2020:324, 2021:339, 2022:413, 2023:407, 2024:503; V5: 2016:156, 2017:178, 2018:234, 2019:253, 2020:270, 2021:292, 2022:371, 2023:357, 2024:443
* Controllo a caso: 1000 estrazioni, seme 7, eventi saltati per estrazione: 0.0.
