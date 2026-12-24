# Prova 170: la notte fra azioni con ordini limite d'asta scelti da un modello (regole scritte prima del calcolo, 24/12/2026, 06:30 UTC)

**Idea**: unire le due fonti che reggono con i prezzi ufficiali delle aste. (1) Chi sale di più di notte continua (la 13). (2) Chi viene spinto giù fra le 15:45 e l'asta di chiusura rimbalza nella notte (169). Un ordine limite di chiusura permette di
usare anche la seconda, che alle 15:45 non si conosce ancora: il limite dice «compro solo se il prezzo d'asta è abbastanza basso perché la notte attesa valga».
**Già visto prima di scrivere (dichiarato)**: la 13 con le aste ufficiali 2016-2024 (Sharpe 1,3) e la 169 sul 2016-inizio 2022: il rimbalzo cresce con lo scarto (−0,3/−0,5%: 9 punti base sopra la mediana; oltre −1%: 40), la vendita allo scoperto rende meno
dell'acquisto. Il modello unito non è mai stato calcolato.
**Dati**: 500 titoli del mese; aste ufficiali; P1 = prezzo medio 15:40-15:44. **Bersaglio**: notte d'asta (chiusura → apertura dopo, corretta per dividendi) meno la notte dello SPY, tagliata a ±5%.
**Dati d'ingresso** (posto fra i titoli del giorno, da −0,5 a +0,5, salvo dove scritto): media delle notti d'asta a 5, 21, 63, 252 sedute; media dei giorni a 5, 21, 63, 252; ultima notte; oggi da apertura d'asta a P1; ieri giorno; rendimento 5, 21, 252 meno 21;
oscillazione a 21; valore scambiato a 21; volume di ieri contro la media a 21; distanza dal massimo a 252; scarto medio assoluto asta-P1 a 21; giorno della settimana; prima di un fine settimana lungo; e **d = asta di chiusura / P1 − 1** (grezzo, tagliato a ±3%).
**Modelli**: L = Ridge(1000) sugli stessi dati più min(d,0), max(d,0) e i loro prodotti con l'oscillazione; A = HistGradientBoostingRegressor(max_iter=200, learning_rate=0.03, max_leaf_nodes=15, min_samples_leaf=2000, l2_regularization=1.0, random_state=170), con vincolo
decrescente in d; M = media delle due previsioni. Ogni anno Y dal 2018 impara sul 2016…Y−1 (ultimi 5 giorni esclusi).
**Ordini alle 15:45**: per ogni titolo si calcola la previsione n(d) su una griglia di d da −3% a +3% (passo 0,1%). Limite d'acquisto = il d più alto con n(d) ≥ τ; limite di vendita allo scoperto = il d più basso con n(d) ≤ −τ (più prestito). τ = 0,10%. Guadagno atteso dell'ordine = somma sulla
griglia di probabilità di d (Laplace con scala = scarto medio assoluto a 21 sedute) per n(d) dove l'ordine si esegue. Si mandano gli N ordini con il guadagno atteso più alto. Esecuzione se il prezzo d'asta tocca il limite, al prezzo d'asta; quote intere.
**Versioni**: C1 = 10.000 $, 40 ordini solo d'acquisto da 500 $, coperti con SPY al ribasso per la somma comprata (0,01% per lato); C2 = come C1 senza copertura; C3 = 100.000 $, 100 acquisti e 100 vendite da 1.000 $; C4 = 100.000 $, 200 acquisti da 1.000 $ coperti con SPY; per ognuna
modelli L, A, M = 12 versioni. **V0 fissata: C3 con M.** Tassa SEC, prestito 3% l'anno. Seconda lettura: 0,02% peggio per lato; terza: 0,05%.
**Lettura**: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`, esame con `n_versioni=12`, per anno, senza le 10 giornate migliori, beta. Periodo chiuso 2025-2026 una volta per V0 e per C1 con M se V0 ha t almeno 3 nello sviluppo.
