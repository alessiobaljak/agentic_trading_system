# Risultati prova 213 (solo periodo di sviluppo, 4 gennaio 2021 - 31 dicembre 2024, 208 settimane)

### Riepilogo
Né A né B sono promettenti: nessuna delle 4 condizioni passa per nessuna delle due. Tutte e due fanno peggio di F5 ricalcolata.

### La prova come è scritta e scala di tempo
`DUECENTOTREDICESIMA.md` (regole dea727b, con la sezione «Letture chiuse prima del calcolo»). Scala settimanale, lunedì a lunedì, ordini limite.

### Implementazione
`research/programma7/duecentotredicesima.py` (modo `prova`, 577 secondi in tutto). Commit di partenza: quello del repository al momento (nulla committato da me).
Scelte di lettura mie, che non cambiano il senso: dispersione del funding con ddof 1; la finestra di A è sempre le 52 settimane di calendario prima
(la prima settimana con 52 settimane di posizioni è la riga 86, giorno 18869: le prime 34 settimane giudicate valgono quindi F5 per tutte e tre);
importanza di B misurata con la permutazione sull'insieme di allenamento (una ripetizione); nei controlli di B si rimescola a ogni riallenamento;
le 500 combinazioni sono estratte con `default_rng(213)` fra 3^18 senza ripetizioni e senza la combinazione tutta a 1 (che è la numero 0).

### Varianti provate (3 righe, F5 di riferimento + A + B)
`research/trials/duecentotredicesima.csv`. Controlli: 200 giri per A, 20 per B (`controlli.json`).

### Risultati
| | F5 | A | B |
|---|---|---|---|
| composto 4 anni | +982% | +824% | +608% |
| annuo composto | 81,8% | 74,7% | 63,4% |
| Sharpe 52 sett. | 2,10 | 1,80 | 1,50 |
| discesa più grande | -26,7% | -33,4% | -31,7% |
| 2021 / 2022 / 2023 / 2024 | 217/37/34/88% | 249/19/34/65% | 139/33/23/81% |
| spese l'anno | 3,1% | 4,4% | 4,7% |
| funding l'anno | -20,4% | -21,2% | -22,3% |
| giro medio | 1,39 | 1,91 | 2,10 |
| senza settimana migliore | +812% | +678% | +496% |
Costo medio per unità di giro 0,04% per tutte. Differenza con F5: A media -0,055%/sett., t robusto -0,42, anni positivi 2 su 4
(2021 +0,33, 2022 -0,17, 2023 +0,01, 2024 -0,23); B media -0,162%/sett., t -0,93, anni positivi 0 su 4.
Esame in vigore: F5 da sola p 0,56 (non promettente); A p 0,36; B p 0,19 (t 2,65).
Controlli: A percentile 37,5 (media controlli 1,86, 95° 2,22); B percentile 20 (media 1,81, 95° 2,21).
Cancello 0: distanza da F5 A 47%, B 54% (passano); A sceglie 33 combinazioni diverse, cambia nel 24% delle settimane, sceglie F5 nel 16%;
B 44 riallenamenti, correlazione di rango delle importanze fra riallenamenti consecutivi media 0,94 (minima 0,79); ingredienti più importanti: Bitcoin 28 giorni, dispersione del funding, acquisti a mercato, funding 7 giorni (`importanze_B.csv`).

### Condizioni (sì/no)
| | A | B |
|---|---|---|
| 1 Sharpe almeno +0,10 su F5 | no | no |
| 2 discesa non oltre 3 punti peggiore | no (-6,7) | no (-5,1) |
| 3 differenza positiva 3 anni su 4 e senza la migliore | no | no |
| 4 sopra il 95° dei controlli | no | no |

### Variante migliore e sensibilità
Nessuna batte F5. Fra le due, A è meno lontana; non è stata provata alcuna variante vicina (non previste).

### Anomalie
Nessun errore trovato. Nota: le prime 34 settimane giudicate sono senza posizioni di 52 settimane, quindi uguali a F5 per costruzione.
La F5 ricalcolata ha Sharpe 2,10 su questo periodo (valore di riferimento di questa prova, stessa fonte della 212).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna.

### Letture scelte
Vedi `risultati_duecentotredicesima/VERIFICA.md` e la sezione «Letture chiuse» delle regole, più le scelte elencate sopra in «Implementazione».
