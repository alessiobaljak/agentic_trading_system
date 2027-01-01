# Prova 031: letture delle regole

Scritte il 2027-01-01 14:44 UTC, prima di ogni rendimento. Nessun calcolo è stato eseguito.

## Blocco aperto (ferma la prova)
* La tabella degli indici di borsa non è nelle regole di questa prova. Va scritta in `INDICI.csv` in questa cartella (colonne `valuta,simbolo`), con le eventuali note su come si scaricano e si controllano gli indici.

## Letture scelte
1. Giorno u: il giorno di `calendario()` prima di t. Serve la chiusura datata u (ora della borsa) per tutti e due gli indici; il rendimento è contro la chiusura precedente dello stesso indice.
2. «250 casi precedenti»: i giorni lavorativi in cui tutti e due gli indici hanno un rendimento, dal 2014-12 in poi, escluso u.
3. Il primo giorno del 2016 non ha un giorno di calendario prima: non si opera.
4. Prezzi: apertura del primo minuto dalle 8:00 (12:30 nella C) di Londra, entro 5 minuti; uscita all'apertura del primo minuto dalle 16:00.
5. Guadagno in dollari: intraday, stesso cambio del giorno prima all'entrata e all'uscita, quindi il rapporto vale 1.
6. Peso 0,5 per posizione nel gruppo; per «altre» e «tutte» (solo informative) 4,5 diviso il numero di coppie.
7. Coppia da sola: 1 volta il conto; nella probabilità tutti gli Sharpe delle coppie provate nella stessa versione.

## Dove sta ogni spesa del README (in prova.py)
| Spesa | Dove |
|---|---|
| Differenza, ricarico compreso, all'ora in cui si compra | `operazioni`: `spese.differenza` |
| Scarto per ogni ordine | `operazioni`: `spese.scarto`, entrata e uscita |
| Per 3 nelle ore forti e alle decisioni di banca centrale | `per_tre`, `decisioni` |
| Interessi della notte | `operazioni`: `spese.notte`, solo se l'uscita rimandata passa le 17:00 di New York |
| Margine sugli interessi | dentro `spese.notte` |
| Lira turca a +20 punti | posizioni in giornata: nessun effetto salvo uscite rimandate oltre le 17:00 |
