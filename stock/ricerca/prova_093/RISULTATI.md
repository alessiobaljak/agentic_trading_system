# Prova 93: arbitraggio statistico sui residui (17 dicembre 2026, 2017-01-04 / 2024-12-30, 2.010 giorni, oltre i contanti, in pari coperta con SPY)
**Cosa può sbagliare:** (1) solo 9 fondi settoriali (XLRE e XLC non in casa, non scaricati); (2) corti solo su titoli «vendibili oggi» (distorsione dichiarata); (3) il verso sorteggiato del controllo ignora la regola «vendibile»; (4) 18 letture scelte in `VERIFICA.md` (regressione senza intercetta, finestre fino alla chiusura di t, media dei punteggi tolta dall'universo); (5) commit delle regole non verificato (git bloccato dal controllo dell'area); (6) serie con data di partenza dell'apertura, SPY chiusura su chiusura.
**Esito: non promettente.** Nessuna delle 5 varianti passa; tutte hanno guadagno lordo negativo o nullo, prima dei costi.
| Variante | operazioni | oltre i contanti l'anno (conto) | Sharpe | discesa | t robusto | prob. sconto N=9 (N=6) | batte SPY senza / con sconto | anni negativi |
|---|---|---|---|---|---|---|---|---|
| 1 componenti | 33.351 | −5,3% (−3,3%) | −1,15 | −36% | −3,22 | 0,00 (0,00) | 0,00 / 0,00 | 7 su 8 |
| 2 ETF di settore | 26.368 | −4,7% (−2,6%) | −0,59 | −34% | −1,73 | 0,00 (0,01) | 0,00 / 0,00 | 7 su 8 |
| 3 volume | 34.815 | −4,6% (−2,5%) | −0,97 | −32% | −2,73 | 0,00 (0,00) | 0,00 / 0,00 | 8 su 8 |
| 4 soglie alte | 7.912 | −2,4% (−0,2%) | −1,04 | −18% | −2,92 | 0,00 (0,00) | 0,00 / 0,00 | 7 su 8 |
| 5 tenuta 5 giorni | 44.650 | −5,9% (−3,8%) | −1,54 | −39% | −4,10 | 0,00 (0,00) | 0,00 / 0,00 | 7 su 8 |
| 6 a caso (1.000, seme 7) | | | mediana −1,09 | | | | | p5 −1,64, p95 −0,47, max +0,10 |
SPY tenuto oltre i contanti (stessi giorni, come 88 e 91): **Sharpe 0,72**, +12,2% l'anno, discesa −34%; soglia di sconto N=9: 0,37.
**Variante migliore per Sharpe: la 2 (ETF)**, ma −0,59 e sotto il 95° percentile del controllo (rango 0,90, soglia −0,47); la 1 sta al rango 0,42. Vicine: tutte negative; la 4 (meno scambi, 3,9 al giorno) perde meno (−0,2% sul conto) ma non guadagna.
Lordo prima dei costi (accanto): Sharpe lordo 1 −0,28, 2 −0,14, 3 −0,08, 4 −0,54, 5 −0,31; costo degli scambi della 1: 2,9% l'anno più prestito 1,2%, lordo −1,3%; della 2: 2,3% + 1,2%, lordo −1,1%. Operazioni da 4 a 8,6 giorni di durata; 3-22 scambi al giorno. Prestito 0%/3% sulla 2: −0,44 / −0,66.
Altro: beta 0,02-0,06, correlazione con lo SPY 0,06-0,15; 2017-2020 contro 2021-2024 (Sharpe) della 2: −0,16 contro −0,99, della 1: −0,77 contro −1,47; anni 2018/2020/2022 della 2: −5,8% / +9,4% / −5,2% (SPY −6,4% / +17,9% / −19,8%); quota del guadagno nei giorni con VIX sopra 25: vedi `risultati/controllo_dati.md` (guadagno complessivo negativo, la quota non ha senso).
Codice `prova.py` (8 test in `test_prova093_regole.py`, tutti passati); registro `varianti.csv` (6 righe, copia in `risultati/varianti.csv`); `risultati/` con serie, controllo e `varianti.json`.
**Varianti non previste (non eseguite):** verso opposto (rimbalzo → continuazione, come la 91 «con»); finestra di punteggio più lunga; XLRE e XLC. **Domande aperte:** (a) i due fondi mancanti si possono scaricare con il caricatore comune? (b) lo sconto «con sconto» per lo SPY resta una scelta della sessione principale (come 91).
