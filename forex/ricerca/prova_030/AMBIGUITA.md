# Prova 030: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 14:40 UTC, dopo il solo scarico degli indici di borsa (nessun prezzo dei cambi letto).

| N. | Punto | Lettura scelta |
|---|---|---|
| 1 | Data dell'indice | data nel fuso della borsa; valgono solo chiusure con data prima di `t` (per la C: prima del terzultimo giorno) |
| 2 | Limite dei 5 giorni | 5 giorni di calendario: la chiusura al numeratore è al massimo 5 giorni prima del giorno di entrata; quella al denominatore (ultima del mese prima) al massimo 5 giorni prima del primo del mese. Altrimenti quella valuta non ha segnale |
| 3 | "nei giorni di banca centrale" | lettura prudente: nel giorno di una riunione (`banche_centrali.csv`) di una delle due valute, ogni ordine di quel giorno (data di Londra dell'ordine uguale alla data della riunione) paga differenza e scarto per 3, non solo i 5 minuti intorno all'annuncio. Canada e Nuova Zelanda non sono nella tabella |
| 4 | "entro 5 minuti" dalle ore del README | finestra di 5 minuti prima e 5 dopo |
| 5 | Prezzo di entrata e uscita | apertura del primo minuto che comincia dalle 8:00 (entrata, fino alle 8:05) e dalle 16:00 (uscita) di Londra |
| 6 | "scarto tipico" della B | scarto quadratico (campione) dei 36 `S` precedenti disponibili, almeno 12, senza quello corrente; per il 2015 i fine mese sono calcolati sugli indici. Senza storia la B non apre |
| 7 | Quote | gruppo: 4/9 del conto per coppia anche quando un'altra coppia del gruppo non apre; coppia da sola: 1 volta il conto |
| 8 | Valore giornaliero della C | posizione valutata all'ultimo prezzo prima delle 17:00 di New York (`dati.giorni`); se il giorno manca vale il precedente. Spese di acquisto all'acquisto |
| 9 | Cambio in dollari | quello del giorno prima dell'entrata e del giorno prima della valutazione o uscita (per A e B il rapporto è 1) |
| 10 | Esame delle coppie da sole | solo versione A; nella probabilità gli Sharpe di tutte le 42 coppie |
| 11 | Quota di guadagno di una valuta | gruppo: ogni coppia va alla sua valuta diversa dal dollaro; il dollaro è in tutte |
| 12 | Lira turca | solo chi compra USDTRY o EURTRY: conto in più con l'interesse pagato più alto di 20 punti l'anno per ogni notte |
| 13 | Differenza doppia | raddoppia la differenza (ricarico e moltiplicatore compresi), non lo scarto |
| 14 | Coppie senza indice | EURPLN, USDPLN, EURHUF, USDHUF, EURCZK, USDCZK escluse: 42 coppie. DKK ha l'indice solo dal 19 dicembre 2016 |

## Dove sta ogni spesa del README (in `calcolo.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, all'ora in cui si compra (con il ricarico e la fascia 16:55-17:00 di New York) | `spese.differenza` in `prezzo_ordine`: all'entrata per chi compra, all'uscita per chi vende |
| Ricarico dell'intermediario | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto` in `prezzo_ordine`, entrata e uscita |
| Notizie forti e banche centrali per 3 | `moltiplicatore`, applicato a differenza e scarto |
| Interessi della notte (con il margine dell'intermediario e la notte tripla) | `spese.notte` in `operazioni`, per ogni 17:00 di New York attraversata |
| Lira turca, 20 punti in più | `lira` in `operazioni` |
| Guadagno in dollari | `dati.in_dollari` del giorno prima |
| Ordini a limite o a stop, protezioni | non ce ne sono |
