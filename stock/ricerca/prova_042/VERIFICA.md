# Prova 42: verifica delle regole prima del calcolo (13 dicembre 2026)

Scritta PRIMA di calcolare qualsiasi rendimento. Regole lette: `REGOLE.md` (4 varianti). Non ho potuto controllare con `git log` che le regole siano committate (il blocco
dell'area sulla storia di git lo vieta): mi fido del commit ced95b7 scritto nel brief. Codice riusato senza modifiche: `prova_036/prova.py` (voti, peso V1, simulazione, misure),
`prova_001/esame.py`, `prova_018/conto.py`, `vault.py`. Dati controllati prima del calcolo: vedi `controllo_dati.md` (nessun giorno mancante sui giorni dello SPY).

Nessuna lettura sotto cambia le varianti, i parametri, il periodo o le soglie: sono scelte di realizzazione.

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | C(t) | AdjClose HYG / AdjClose IEF, sui giorni dello SPY (tutti presenti). |
| 2 | Media «ultimi M giorni (t compreso)» | `rolling(M).mean()` di C sui giorni di borsa, con esattamente M osservazioni (altrimenti nessun voto). Voto 1 se C(t) > media strettamente, altrimenti 0. Il primo voto M=100 cade ad agosto-settembre 2007, prima del 2008: nessun voto mancante nel periodo. |
| 3 | «w36» | V1 della 36 (media continua dei 17 voti, peso fra 0 e 1), ricalcolata con il codice della 36 importato; controllo che dia lo stesso Sharpe del risultato della 36 (0,781). |
| 4 | Combinazione e tempi | w(t) calcolato con i dati della chiusura di t (media o prodotto di w36(t) e voto_C(t)), poi `shift(2)` come la 36; costi 0,02% per lato sul valore cambiato, tassa SEC 0,00206% sulle vendite, contanti a zero, mai corto (stessa `simula` della 36). |
| 5 | «voto_C da solo su SPY (lungo o fuori)» | Peso = voto_C(t), shift(2), stessi costi e stessa simulazione; per M = 50 e 100. Conto accanto, fuori da `varianti.csv` e dal conto N (riga in `risultati/accanto.json`). |
| 6 | Correlazione di voto_C | Correlazione di Pearson sui giorni 2008-01-02 – 2024-12-31 (voti non ritardati) con: w36 continuo (V1), il voto V2 della 36 (maggioranza 9 su 17), e voto_S della 41. Il codice della 41 non esiste ancora: voto_S(t) = 1 se VIX(t)/VIX3M(t) < soglia (colonna Close di `p34_yahoo_VIX.csv` e `p34_yahoo_VIX3M.csv`), soglia 0,95 e 1,00, come scritto nelle regole della 41. Per M = 50 e 100, quindi 3 × 2 × 2 correlazioni. Nessuna soglia di «vicina a zero» fissata: riporto i numeri. |
| 7 | Anni 2008, 2018, 2022 | Rendimento composto netto di ogni anno, per le 4 varianti, per la 36 V1 e per lo SPY; scritto anche l'elenco degli anni non positivi secondo `esame.py` (media annua > 0, regola in vigore) e secondo il composto. |
| 8 | Sconto N = 32: da quale V | Le regole dicono N = 32 (20 della famiglia 34+36 più 12 delle prove 40, 41, 42). Le prove 40 e 41 non hanno risultati: la dispersione V ufficiale = dispersione degli Sharpe netti di **24 numeri** = 18 della 34 + 2 della 36 (letti da `risultati.json`, non ricalcolati) + 4 di questa prova; N resta 32 (il conto è prudente: N conta le prove, V la dispersione osservata). Accanto, non ufficiali: V dei soli 20 della 34+36; V dei soli 4; N = 100. Se per la variante migliore l'esito cambia fra queste letture, lo scrivo in cima al rapporto. |
| 9 | Condizioni per «passa» | Come la 36 e come l'esame scritto in `REGOLE.md`: (a) probabilità con sconto N=32 ≥ 0,80; (b) probabilità di battere lo SPY ≥ 0,80 (`esame.confronto_spy`, senza sconto) con Sharpe più alto; (c) ogni anno positivo (media annua > 0 di `esame.py`); (d) t robusto ≥ 3 (`esame.in_vigore`, giorni efficaci come li dà); (e) **discesa massima minore (in valore assoluto) di quella dello SPY** (qui è condizione, a differenza della 36); (f) netto positivo. |
| 10 | «Periodo chiuso come la 40 se passa» | Non si apre: la prova non ha ancora passato esame e revisione; il 2025-2026 non si guarda. Il codice usa `vault.taglia` e `controlla_serie`. |
| 11 | Periodo e seme | 2 gennaio 2008 – 31 dicembre 2024 (17 anni); seme 0 (nessuna casualità). |
| 12 | Confronto con la 36 sola | Accanto: V1 della 36 ricalcolata nello stesso codice (Sharpe, t robusto, anni non positivi, probabilità di battere lo SPY, discesa massima). Non è una variante. |

Esito: nessuna ambiguità rende la prova ineseguibile. La 8 è la sola che potrebbe cambiare l'esito: controllata dopo il calcolo con le letture accanto.
