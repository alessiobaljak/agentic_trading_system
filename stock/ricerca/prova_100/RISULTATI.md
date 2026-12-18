# Prova 100: risultati (2016-2024, periodo chiuso mai aperto; codice `prova.py`, regole `REGOLE.md`, letture `VERIFICA.md`)
**Cosa può sbagliare**: solo società quotate oggi e corti solo se vendibili oggi; salto e conferma sulle barre 9:30 (p97) e 10:00 (p14) senza controllo con un'altra fonte; 4 eventi con salto oltre il 40% (forse divisioni) non tolti; costi principali 0,05% + 0,02% (le regole scrivevano 0,01%, vedi «Letture»); il codice non è ancora committato.
**Esito: non promettente.** Nessuna delle 5 varianti passa l'esame; 6 varianti registrate in `varianti.csv` (6 righe, nessuna fallita).
**Copertura** (`risultati/controllo_dati.md`): 14.433 conti prima delle 9:30 su titoli dell'universo, barre 9:30 e 10:00 presenti per il 100% (3.534 con salto giornaliero ≥ 5%, 100%); ogni anno almeno 1.335 eventi (almeno 260 con salto ≥ 5%): misurabile. Orario sbagliato: 0.

| variante | eventi | Sharpe oltre contanti (lordo) | annuo oltre | discesa | t robusto | prob. sconto N=10 / 6 / 99 | prob. batte SPY (con sconto) | anni non positivi |
|---|---|---|---|---|---|---|---|---|
| 1 (5%, 15:30) | 1.783 | -0,10 (0,78) | -0,3% | -10% | -0,28 | 0,16 / 0,19 / 0,08 | 0,01 (0,00) | 2017-20, 22, 23 |
| 2 (5%, chiusura) | 1.783 | **-0,05** (0,80) | -0,2% | -10% | -0,14 | 0,20 / 0,23 / 0,10 | 0,01 (0,00) | 2017-20, 22, 23 |
| 3 (5%, |C|≥0,5%) | 1.531 | -0,07 (0,70) | -0,2% | -10% | -0,18 | 0,19 / 0,23 / 0,10 | 0,01 (0,00) | 2017-20, 22, 23 |
| 4 (3%) | 3.006 | -0,22 (0,95) | -0,7% | -16% | -0,61 | 0,10 / 0,12 / 0,04 | 0,00 (0,00) | 2017, 19-23 |
| 5 (senza conferma) | 3.419 | -0,43 (0,65) | -1,6% | -23% | -1,38 | 0,02 / 0,03 / 0,01 | 0,00 (0,00) | 2017-23 |
SPY tenuto: Sharpe 0,74, annuo 12,4%, discesa -34%. Rendimento annuo sul conto della migliore (2): 1,8% (contanti compresi).
**Lordo contro costi (variante 2)**: lordo 20,8 punti base per evento (lunghi 16,7 su 863, corti 28,5 su 920), costi 21,5 più prestito 0,6 punti base sul valore: lordo non è il doppio dei costi, è alla pari. Sharpe lordo 0,80; con ordine limite 0,32; con commissione 0,01% 0,44; prestito 0%/3% poco diverso.
**Controllo a caso (variante 6, 1.000 estrazioni, seme 7)**: mediana -1,92, 95° percentile -1,37: la migliore (variante 2, -0,05) è sopra, quindi la scelta del titolo conta, ma resta sotto lo zero.
**Conferma**: la 5 (senza conferma) è molto peggio della 2 (Sharpe -0,43 contro -0,05; lordo 12 contro 21 punti base): la conferma toglie le perdite dei lunghi (7 contro 17 punti base).
**Accanto, senza giudicare**: beta con lo SPY -0,00, correlazione -0,01; 2018 -1,6% (SPY -6,4%), 2020 -2,1% (SPY +17,9%), 2022 -1,9% (SPY -19,8%); Sharpe 2016-2019 -0,45 contro 2020-2024 +0,18; netto annuo per anno (somma, variante 2): 2016 +1,5, 2017 -0,3, 2018 -1,6, 2019 -3,3, 2020 -2,1, 2021 +1,8, 2022 -1,8, 2023 -1,2, 2024 +5,8; eventi per anno variante 2: 136, 157, 160, 199, 173, 192, 227, 233, 306. Quota del movimento (da chiusura di ieri all'uscita) già fatta alle 10:00: 98% (misura poco informativa: il salto sta quasi tutto nell'apertura).
**Letture da scegliere** (tutte in `VERIFICA.md`): costi principali 0,05% a mercato (come 14 e 97 e decisione del 7 novembre) invece di 0,01% scritto; catena a 20 giorni; titoli entrano solo se hanno anche la barra di uscita; giorni senza barra SPY fermi (0 eventi persi, controllato); controllo a caso ripesca fra i titoli validi dello stesso giorno e verso; la 5 non conta per la condizione sul controllo; test in `test_prova100_regole.py` (8 passati).
