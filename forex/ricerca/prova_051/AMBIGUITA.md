# Prova 51: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 09:08 di Greenwich. Nessun rendimento di valute era stato calcolato.

| N | Domanda | Lettura scelta |
|---|---|---|
| 1 | Quali sono i «giorni di borsa precedenti» | Quelli di `conta.py` (che dà i conteggi scritti nelle regole): i giorni dal lunedì al venerdì in cui l'indice ha almeno un blocco valido, feste americane comprese; 20 righe prima, almeno 15 con il blocco. Storia solo dal 2016 |
| 2 | Scossa con tipico zero | Serve anche mossa diversa da zero |
| 3 | «Primo prezzo entro 5 minuti» | Apertura del primo minuto della coppia da T a T+5 compreso; altrimenti la coppia si salta |
| 4 | Prezzo di uscita | Apertura del minuto che comincia a T+60 (alle 16:00 per B); se manca, apertura del primo minuto dopo |
| 5 | «5 minuti dalle 10:00 e dalle 14:00» | Da 10:00 a 10:05 e da 14:00 a 14:05 compresi |
| 6 | «Attorno alle riunioni» | Più e meno 5 minuti dall'ora di `banche_centrali.csv` (nel fuso della banca), tutte le banche su tutte le coppie (la più cara) |
| 7 | Letture «SGDJPY, ZARJPY, CHFJPY» | Ognuna da sola (1 volta il conto), dentro il gruppo delle 15 (0,2) e fra le coppie da sole; nessun gruppo a tre, che non ha una quota scritta |
| 8 | Probabilità delle letture che non decidono | Gruppo delle 15: Sharpe delle tre versioni più il suo. Coppie da sole: Sharpe di tutte le 15 |
| 9 | Differenza doppia | Si raddoppia tutto quello che rende `spese.differenza`, commissione compresa |
| 10 | 15 gennaio 2015 | Serve la storia dell'indice: si scaricano 2014 e 2015 di `SPXUSD` con lo stesso programma; spese di gennaio 2016; non entra in nessun esame |
| 11 | Notte | Solo se l'operazione passa le 17:00 di New York; in quel giorno la posizione è valutata all'ultimo prezzo prima delle 17:00 |
| 12 | Cambio in dollari | Quello del giorno prima: dentro lo stesso giorno il rapporto fra entrata e uscita è 1; se passa la notte, si usa il cambio del giorno prima di ciascuno dei due |
| 13 | Versione C | Mossa nel verso atteso = lato per (chiusura dell'ultimo minuto / apertura del primo, meno 1) della coppia; mediana dei valori assoluti nello stesso blocco nelle stesse 20 righe di giorni dell'indice (almeno 15 con 12 minuti); entra se la mossa è minore della mediana |
| 14 | Perdita dentro il giorno | Del gruppo: somma minuto per minuto delle posizioni aperte, sulle chiusure dei minuti. Della singola operazione: minimo (comprati) o massimo (venduti) dei minuti |

## Dove sta ogni spesa di `forex/README.md` (tutto in `calcola.py`)
* **Differenza**: `spese.differenza`, una volta per giro, all'ora in cui si compra (entrata se si compra la coppia, uscita se si vende).
* **Commissione 0,007% a giro**: già dentro `spese.differenza`, mai triplicata.
* **Scarto**: `spese.scarto` a ogni ordine, entrata e uscita.
* **Per 3** (differenza del mercato e scarto): finestre dei punti 5 e 6. Le altre ore del README (8:30 di New York, 7:00, 9:30 e 12:00 di Londra, 13:45 e 14:15 di Francoforte) non cadono mai fra le 9:45 e le 16:00 di New York.
* **16:55-17:00 più larga**: dentro `spese.differenza`.
* **Notte**: `spese.notte` (notte tripla e margine compresi), punto 11.
* **Lira turca, cambi legati, ordini in attesa, protezioni**: non c'entrano (nessuna di queste coppie o di questi ordini).
