# Prova 187: punti a più letture e scelta fatta (scritti il 25/12/2026, prima di calcolare qualunque rendimento, segnale o copertura)

## Società, testi, gemelli
1. Società = numero SEC (cik) legato al simbolo come nella 184 (`legame`): ultimo modulo 3/4/5 depositato prima di g, non oltre 540 giorni. Senza legame: nessun segnale.
2. Universo del mese per i gemelli. Elenco di partenza e mensili: `universo_mensile(1500)` del mese (è la definizione dei 500 più i 501-1.500 delle due tavole, e copre il 2016, che la tavola dei 501-1.500 non ha). Elenco completo: `p176d/elenco.csv` del mese (i titoli di quel conto, come nella 184; serve dicembre 2017). Il legame è quello all'ultima seduta del mese.
3. «Ultimo 10-K accettato entro le 15:30»: ora di accettazione in ora di New York <= 15:30 dell'ultima seduta del mese; età <= 455 giorni di calendario. Se l'ultimo 10-K non ha la voce 1 (n = 0) la società non ha testo quel mese: non si ripiega sul precedente.
4. Filtro del 25%: le voci 1 trovate (n > 0) di tutte le società dei dati, accettate nei 365 giorni di calendario fino alle 15:30 dell'ultima seduta. Si tolgono le parole presenti in più del 25% di quei documenti.
5. «Il 2% di tutte le coppie»: 98° percentile del coseno fra tutte le coppie di società dell'universo del mese con testo (stessa società esclusa, prima di togliere il settore). Gemello se coseno strettamente sopra.
6. Settore: prime due cifre di `p184/settori.csv`. Se manca il codice di A: nessun segnale; se manca quello di B: B non è gemello (non si può dire che sia diverso).
7. Al massimo i 50 più simili (a pari merito il numero di società più basso). Meno di 5: nessun segnale.
8. La lista del mese m serve per tutte le sedute del mese m+1. Il ribilancio mensile all'ultima seduta di m+1 usa quindi la lista di fine m.
9. Valori dei gemelli in un giorno: media fra i gemelli che hanno il dato (una società con più classi di azioni: media delle sue classi). Servono almeno 5 gemelli con il dato; altrimenti nessun segnale.

## Le 4 colonne di V0
10. Movimento di oggi = prezzo delle 15:45 / asta d'apertura - 1 (come il dato `oggi` della 184), dei gemelli che hanno una riga quel giorno nella tavola.
11. Scarto = movimento del titolo meno la media dei gemelli (0 se manca il movimento del titolo).
12. «Rendimento dei gemelli nelle 21 sedute fino a g-1»: chiusura aggiustata di g-1 / chiusura di g-22 - 1.
13. «Numero di gemelli»: quanti sono nella lista (da 5 a 50). Senza segnale tutte e quattro le colonne valgono 0.
14. Le due tavole hanno gemelli calcolati ognuna sul proprio universo (come il punto 16 della 184). Si allena sulla partenza e si prevede sulle due.

## Mensili
15. «21 sedute» di V1: chiusura di T-1 / chiusura di T-22 - 1. V2 «da 252 a 21 sedute prima»: chiusura di T-22 / chiusura di T-253 - 1 (contigua a V1). V3: V1 meno il rendimento del titolo su T-22..T-1. T = seduta del ribilancio.
16. Titoli comprabili in T: universo del mese di T, chiusura non aggiustata di T-1 almeno 5 $, almeno 60 sedute di barre, prezzo di T presente. I 100 col segnale più alto (a pari merito in ordine di simbolo).
17. Ogni versione comincia al primo ribilancio con almeno 100 titoli comprabili col segnale (2016; V2 circa un anno dopo, perché i prezzi cominciano nel 2016). La sua base comincia lo stesso giorno. Si riporta anche il 2017-2024 comune.
18. Ribilancio all'asta di chiusura di T (dove manca, la barra): 50% SPY e 50% nei 100 a pesi uguali; fra un ribilancio e l'altro i pesi vanno col mercato. Rendimento giornaliero = (1+notte)(1+giorno)-1 con le aste, aggiustato per dividendi (`aste.pannelli`). Un titolo che sparisce resta fermo all'ultimo prezzo fino al ribilancio. SPY: barre aggiustate.
19. Spese: sul valore scambiato; «le 100 più scambiate» = le prime 100 per scambi in dollari nella classifica del mese di `universo_mensile` (nota a inizio mese); 0,02% quelle, 0,05% le altre, 0,01% SPY; tassa SEC 0,00206% sulle vendite (anche SPY). Il primo acquisto paga le spese.
20. Base di settore: gemelli = tutte le altre società dell'universo del mese con lo stesso codice a due cifre (senza tetto di 50, almeno 5); stessa costruzione per il resto.
21. Correlazione per rango: media sulle date dei ribilanci (per V0: su tutti i giorni 2018-2024) della correlazione di Spearman fra il segnale e (a) il rendimento passato del titolo nella stessa finestra, (b) la media del settore a due cifre nella stessa finestra.

## Controlli (soglie e scelte fissate qui)
22. Controllo 1: per ogni anno e per ognuna delle due tavole (partenza, completo), quota delle righe la cui società ha testo nella lista del mese prima (>= 70%) e ha il segnale, cioè almeno 5 gemelli in lista (>= 60%). Se un anno di una tavola è sotto, ci si ferma. Si riporta anche l'universo mensile.
23. Controllo 2: 50 documenti estratti fra tutti i 25.246 (seme 187). Un documento senza voce 1 conta come non giusto. «Giusto»: le prime 200 lettere sono l'inizio della descrizione dell'attività e le ultime 200 la sua fine, prima dei rischi o delle proprietà. Servono 45.
24. Controllo 3, le 20 società scelte ora (lista a fine dicembre 2019): AAPL, MSFT, AMZN, GOOGL, FB, TSLA, NVDA, NFLX, JPM, V, UNH, PFE, XOM, WMT, HD, KO, DIS, BA, CAT, DAL. Una lista è sensata se almeno 3 dei primi 5 gemelli hanno un legame riconoscibile di attività; con meno di 3 gemelli non è sensata. Servono 15.
25. Controllo 4: quota delle coppie sopra soglia con lo stesso codice a due cifre (tutti i mesi, universo di partenza) contro la stessa quota fra tutte le coppie. «Molto sopra il caso» = almeno 3 volte.

## Conto, lettura, rimescolati
26. V0: come la 184 (elenco completo, prezzo peggiore, 10 mila $, azioni intere, leva 1, 25 per lato); partenza accanto; 0%, 0,01%, 0,02%.
27. «Almeno 2 punti l'anno»: con il composto e con la media giornaliera per 252 (tutti e due); anni positivi col composto dell'anno; «anche senza il 2020» con tutte e due le misure. t robusto: serie V0 meno V2, 20 ritardi.
28. Probabilità, i due numeri: (a) `esame` della serie differenza con lo sconto; (b) probabilità che lo Sharpe della versione superi quello della base (riga «confronto» di `esame`). `sharpe_versioni`: gli Sharpe di V0, V1, V2, V3 (per la serie differenza quelli delle quattro differenze dalla propria base), `n_versioni=4`.
29. Discesa: tolleranza 1e-9.
30. Rimescolati: come la 184 (seme del modello 1 per V0, V2 e i 20 rimescolati; seme dello scambio 1000+k); «passare» = condizioni 2, 3 e 5. Si eseguono anche se la V0 non passa.
