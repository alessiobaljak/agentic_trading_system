# Prova 233 (GF): il funding di Gate.io a parità di funding di Binance (il rango dentro le fasce)

Regole della sessione principale del 16 dicembre 2026, **scritte prima di ogni rendimento** (le prove 231 e 232 si sono fermate al cancello
0, che non guarda rendimenti: nessun rendimento di Gate è stato calcolato da nessuno). Ultimo tentativo della famiglia «il funding di
un'altra piattaforma contro Binance»: se anche questa si ferma o non è promettente, la famiglia si chiude.

## Da dove viene
La 231 (lo scarto intero) è F5 con un altro nome (correlazione per rango +0,61 con F5); la 232 (lo scarto da una retta) toglie la parte
lineare ma non quella per rango (correlazione per rango con Binance −0,35; long sullo stesso lato di G1 o F5 50-57%). Qui il confronto si fa
**fra monete con un funding di Binance simile**: così, per costruzione, la scelta non può seguire il funding di Binance.

## Tutto come la prova 231, tranne il segnale
Dati, abbinamento, controllo di unità, costi, varianti A, B, C (N = 7, 7 e 28), periodo di sviluppo (dal 29 gennaio 2023 al 31 dicembre
2024), controlli (tranne il terzo basso del volume di Gate), «promettente», regola delle compagne e consegne sono quelli di
`programma7/DUECENTOTRENTUNESIMA.md`, con il codice di `programma7/duecentotrentunesima.py` e `duecentotrentaduesima.py` importato e non
modificato dove serve. Le letture già scelte nelle 231 e 232 valgono qui.

## Il segnale (fisso)
Ogni giorno di decisione *d*, fra le monete con il segnale della 231 in quel giorno, con `g(i,d)` e `b(i,d)` come nella 232:
* le monete si dividono in **5 fasce per rango di b** (quinti, dalla più bassa alla più alta; a parità di b vale l'ordine alfabetico del
  simbolo);
* dentro ogni fascia si ordina per **g** e si prendono il quinto più alto (long) e il quinto più basso (short) della fascia (arrotondato per
  difetto, almeno 1 moneta per lato in ogni fascia con almeno 5 monete; le fasce con meno di 5 monete non danno nomi);
* le liste del giorno sono l'unione dei long e degli short delle cinque fasce; banda, pesi (inverso della volatilità a 30 giorni) ed
  esposizione come nelle varianti della 231.
**Ipotesi decisa qui: long dove Gate paga di più a parità di Binance.** Il verso opposto è solo un controllo descrittivo.

## Cancello 0 (prima di ogni rendimento)
Gli stessi limiti della 231 e della 232 (quota sullo stesso lato di G1 o di F5 sopra 35% su un lato; correlazione per rango con il punteggio
di F5 sopra +0,30; correlazione con il rendimento a 7 e a 28 giorni sopra 0,6 in valore assoluto): si ferma.

## Conto delle prove
Tre varianti (A, B, C), nella stessa famiglia della 231 e della 232. Atteso stimato: circa 8 USDT l'anno su 1.000 (probabilità circa 0,04).

## Chiuso prima del calcolo (16 dicembre 2026, dopo la verifica e il cancello 0, prima di ogni rendimento)
Il cancello 0 è passato per A, B e C (long sullo stesso lato di G1 o F5 25-28%, correlazione con F5 da −0,06 a −0,04).
* **La banda** (opzione 1 del ricercatore): si entra quando la moneta è nel quinto alto (long) o basso (short) della sua fascia di b del
  giorno, e si resta finché sta nel 40% alto (o basso) della sua fascia del giorno di decisione; si esce quando ne esce.
* **I pesi**: inverso della volatilità a 30 giorni, normalizzato sull'unione dei long delle cinque fasce (e così per gli short), ogni lato
  al 100% del valore (esposizione 200%, come nella 231); non fascia per fascia.
