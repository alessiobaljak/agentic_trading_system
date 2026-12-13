# Prova 36: verifica delle regole prima del calcolo (13 dicembre 2026)

Regole lette: `REGOLE.md` (2 varianti). Dati: quelli della prova 34 (`dati/SPY.csv`, `dati/p34_yahoo_VIX.csv`, già controllati nella `VERIFICA.md` della 34: nessun giorno mancante
del VIX sui giorni dello SPY). Codice riusato senza modifiche: `prova_034/prova.py` (costi e simulazione ricopiati con i costi nuovi), `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`.
Non ho potuto controllare con `git log` che le regole siano committate (il blocco dell'area sulla storia di git lo vieta); mi fido del commit 465167a scritto nel brief.

Nessuna lettura sotto cambia le varianti, i parametri, il periodo o le soglie: sono scelte di realizzazione.

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | Varianza realizzata: quale formula | Rendimenti logaritmici di chiusura (come scritto, sul prezzo aggiustato per i dividendi); varianza realizzata annualizzata = media dei quadrati degli R rendimenti (senza togliere la media) × 252. Diversa dalla 34 (deviazione standard n−1 di rendimenti semplici): la 36 scrive «logaritmici, × 252», quindi la leggo alla lettera. Premio = (VIX/100)² − quella varianza; voto 1 se strettamente > 0. |
| 2 | Prezzo dello SPY | Chiusura corretta (`Adj Close`), come nella 34 (vale per rendimenti, varianza e SPY di confronto). |
| 3 | Ritardo | Peso(t) vale dal rendimento del giorno t+2 (`shift(2)`), come la 34. Il peso dei primi giorni senza dato: la storia prima del 2008 serve per le finestre, quindi il 2 gennaio 2008 ha già il suo peso. |
| 4 | Costo sul peso continuo | 0,02% per lato sul valore cambiato = 0,0002 × |peso(d+1) − peso(d)|, tolto nel giorno d (come la 34); tassa SEC 0,00206% sulla parte venduta (variazioni negative). Nessun prestito (mai corto). Nessun costo di ribilanciamento della deriva. Nessun costo sulla posizione iniziale (come lo SPY di confronto). |
| 5 | Variante 2: «almeno 9 voti su 17» | Numero di voti 1 ≥ 9 → peso 1, altrimenti 0. |
| 6 | Sconto con N = 20: da quale dispersione V | Ufficiale: dispersione degli Sharpe netti di **20 numeri** = i 18 della prova 34 (`prova_034/risultati/risultati.json`, letti, non ricalcolati) + i 2 di questa prova (stesso conto della 34, che usava tutte le varianti). Accanto, non ufficiale: V dei soli 2 (instabile) e V dei 17 R singoli + 2. Se per la variante migliore l'esito dell'esame cambia fra queste tre letture, lo scrivo in cima al rapporto (non lo scelgo io). |
| 7 | Giorni efficaci e «tetto ai giorni veri» | Ufficiale: `esame.in_vigore` (t robusto, giorni efficaci come esso li dà, con `max(3, ...)`). Accanto: giorni efficaci tagliati ai giorni veri (min(giorni efficaci, giorni)). |
| 8 | Condizioni per «passa» | Come la 34, ricopiate: (a) probabilità con sconto N=20 ≥ 0,80; (b) probabilità di battere lo SPY ≥ 0,80 con Sharpe più alto (`esame.confronto_spy`, senza sconto); (c) ogni anno positivo secondo `esame.py` (media annua > 0) e scritto anche il rendimento composto; (d) t robusto ≥ 3; (e) netto non positivo escluso. La discesa massima minore dello SPY non è nelle regole 36: la scrivo accanto, non è condizione. |
| 9 | «I singoli R da 5 a 21» | Per ciascuno dei 17 R: la variante «premio positivo → SPY, altrimenti fuori», senza essere varianti della prova (accanto, per capire; non entrano nel conto N e non hanno riga in `varianti.csv`, stanno in `risultati/singoli_R.csv`). |
| 10 | Periodo e seme | 2 gennaio 2008 – 31 dicembre 2024; seme 0 (nessuna casualità). Commit nel registro: quello attuale con l'avviso del codice non ancora committato. |
| 11 | Il periodo chiuso | Non si apre: la prova non ha ancora passato esame e revisione. Il codice usa `vault.taglia` e `controlla_serie`. |

Esito: nessuna ambiguità rende la prova ineseguibile. La 6 è la sola che potrebbe cambiare l'esito: controllata dopo il calcolo con le tre letture.
