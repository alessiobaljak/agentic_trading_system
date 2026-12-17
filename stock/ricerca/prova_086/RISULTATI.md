# Prova 86: lo SPY sempre tenuto, più quota nella prima metà del mese (17 dicembre 2026). Esito: NON PROMETTENTE
**Cosa può sbagliare**: (a) il t robusto sta a 2,5-2,6 (sotto 3) e il 2018 e il 2022 sono negativi in tutte le varianti: il guadagno in più sul passato è piccolo rispetto al rumore; (b) 1993-2015 la V1 non batte lo SPY (Sharpe 0,51 contro 0,52) e nel 2006-2015 perde (0,23 contro 0,39); (c) le quote > 1 perdono di più nelle discese (marzo 2020 -25,5% contro -12,5% dello SPY); (d) DFF e contanti esistono solo dal 2006 (prima: prestito = solo +1%, contanti 0).
**Rimando**: regole `REGOLE.md` (commit 85002af); letture chiuse prima di ogni calcolo in `VERIFICA.md`; codice `prova.py` (riusa calendario e controllo a caso della 85, non modificata); test `test_prova086_regole.py` (9 passati); non committato.

| 2016-2024, oltre i contanti | giorni | Sharpe | annuo composto (sul conto) | discesa | t robusto | prob. N=9 (N=7 / N=85) | batte SPY | anni neg. | quota media; costo op./prestito l'anno |
|---|---|---|---|---|---|---|---|---|---|
| V1 1,5/0,5 | 2.264 | 0,77 | 15,1% (17,3%) | -36% | 2,55 | 0,95 (0,96 / 0,91) | 0,55 | 2018, 2022 | 1,01; 0,27% / 0,79% |
| V2 1,25/0,75 | 2.264 | 0,77 | 13,7% (16,0%) | -34% | 2,58 | 0,96 (0,96 / 0,91) | 0,55 | 2018, 2022 | 1,01; 0,14% / 0,39% |
| V3 1,5/1,0 | 2.264 | 0,76 | 16,2% (18,5%) | -42% | 2,55 | 0,95 (0,96 / 0,91) | 0,54 | 2018, 2022 | 1,26; 0,14% / 0,79% |
| V4 1,0/0,5 | 2.264 | 0,78 | 11,0% (13,2%) | -27% | 2,61 | 0,96 (0,96 / 0,92) | 0,56 | 2018, 2022 | 0,76; 0,13% / 0% |
| V5 placebo +10 giorni | 2.253 | 0,66 | 11,8% (14,0%) | -41% | 2,22 | 0,92 | 0,38 | 2018, 2022 | controllo |
| V7 contrario 0,5/1,5 | 2.264 | 0,47 | 7,4% (9,5%) | -35% | 1,60 | 0,81 | 0,19 | 2018, 2022 | controllo |
| V6 a caso (1.000, seme 7) | - | mediana 0,55; p90 0,72 | - | - | - | - | - | - | V1 sta al 96° rango |
| SPY tenuto | - | 0,73 | 12,2% (14,4%) | -34% | - | - | - | 2018, 2022 | - |

* **Migliore: V4** (Sharpe 0,78, niente leva, ma 11,0% l'anno contro 12,2% dello SPY e discesa -27%); per rendimento la V3 (16,2%, ma discesa -42%). Nessuna passa: restano il t sotto 3, due anni negativi e la probabilità di battere lo SPY 0,54-0,56 (sotto 0,80).
* **V1 e i controlli**: sopra il 90° percentile del caso (0,77 contro 0,72), sopra il placebo (0,77 contro 0,66; probabilità 0,62) e sopra il contrario (0,77 contro 0,47). 1993-2015 stesso ordine: V1 0,51, caso mediana 0,42 / p90 0,51, rango 0,91. L'effetto di calendario c'è come direzione, ma dà +0,04 di Sharpe sullo SPY (0,77 contro 0,73), troppo poco per 9 anni.
* **Sensibilità**: le 4 quote vicine danno Sharpe 0,76-0,78, t 2,55-2,61, tutte con 2018 e 2022 negativi; il prestito a 0% o 2% cambia lo Sharpe di 0,01 (0,78 / 0,76; `prestito_accanto.csv`). Correlazione giornaliera con la V1 della 85: 0,96.
* **Accanto** (V1): 2018 -6,3% (SPY -6,4%), 2020 +20,6% (SPY +17,9%), 2022 -25,2% (SPY -19,8%); marzo 2020 -25,5% (SPY -12,5%), aprile 2020 +14,0% (SPY +12,7%); quota sopra 1 in 1.157 giorni; ordini ogni giorno (la quota deriva e si riporta): costo operazioni 0,27% l'anno, prestito 0,79% (0,36% nel 2016, 1,66% nel 2024). 2006-2015: V1 2,6% contro 6,1% dello SPY; V2 4,5%, V3 5,1%.
* **Serie giornaliere** `risultati/rendimenti_giornalieri.csv`: **sul conto** (interessi dentro, non oltre i contanti), colonne V1-V5 e V7 (V5 si ferma ~10 giorni prima della fine 2024).
* **Anomalie / errori di motore**: nessuno. SPY oltre i contanti 12,2% e Sharpe 0,73 uguali alla 85. **Varianti non previste che proporrei (non eseguite)**: nessuna con un perché forte; la lezione sta sotto.
* **Domande aperte**: (1) «N = tutte fino alla 85» letto come N = 85; (2) placebo spostato in avanti (la regola non dice la direzione); (3) riporto ogni sera con deriva della quota (scambio ogni giorno, costo 0,27% l'anno): se la regola voleva riportare solo ai cambi di metà mese, il costo è più basso e non cambia l'esito; (4) V3 e V4 non hanno la stessa quota media dello SPY, il confronto resta come scritto.
* **Registro**: `risultati/varianti.csv` e `varianti.csv` (7 righe), `controllo_dati.md`, `varianti.json`, `controllo_a_caso.csv`.
