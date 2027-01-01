# Prova 010: ambiguità chiuse prima di ogni rendimento

Chiuse il 2027-01-01 12:08 UTC, prima di scrivere il programma e prima di ogni rendimento.

## Letture scelte
1. **Giorni**: quelli di `dati.calendario()`. «Chiusura di ieri» = giorno precedente del calendario (il lunedì è il venerdì); se quel giorno non ha il prezzo, niente entrata.
2. **Prezzo di controllo all'ora T**: chiusura dell'ultimo minuto iniziato fra T-5 e T-1. Entrata e uscita: apertura del primo minuto iniziato da T in poi (l'entrata solo entro T+4).
3. **Chiusura di ieri**: ultimo minuto iniziato fra le 15:55 e le 15:59 di New York. **Apertura**: primo minuto iniziato fra le 07:00 e le 07:15 di Londra.
4. **Uscita di fine giornata**: apertura del primo minuto dalle 16:00 di New York; se manca, primo prezzo dopo (anche il giorno dopo: allora si contano gli interessi).
5. **sigma(ora)**: i 14 giorni di calendario precedenti, almeno 10 con apertura e prezzo a quell'ora di Londra. Il giorno stesso non entra.
6. **Media del giorno**: media semplice delle chiusure dei minuti dalle 07:00 di Londra fino a T escluso.
7. **Protezione di chi ha venduto**: vale la riga «lo stop di chi ha venduto scatta sul prezzo d'acquisto»: si esce se controllo × (1 + differenza) è sopra il minore fra banda bassa e media (bande e media sui prezzi di vendita). L'entrata usa il prezzo di vendita nei due versi. La lettura senza differenza non si calcola.
8. **Se manca il prezzo di controllo o sigma** a un controllo di uscita, quel controllo si salta (la posizione resta).
9. **Versione C**: a ogni controllo prima si vede l'uscita; allo stesso controllo si può solo girare dall'altra parte, non ricomprare lo stesso verso; ai controlli dopo si può rientrare anche nello stesso verso.
10. **Una posizione per coppia**: se l'uscita è in ritardo per buchi, non si rientra finché non è chiusa.
11. **Finestre care**: l'ora che conta è quella del minuto in cui l'ordine è eseguito, nei 5 minuti [X, X+5).
12. **Posizione chiusa in un giorno dopo** (solo buchi): il guadagno si segna tutto nel giorno di uscita.
13. **Le altre 20**: esame con una sola versione (la A, l'unica calcolata su di loro).
14. **Coppie singole**: posizione 1 volta il conto, probabilità con gli Sharpe delle 48 coppie. In `serie_coppie_A.csv.gz` e in `operazioni_*.csv.gz` i guadagni sono in frazione del valore della posizione (1 volta il conto).
15. **Registro**: una riga per versione e gruppo in `varianti.csv`; le 48 coppie singole sono una riga sola con il dettaglio in `per_coppia.csv`.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove, nel programma `motore.py` |
|---|---|
| Differenza fra acquisto e vendita (ricarico compreso) | `spese.differenza` una volta per giro, sul prezzo dell'ordine di acquisto (entrata se si compra, uscita se si era venduto): vale la sezione «Chiuso prima del calcolo» |
| Ricarico dell'intermediario | già dentro `spese.differenza` |
| Scarto | `spese.scarto` su ogni ordine, entrata e uscita |
| Notizie forti e salti (per 3) | le cinque finestre scritte nelle regole: 07:00 e 09:30 di Londra, 08:30, 10:00 e 14:00 di New York. Le ore della Banca centrale europea e della Banca d'Inghilterra non sono nella lista delle regole e non si aggiungono |
| Interessi della notte | `spese.notte`, solo se una posizione passa le 17:00 di New York (solo per buchi nei dati) |
| Lira turca, interesse più alto di 20 punti | conto a parte sulle notti di chi vende lire |
| Ordini in attesa | non ce ne sono |
| Valuta del guadagno in dollari | cambio del giorno prima (`dati.in_dollari`); nel giorno stesso il rapporto è 1 |
| Interessi sui contanti fermi | non si contano |
