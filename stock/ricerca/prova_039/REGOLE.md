# Prova 39: le prove fra azioni rifatte con i costi misurati (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
La prova 30 ha misurato i costi veri (`ricerca/prova_030/risultati/costi_per_fascia.csv`): alla chiusura sono la metà della stima sulle
azioni fuori dalle prime 100, all'apertura sono più alti. Le prove fra azioni usavano la stima. Non si cambia nessuna regola né nessun
segnale: si rifà lo **stesso codice** con il costo misurato al posto della stima. È una seconda lettura, non una prova nuova di idee: le
varianti restano quelle di prima e il conto delle prove le conta già.

## Cosa si rifà (tutte e sole queste)
* Prova 18 (111 varianti), prova 31 (117 varianti), prova 4 (3 varianti), prova 6 (3 varianti), prova 21 (252 varianti).
* Costo per lato: per ogni ordine il valore di `costi_per_fascia.csv` della sua fascia (posto negli scambi del mese prima, come nella prova
  30), del momento (chiusura per gli ordini all'asta di chiusura; apertura per quelli all'apertura), **media dei 9 anni** della fascia,
  dimensione 10.000 $. Fuori dalle 500 (prova 21): il valore della fascia 251-500 moltiplicato per 1,5 (stima prudente, dichiarata).
  Tasse SEC, prestito e il resto come nelle regole di ogni prova.

## L'esame
Lo stesso di ogni prova, con lo sconto di ogni prova; in più lo sconto con N = tutte le varianti rifatte qui (486), più severo. Si riporta
per ogni variante lo Sharpe con la stima e con il costo misurato, e quali cambiano esito.

## Il periodo chiuso
Regola di base di `stock/VAULT.md`.
