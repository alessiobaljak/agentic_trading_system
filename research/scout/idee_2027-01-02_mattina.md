# Giro di ricerca delle idee del 2 gennaio 2027, ore 08:20 (crypto)

Nessun calcolo di rendimenti: solo conteggi 2021-2024 con `research/src/lettori.py`. Doppioni controllati solo per nome (`--doppioni`). L'incarico non conteneva risultati di altre strategie.
Le stime sono un mio giudizio, non misure: guadagno all'anno su un conto a leva 1 se l'idea riesce, e probabilità che passi l'esame.

## Regole scritte (in ordine di guadagno atteso)

| Prova | Idea | Che cosa fa | Se riesce | Probabilità | Perché |
|---|---|---|---|---|---|
| 375 | 418 | Comprate le monete vicine al massimo di 52 settimane, vendute le lontane | 15-30% | 7% | Studio recente con effetto grande (Jia e altri, Journal of Banking & Finance 182, 2026); chi usa il massimo come ancora |
| 376 | 419 | Dopo una grande giornata delle 5 monete principali, le piccole nel verso contrario | 15-30% | 4% | Studio (Jia, Wu, Yan e coautori, Journal of Empirical Finance 74, 2023); soldi spostati dalle fredde alla calda; pesa il costo di un giorno |
| 377 | 420 | L'ordine in cui sono arrivati i rendimenti degli ultimi 28 giorni | 8-15% | 5% | Studio sulle azioni mai portato qui (Mohrschladt, Journal of Banking & Finance 125, 2021) |
| 378 | 421 | Comprate le monete che soffrono quando il mercato perde liquidità, vendute le altre | 10-20% | 3% | Studio su 2015-2020, tutto il 2021-2024 è fuori campione (autori non verificati) |

File: `research/programma7/TRECENTOSETTANTACINQUESIMA.md`, `TRECENTOSETTANTASEIESIMA.md`, `TRECENTOSETTANTASETTESIMA.md`, `TRECENTOSETTANTOTTESIMA.md`. Dati tutti in casa, niente da scaricare.
Di tutti gli studi ho letto solo riassunti: formule, soglie e quote non prese da lì sono dichiarate nelle regole.

## Numeri 379 e 380: non usati

| Idea non scritta | Stima | Motivo |
|---|---|---|
| Sensibilità di ogni moneta all'incertezza finanziaria (Colak, Della Vedova, Foley, Mai, Journal of Banking & Finance 188, 2026) | 15-30%, 4% | **La più forte rimasta.** Il controllo del dato (indice di incertezza finanziaria, credo Jurado-Ludvigson-Ng, attribuzione non confermata) è stato fermato dal blocco delle prove indipendenti e non l'ho aggirato. In più l'indice viene rivisto dopo: senza le versioni di allora può guardare avanti |
| Sensibilità di ogni moneta all'indice di paura (Journal of Behavioral and Experimental Finance, 2025; autori non letti) | 5-10%, 2% | Il dato risponde, ma secondo il riassunto vincono i valori di mezzo: effetto non in un verso solo |
| Variabilità della mancanza di liquidità (Yadav, Finance Research Letters, 2026) | 10%, 2% | Troppo vicina alla prova 246 come meccanismo |
| Rimpianto: quanto una moneta è rimasta sotto la migliore del suo gruppo (Finance Research Letters, dicembre 2026) | 5-10%, 2% | In pratica è il momento di una settimana dentro un gruppo |
| Premio del Tether sul dollaro per il Bitcoin | 5-10%, 2% | Esiste già come idea 342; le candele di Coinbase e Bitfinex rispondono (provate oggi) |
| Rimbalzo a 15 minuti (Kitron e Wengrowicz, arXiv 2608.21888) | 0% | Lo studio stesso: 1,3 punti base di guadagno lordo contro spese di 10-20 |

## Fonti guardate
Articoli e studi (arXiv, RePEc, riviste), forum e blog, 5 ricerche di video su youtube.com: nessun video con regole precise e nuove da mettere in prova.
Indirizzi principali:
* https://ideas.repec.org/a/eee/jbfina/v182y2026ics0378426625002122.html
* https://ideas.repec.org/a/eee/empfin/v74y2023ics0927539823000956.html
* https://ideas.repec.org/a/eee/jbfina/v125y2021ics0378426621000224.html
* https://www.researchgate.net/publication/361851235_Is_liquidity_risk_priced_in_cryptocurrency_markets
* https://ideas.repec.org/a/eee/jbfina/v188y2026ics0378426626000919.html
* https://arxiv.org/html/2608.21888v1

## Blocchi incontrati
Il controllo delle prove indipendenti ha fermato alcuni comandi (un elenco della cartella dei rapporti o delle regole, un programma di scaricamento per l'indice di incertezza, una correzione in riga di comando su un mio file).
Non ho cercato altre strade per le letture fermate; nessun risultato di altre strategie è stato visto.
Nella prova 376 la fonte resta scritta «e coautore» (la rivista e la versione di lavoro riportano un quarto nome diverso).

## Per la sessione principale
Registro (4 prove, idee 418-421), righe di `research/idee/LOG.md`, commit. Per la 375 il revisore guardi la parentela con la 207 (stesso richiamo al massimo, domanda diversa).
