# Misura 198: quanto costerebbe la notte sul piano gratuito di Alpaca (scritta il 26/12/2026, prima dello scarico)
**Che cos'è**: una misura delle spese di esecuzione, non una prova di strategia. La 197 dice che il piano gratuito fa guadagnare o perdere secondo il prezzo dell'uscita al mattino: al prezzo ufficiale d'apertura (esempio Nasdaq in https://docs.alpaca.markets/us/docs/orders-at-alpaca) o al primo denaro/lettera, 50-500 millisecondi dopo l'apertura (personale di Alpaca, 6/3/2024, https://forum.alpaca.markets/t/frustration-with-the-execution-of-pre-market-orders/13787). Finora il secondo caso era una stima (0,18%).

## Campione
10 notti a caso l'anno, 2018-2026 (seme 198; senza le sedute corte), tutti i titoli scelti dalla V0 e dalla V1 della 197 (10 comprati e 10 venduti ciascuna).

## Cosa si legge (quotazioni di tutta la borsa, Alpaca)
* **Entrata**: prima quotazione valida dalle 15:58:00. Chi compra paga la lettera, chi vende prende il denaro. Costo = distanza dal prezzo ufficiale d'asta di chiusura usato dalla 197.
* **Uscita**, tre momenti: 0,3 secondi dopo le 9:30:00; 0,3 secondi dopo la stampa dell'asta ufficiale d'apertura di quel titolo; 60 secondi dopo quella stampa. Chi chiude una posizione comprata prende il denaro, chi ricompra paga la lettera. Costo = distanza dal prezzo ufficiale d'asta d'apertura.
* Quotazione valida: denaro e lettera sopra zero, lettera sopra denaro, scarto sotto il 20% del prezzo. Le non valide si contano.

## Come si riporta
Media con errore (raggruppata per notte), mediana, per anno e per lato, per V0 e V1. Poi il conto della 197 (10.000 $, niente commissione) con quei costi medi al posto delle stime, nei due periodi, anche con metà del costo (gli intermediari spesso eseguono un po' dentro la forbice: non misurato).
**Lettura**: il piano gratuito è una strada solo se, con il costo d'uscita misurato 0,3 secondi dopo l'asta, la V0 rende più dello SPY con discesa non superiore nei due periodi. Se no, resta solo il caso «prezzo ufficiale», da chiedere all'assistenza.
