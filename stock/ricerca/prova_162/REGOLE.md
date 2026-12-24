# Prova 162: la notte e il giorno fra azioni con un modello che impara (regole scritte prima del calcolo, 24/12/2026)

**Perché dovrebbe rendere**: la 13 usa un solo dato (la media delle notti dell'ultimo anno) ed è la fonte neutrale migliore trovata qui (Sharpe 1,17 e 1,04). Gli studi sul
«tiro alla fune» fra notte e giorno (Lou, Polk e Skouras 2019) dicono che anche il giorno appena passato e altri dati aiutano. **Famiglia**: notte fra azioni (6, 12, 13, 117,
122, 140): il 2016-2024 è già stato guardato molte volte per il segnale di base; lo si dichiara.

**Universo**: lo stesso della 13 (`prova_006.carica` e `prepara`, 500 azioni più scambiate del mese prima, prezzo minimo 5 $). Prezzi aggiustati per i rendimenti.
**Dato nuovo da scaricare**: per ogni seduta 2016-2024 e ogni titolo dell'universo, prezzo medio ponderato delle barre al minuto 15:40-15:44 (Alpaca, `raw`, fonte `sip`),
in `stock/ricerca/dati/ore1545/` (fuori da git). Serve perché l'ordine per l'asta di chiusura parte prima delle 15:50. Il rapporto P1545/chiusura non aggiustata dello stesso giorno
porta il prezzo sulla scala aggiustata. Titolo senza barre 15:40-15:44: escluso quella notte.

**Cosa si prevede**
* NOTTE: da chiusura t a apertura t+1, meno la mediana dell'universo. Dati noti alle 15:45 di t.
* GIORNO: da apertura t a chiusura t, meno la mediana. Dati noti alla chiusura di t-1 (ordini all'asta d'apertura mandati prima delle 9:28).
**Dati d'ingresso** (tutti trasformati in posizione da -0,5 a +0,5 fra i titoli del giorno; mancante = 0): media delle notti su 5, 21, 63, 252 sedute; media dei giorni
(apertura-chiusura) su 5, 21, 63, 252; ultima notte nota; ultimo giorno noto (per NOTTE: da apertura t al prezzo delle 15:45 di t); rendimento totale su 5, 21, 252 meno gli ultimi 21;
oscillazione a 21; valore scambiato medio a 21 e rapporto fra volume di ieri e media a 21; distanza dal massimo a 252; giorno della settimana (numero, non trasformato).
Finestre calcolate solo con sedute chiuse prima dell'ora della decisione.
**Modelli**: L = regressione ridge (`Ridge(alpha=1000)`); A = `HistGradientBoostingRegressor(max_iter=200, learning_rate=0.03, max_leaf_nodes=15,
min_samples_leaf=2000, l2_regularization=1.0, random_state=162)`; M = media delle posizioni di L e A. Bersaglio tagliato a ±5%.
**Allenamento**: per ogni anno Y dal 2018 al 2024 il modello impara solo sui giorni dal 2016 alla fine di Y-1 (ultimi 5 giorni esclusi) e lavora su Y, senza riaddestrare dentro l'anno.
**Portafoglio**: 50 titoli con previsione più alta al rialzo, 50 più bassa al ribasso, pesi uguali, 50% del capitale per lato (come la 13). Niente ordini fra una notte e l'altra: si
compra all'asta di chiusura e si vende all'asta d'apertura (NOTTE), il contrario per GIORNO.
**Spese**: come la 13 variante 1 (C_posizioni della parte A della 13), tassa SEC e prestito 3% per la notte (niente prestito per il giorno); seconda lettura con 0,02% per lato
in più; terza con 0,05% per lato. Si scrive quale scarto per lato azzera il guadagno.
**Versioni**: {L, A, M} × {NOTTE, GIORNO, tutti e due con gli stessi 10.000 $} = 9, più la 13 sugli stessi giorni come riferimento. **V0 fissata**: M, NOTTE.
**Lettura**: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`; accanto l'esame di sempre (`prova_001/esame.py`, `n_versioni=9`), beta verso lo SPY, giorni, settimane e mesi in
guadagno, giorno peggiore. Il periodo chiuso lo apre solo la sessione principale. **Limite**: lo scarto vero delle aste non è misurato con ordini nostri; si dice.
