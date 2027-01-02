# Prova 381 (miglioratore): F5 con un freno alla leva che cresce da sola dentro la settimana. Risultati sul 2021-2024

Calcolo di strategy-improver, 2 gennaio 2027; pagina messa insieme dalla sessione principale dai file di `risultati_trecentottantunesima/`. Regole: `TRECENTOTTANTUNESIMA.md`. **La prova non è vergine** (dichiarato nelle regole). In revisione; il 2025-2026 è chiuso.

**A (limite a 4/3 della leva, tutto in proporzione) passa i sei punti su F5 e su F5 con la tendenza e il tetto; B anche; C solo su F5.** Secondo le regole vale A. Il freno interviene in 7 settimane su F5 e 5 sull'altra, al 300%: una sola, l'8 febbraio 2021, fa tutto il vantaggio; senza quella il freno costa qualcosa.

| serie | annuo | annuo 2022-24 | discesa min (ore) | discesa 22-24 | stop | mesi+ | anni+ | lordo max | ore>4 | ore>5 | ritocchi (sett) | spese ritocchi/anno | esame |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| orig_F5_300 | 125.5% | 73.5% | -46.4% (-46.4%) | -46.4% | 2 | 32 | 4 | 6.44 | 147 | 9 | 0 (0) | 0.00% | PROMETTENTE |
| A_F5_300 | 127.8% | 74.5% | -45.0% (-45.0%) | -45.0% | 1 | 32 | 4 | 4.12 | 8 | 0 | 280 (7) | 0.13% | PROMETTENTE |
| B_F5_300 | 129.1% | 74.9% | -44.6% (-44.6%) | -44.6% | 1 | 32 | 4 | 4.10 | 8 | 0 | 280 (7) | 0.13% | PROMETTENTE |
| C_F5_300 | 130.7% | 79.5% | -36.2% (-36.2%) | -36.2% | 1 | 33 | 4 | 3.90 | 0 | 0 | 13247 (153) | 0.66% | PROMETTENTE |
| orig_F5_200 | 82.0% | 50.1% | -28.6% (-28.6%) | -28.6% | 0 | 33 | 4 | 4.07 | 1 | 0 | 0 (0) | 0.00% | PROMETTENTE |
| A_F5_200 | 80.0% | 50.1% | -28.2% (-28.2%) | -28.2% | 0 | 34 | 4 | 2.72 | 0 | 0 | 212 (6) | 0.07% | PROMETTENTE |
| B_F5_200 | 80.9% | 50.3% | -27.9% (-27.9%) | -27.9% | 0 | 34 | 4 | 2.72 | 0 | 0 | 212 (6) | 0.07% | PROMETTENTE |
| C_F5_200 | 78.2% | 49.1% | -26.5% (-26.5%) | -26.5% | 0 | 34 | 4 | 2.52 | 0 | 0 | 8065 (139) | 0.37% | PROMETTENTE |
| orig_F5TB_300 | 208.3% | 194.4% | -42.0% (-42.0%) | -35.9% | 3 | 32 | 4 | 6.44 | 92 | 9 | 0 (0) | 0.00% | PROMETTENTE |
| A_F5TB_300 | 215.5% | 192.5% | -37.2% (-37.2%) | -35.9% | 2 | 33 | 4 | 4.12 | 6 | 0 | 172 (5) | 0.10% | PROMETTENTE |
| B_F5TB_300 | 215.7% | 192.2% | -37.2% (-37.2%) | -35.9% | 2 | 33 | 4 | 4.10 | 6 | 0 | 171 (5) | 0.10% | PROMETTENTE |
| C_F5TB_300 | 206.7% | 184.3% | -35.9% (-35.9%) | -35.9% | 1 | 32 | 4 | 3.90 | 0 | 0 | 11155 (151) | 0.71% | PROMETTENTE |
| orig_F5TB_200 | 125.1% | 112.8% | -26.7% (-26.2%) | -25.3% | 0 | 34 | 4 | 4.07 | 1 | 0 | 0 (0) | 0.00% | PROMETTENTE |
| A_F5TB_200 | 125.4% | 112.8% | -25.4% (-25.4%) | -25.3% | 0 | 35 | 4 | 2.75 | 0 | 0 | 110 (4) | 0.05% | PROMETTENTE |
| B_F5TB_200 | 125.8% | 112.8% | -25.4% (-25.4%) | -25.3% | 0 | 35 | 4 | 2.75 | 0 | 0 | 109 (4) | 0.05% | PROMETTENTE |
| C_F5TB_200 | 120.6% | 108.7% | -25.1% (-25.1%) | -25.1% | 0 | 32 | 4 | 2.52 | 0 | 0 | 7932 (144) | 0.41% | PROMETTENTE |

«discesa min» è riletta al minuto dove i minuti ci sono; «mesi+» su 48, «anni+» su 4; «senza il 2021» nelle colonne 2022-24.

## Controlli e letture (dal programma)
```
solo_ore A F5 punti 2-6 tutti si
solo_ore B F5 punti 2-6 tutti si
solo_ore C F5 punti 2-6 tutti si
solo_ore A F5TB punti 2-6 tutti si
solo_ore B F5TB punti 2-6 tutti si
solo_ore C F5TB non passa i punti 4,6
ripartenza_275 A F5 punti 2-6 tutti si
ripartenza_275 B F5 punti 2-6 tutti si
ripartenza_275 C F5 punti 2-6 tutti si
ripartenza_275 A F5TB punti 2-6 tutti si
ripartenza_275 B F5TB punti 2-6 tutti si
ripartenza_275 C F5TB non passa i punti 4,6
ritardo_un_ora A F5 punti 2-6 tutti si
ritardo_un_ora B F5 punti 2-6 tutti si
ritardo_un_ora C F5 non passa i punti 2
ritardo_un_ora A F5TB punti 2-6 tutti si
ritardo_un_ora B F5TB punti 2-6 tutti si
ritardo_un_ora C F5TB non passa i punti 4
spese_ritocchi_triple A F5 punti 2-6 tutti si
spese_ritocchi_triple B F5 punti 2-6 tutti si
spese_ritocchi_triple C F5 non passa i punti 2
spese_ritocchi_triple A F5TB punti 2-6 tutti si
spese_ritocchi_triple B F5TB punti 2-6 tutti si
spese_ritocchi_triple C F5TB non passa i punti 4,6
F5 300 orig stop ore ['2021-02-13 03:--', '2024-01-12 14:--'] anni {'2021': '392%', '2022': '53%', '2023': '38%', '2024': '147%'} funding/anno -30.5% spese 4.8% manca 13%
F5 300 A stop ore ['2024-03-18 01:--'] anni {'2021': '403%', '2022': '53%', '2023': '38%', '2024': '151%'} funding/anno -30.4% spese 4.8% manca 22%
F5 300 B stop ore ['2024-01-12 14:--'] anni {'2021': '411%', '2022': '53%', '2023': '38%', '2024': '153%'} funding/anno -30.2% spese 4.8% manca 22%
F5 300 C stop ore ['2024-03-22 06:--'] anni {'2021': '386%', '2022': '51%', '2023': '50%', '2024': '154%'} funding/anno -29.4% spese 5.2% manca 23%
F5 200 orig stop ore [] anni {'2021': '223%', '2022': '34%', '2023': '34%', '2024': '87%'} funding/anno -20.5% spese 3.1% manca 22%
F5 200 A stop ore [] anni {'2021': '209%', '2022': '34%', '2023': '34%', '2024': '88%'} funding/anno -20.2% spese 3.2% manca 34%
F5 200 B stop ore [] anni {'2021': '214%', '2022': '34%', '2023': '34%', '2024': '88%'} funding/anno -20.1% spese 3.2% manca 34%
F5 200 C stop ore [] anni {'2021': '203%', '2022': '33%', '2023': '33%', '2024': '87%'} funding/anno -19.8% spese 3.4% manca 37%
F5TB 300 orig stop ore ['2021-02-13 03:--', '2021-09-02 21:--', '2024-05-29 16:--'] anni {'2021': '251%', '2022': '141%', '2023': '206%', '2024': '245%'} funding/anno -37.7% spese 6.9% manca 13%
F5TB 300 A stop ore ['2021-09-02 21:--', '2024-05-29 16:--'] anni {'2021': '292%', '2022': '141%', '2023': '206%', '2024': '239%'} funding/anno -37.7% spese 6.9% manca 22%
F5TB 300 B stop ore ['2021-09-02 21:--', '2024-05-29 16:--'] anni {'2021': '294%', '2022': '141%', '2023': '206%', '2024': '238%'} funding/anno -37.6% spese 6.9% manca 22%
F5TB 300 C stop ore ['2024-05-31 23:--'] anni {'2021': '281%', '2022': '138%', '2023': '194%', '2024': '227%'} funding/anno -36.7% spese 7.3% manca 23%
F5TB 200 orig stop ore [] anni {'2021': '165%', '2022': '84%', '2023': '117%', '2024': '141%'} funding/anno -25.4% spese 4.5% manca 22%
F5TB 200 A stop ore [] anni {'2021': '166%', '2022': '84%', '2023': '117%', '2024': '141%'} funding/anno -25.2% spese 4.6% manca 34%
F5TB 200 B stop ore [] anni {'2021': '168%', '2022': '84%', '2023': '117%', '2024': '141%'} funding/anno -25.1% spese 4.6% manca 34%
F5TB 200 C stop ore [] anni {'2021': '159%', '2022': '83%', '2023': '112%', '2024': '133%'} funding/anno -24.6% spese 4.8% manca 37%
```
