# Prova 109: raggruppamenti di azioni venduti allo scoperto, coperti con SPY (regole 951b648; calcolo del 19/12/2026, codice non committato)
**Cosa può sbagliare:** (1) mancano 1.398 eventi senza barre su Alpaca (titoli ritirati, i più utili al corto: errore contro la strategia); (2) il prestito al 20% è una stima, sul 40% lo Sharpe di V1 cala a 0,51; (3) corti con perdite fino a -3,2 volte la posizione (NCTY, RMBL, CRK) non verificati su altra fonte; (4) tetto di 20 eventi: salta il 33% in V1 e il 56% in V3; (5) il controllo V7 (stessi titoli, data spostata) rende Sharpe 0,81, più di V1: conta l'essere titoli deboli, non il momento.
**Porta di copertura:** PASSA. 874 eventi con prezzi e filtri (2016: 58, 2017: 56, 2018: 53, 2019: 53, 2020: 142, 2021: 63, 2022: 104, 2023: 122, 2024: 223) su 3.830 con rapporto almeno 1 a 2. Scartati: 1.398 senza barre, 938 sotto 500.000 dollari, 286 sotto 2 dollari, 243 senza barra a D+1, 91 senza storia.
**Esito secondo le regole: NON promettente** (nessuna variante passa tutto). Varianti provate: 7 (`varianti.csv`). Sharpe oltre i contanti, t robusto, anni non positivi:
| V | eventi | Sharpe | t | prob. N=7 | batte SPY | anni non positivi | discesa |
|---|---|---|---|---|---|---|---|
| 1 corto 63, SPY | 530 | 0,76 | 2,89 | 0,97 | 0,52 | 2016, 2021 | -86% |
| 2 corto 21 | 803 | 0,68 | 2,58 | 0,94 | 0,39 | 2016, 2020 | -67% |
| 3 corto 126 | 329 | 0,89 | 3,54 | 0,99 | 0,72 | 2016 | -61% |
| 4 coperto IWM | 530 | 0,88 | 3,45 | 0,98 | 0,69 | 2021 | -79% |
| 5 almeno 1 a 10 | 366 | 0,60 | 2,27 | 0,99 | 0,16 | 2021 | -92% |
| 6 in difficoltà (-50%) | 304 | 0,87 | 3,80 | 1,00 | 0,76 | nessuno | -84% |
| 7 controllo a caso | 407 | 0,81 | 2,56 | 0,97 | 0,58 | 2018 | -36% |
Sharpe dello SPY tenuto oltre i contanti: 0,75. Con N = 10 e N = tutte (108 prove; 4.326 righe) le probabilità di V1 sono 0,96 e 0,93 / 0,86.
**V1 contro il controllo:** 200 controlli (semi 110-309) hanno Sharpe mediano 0,45 e 95° percentile 0,86; V1 (0,76) è al 92,5° percentile: sotto la soglia. V6 (0,87) e V3 (0,89) la supererebbero, ma la regola vale per V1.
**Cosa non passa:** V1: due anni negativi, t 2,89, non batte SPY, sotto il 95° percentile. V3: anno 2016 negativo, non batte SPY (0,72), 56% saltato per il tetto. V4: 2021 negativo, SPY 0,69. V6: unica senza anni negativi e con t 3,80, ma non batte lo SPY (probabilità 0,76, serve 0,80).
**Accanto (V1, non varianti, `risultati/risultati.json`):** lungo invece di corto Sharpe -1,25. Prestito 8%: 0,92; 40%: 0,51 (t 1,92); scarti +0,10: 0,75; un terzo non prestabile: 0,70 (429 eventi). Rendimento medio per evento (su 5%): V1 lordo 12,7%, netto 12,1%, costo 0,57%. Correlazione con SPY 0,01, con IWM -0,10 (V1).
**Letture scelte:** rapporto = old_rate/new_rate; D+1 = giorno di borsa dopo la prima barra uguale o dopo D; prezzo 2 dollari e valore scambiato sul grezzo, rendimenti sul prezzo corretto per i raggruppamenti; almeno 10 giorni di volumi su 20; eventi la cui uscita cade dopo il 2024 tolti (83 in V1); titolo senza barre prima dell'uscita: chiuso all'ultima barra (25 in V1); calo di V6 = chiusura del giorno prima di D contro 126 giorni di borsa prima; V7: spostamento avanti o indietro a caso, l'altro verso se esce dal 2016-2024, filtri ricalcolati, 200 controlli per il percentile; ordine d'ingresso e tetto per D e simbolo; contanti sul conto intero, nessun dividendo né costo sul fondo; costi di entrata e uscita su entrambe le gambe.
File: `prova.py`, `scarica.py`, `test_prova109_regole.py` (6 test passati), `varianti.csv`, `risultati/`. Il periodo 2025-2026 non è stato aperto.
