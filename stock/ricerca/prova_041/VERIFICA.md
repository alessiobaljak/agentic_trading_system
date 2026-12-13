# Prova 41: verifica delle regole prima del calcolo (13 dicembre 2026)

Scritta PRIMA di calcolare qualsiasi rendimento. Regole lette: `REGOLE.md` (5 varianti). Non ho potuto controllare con `git log` che le regole siano committate (il blocco
dell'area sulla storia di git lo vieta): mi fido del commit ced95b7 del brief; `git status` non mostra modifiche al file. Codice riusato senza modifiche: `prova_036/prova.py`
(dati, voti, peso V1, simulazione, misure), `prova_034/prova.py` (segnale e posizione della 34 per il confronto), `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`.
Il voto_S della 42 non è importato: è riscritto qui con la stessa definizione delle regole (poi confrontato come controllo, non modificato). Dati: SPY, VIX, VIX3M senza buchi
nei giorni dello SPY 2008-2024 (controllato nel codice: se manca un dato la variante risulta FALLITA e registrata).

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | voto_S, S = VIX/VIX3M | Colonna Close di `p34_yahoo_VIX.csv` e `p34_yahoo_VIX3M.csv` sui giorni dello SPY; voto 1 se S < soglia (stretto), altrimenti 0. Soglie 0,95 e 1,00. |
| 2 | Media e prodotto | media: (w36 + voto_S)/2; prodotto: w36 × voto_S; con w36 = V1 (media dei 17 voti) del codice della 36 importato. Poi `shift(2)`, simulazione della 36 (0,02% per lato, SEC 0,00206% sulle vendite, contanti a zero, mai corto). |
| 3 | Variante 5, momento dell'ordine | Prezzi di apertura aggiustati A(d) = Open(d) × AdjClose(d)/Close(d). Il peso w36(t) (deciso alla chiusura di t) vale dall'apertura di t+2: guadagna il tratto apertura t+2 → apertura t+3. Per restare dentro il 2024 etichetto il tratto con il giorno finale: rendimento del giorno d = A(d)/A(d-1) − 1 e posizione(d) = w36(d-3) (cioè `shift(3)`), così l'ultimo giorno è il 31 dicembre 2024 e non servono aperture del 2025. Costo 0,02% per lato (più SEC sulle vendite) sul cambio fra posizione(d) e posizione(d+1), come in `simula` (il cambio avviene all'apertura di d, fine del tratto d). Il numero di giorni è lo stesso delle altre varianti. |
| 4 | Variante 5, confronto con lo SPY | Il confronto dell'esame (probabilità di battere lo SPY, discesa dello SPY) usa lo SPY tenuto con gli stessi rendimenti apertura-apertura (stessi giorni, stessa convenzione): è il confronto coerente. Accanto, non ufficiale, la stessa serie confrontata con lo SPY chiusura-chiusura. |
| 5 | Variante 5, «V1 intatta» | w36 V1 identica alle altre; cambia solo il momento dell'ordine. Tabella accanto: la 36 V1 con la convenzione chiusura-chiusura (riferimento diretto). |
| 6 | Sconto N = 32, da quale V | N = 32 come da regole. V = dispersione di **25 numeri**: 18 Sharpe della 34 + 2 della 36 (letti dai loro `risultati.json`, non ricalcolati) + 5 di questa prova. Accanto, non ufficiali: V dei soli 20; V dei soli 5; N = 100. Se per la migliore l'esito cambia, lo scrivo in cima. Non leggo i risultati della 40 né della 42. |
| 7 | Condizioni per «promettente» | Come la 42/36 e come l'esame scritto: (a) probabilità con sconto N=32 ≥ 0,80; (b) probabilità di battere lo SPY ≥ 0,80 con Sharpe più alto; (c) ogni anno positivo (media annua > 0 di `esame.py`; accanto l'elenco col composto); (d) t robusto ≥ 3; (e) discesa massima minore (valore assoluto) di quella dello SPY; (f) netto positivo. |
| 8 | «La 34 (A 0,95) ricalcolata» | La variante `A termine|soglia=0.95|lungo_o_fuori` della 34 ricalcolata con il codice della 34 (suoi costi: 0,01% per lato) nel periodo 2008-2024; accanto la stessa regola (voto_S 0,95 da solo) con i costi 0,02% della 36. Conti accanto, fuori da `varianti.csv` e dal conto N. |
| 9 | Correlazione dei voti | Pearson su 2008-01-02 – 2024-12-31, voti non ritardati: voto_S (0,95 e 1,00) con w36 V1 e con il voto V2 della 36 (9 su 17); aggiunta la correlazione con il voto della 36 «acceso» (V1 > 0,5). Nessuna soglia di «vicina a zero»: riporto i numeri. Dichiaro che vengono dallo stesso indice. |
| 10 | Anni negativi della 36 (2008, 2018, 2022) | Composto netto di quegli anni per ogni variante, per la 36 V1 e per lo SPY. |
| 11 | Periodo chiuso | Non si apre: la prova non ha passato esame e revisione. Il codice usa `vault.taglia` e `controlla_serie`. Periodo 2 gennaio 2008 – 31 dicembre 2024, seme 0. |
| 12 | Cambi all'anno | Giorni con cambio di posizione / 17 (come la 36). |

Esito: nessuna ambiguità rende la prova ineseguibile. La 3 (e la 4) è la scelta più interpretativa: l'avviso va al rapporto. La 6 può cambiare l'esito solo vicino alla soglia: controllata con le letture accanto.
