# Prova 94: risultati (17 dicembre 2026, periodo 2016-2024; regole `REGOLE.md`, letture `VERIFICA.md`)

**Cosa può sbagliare (prima di tutto).** (1) Il settore SIC c'è solo per il 74% delle piccole (95% delle grandi): 375 piccole per mese, circa 18 per gamba; non si scarica altro. (2) SIC di oggi, non storico; corti solo su titoli vendibili oggi. (3) Costi della regola (0,03% per lato) ottimisti per le piccole: con 0,10% per lato lo Sharpe peggiora (V1 da -0,13 a -0,53). (4) Le varianti 4 e 5 non hanno 252 giorni di storia nel 2016, quindi 2016 fermo (anno non positivo automatico, ma comunque falliscono anche dal 2017). (5) Partenza della variante 3 (4 settimane) e «solo 1 grande e 1 piccola» per settore sono mie scelte. (6) Codice non ancora committato.
**Esito: non promettente. Nessuna variante passa.** 6 varianti su 6 registrate in `varianti.csv` (copia in `risultati/`).

| variante | Sharpe oltre contanti | annuo oltre contanti | annuo sul conto | discesa max | t robusto | prob. con sconto N=10 (N=6 / N=91) | prob. battere SPY (con sconto) | anni non positivi | costo annuo |
|---|---|---|---|---|---|---|---|---|---|
| 1 settimana | -0,13 | -3,4% | -1,4% | -39% | -0,43 | 0,06 (0,08 / 0,01) | 0,00 (0,00) | 6: 2016 2018 2020 2022 2023 2024 | 2,87% |
| 2 giorno | -1,79 | -21,6% | -20,1% | -89% | -5,45 | 0,00 | 0,00 (0,00) | 8 | 13,94% |
| 3 quattro settimane | -0,58 | -9,0% | -7,2% | -61% | -1,97 | 0,00 | 0,00 (0,00) | 7 | 0,74% |
| **4 solo notizie grandi** (migliore) | **0,02** | -0,5% | 1,5% | -36% | 0,06 | 0,12 (0,17 / 0,03) | 0,01 (0,00) | 5: 2016 2017 2018 2022 2024 | 1,91% |
| 5 piccole lente | -0,13 | -2,5% | -0,6% | -44% | -0,40 | 0,05 (0,08 / 0,01) | 0,00 (0,00) | 6 | 2,59% |
| 6 controllo a caso (1.000 estrazioni, seme 7) | mediana -0,44; p5 -1,03; p95 0,07 | | | | | | | | |

* **SPY tenuto** (stesso periodo, oltre i contanti): Sharpe 0,74, annuo 12,4%, discesa -34%.
* **Controllo a caso:** la migliore fra 1-5 (variante 4, Sharpe 0,02) non supera il 95° percentile (0,07): rango 0,92; la 1 ha rango 0,83 (la 2 rango 0,00, la 3 0,33). Il caso rimescolato perde per i costi (mediana -0,44): la 1 è meglio del caso mediano ma dentro la dispersione.
* **Sensibilità alle vicine:** 1, 4 e 5 stanno tra -0,13 e 0,02 (nessun picco isolato); la giornaliera perde per costi (13,9% l'anno) e anche lordo (-8,5%): il ritardo «da 1 a 4 settimane» non c'è sul giorno né sul mese (lordo 4 settimane -6,6%). Lordo 1 settimana +1,7% l'anno contro 2,9% di costi e 1,0% di prestito.
* **Accanto (senza giudicare):** beta con lo SPY tra -0,03 e -0,14 (in pari); 2016-2019 contro 2020-2024 per la 1: Sharpe -0,14 / -0,13; anni 2018/2020/2022 (oltre i contanti) per la 1: -19,1% / -4,3% / -4,3%; prestito 0%: V1 -0,07, V4 0,07; correlazione con la serie giornaliera del rimbalzo settimanale (prova 4, variante 1): V1 -0,43, V4 -0,43, V5 -0,39, V3 -0,15, V2 -0,04 (la 1 è quasi l'opposto del rimbalzo: compra i settori saliti, non i caduti, quindi non è la stessa cosa); settori ammessi in media 34 a settimana, lunghe 17,9 e corte 17,9 piccole (V4 11,7; V5 7,6).
* **Anomalie:** nessun errore di motore o dati. Un limite: quota di SIC (sopra). Dal 2025 nessun dato letto (controllo e test passati).
* **Varianti non previste che propongo (non eseguite):** scambiare il verso (la giornaliera è molto negativa: forse rimbalzo, ma sarebbe ricerca di un risultato già visto); partenza diversa della variante 3; settori da un dato SIC storico più completo (serve un caricamento che non c'è).
* **Domande aperte:** (a) «N = tutte fino alla 91» letto come 91; (b) la probabilità di battere lo SPY «con sconto» è una lettura mia (come nella 91), il proprietario non ha deciso; nessuna delle due cambia l'esito.

Dettagli: `varianti.csv`, `risultati/varianti.json`, `risultati/controllo_dati.md`, `risultati/rendimenti_giornalieri.csv`, `risultati/segnali_V*.csv`, `risultati/controllo_a_caso.csv`; codice `prova.py`, test `test_prova094_regole.py` (8 passati). Letture scelte: elenco numerato in `VERIFICA.md`.
