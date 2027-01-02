# Prova 048: ambiguità chiuse prima di ogni rendimento

Scritto il 2 gennaio 2027, fra le 08:20 e le 08:30 UTC, prima di ogni calcolo di rendimenti.

## Letture scelte
1. «Ieri» = il giorno di scambio valido precedente della stessa coppia (lunedì-venerdì, almeno 600 minuti), anche se in mezzo c'è un giorno non valido: è la definizione scritta nella regola. «Giorno di ieri non valido» vale solo quando un giorno valido precedente non esiste. L'altra lettura (niente se il giorno di borsa subito prima è quasi vuoto) non è stata calcolata.
2. A = media di (massimo − minimo) dei 20 giorni validi prima di oggi, della coppia scambiata. Il 2015 fa da storia.
3. Gemella: per ogni coppia gli ultimi 120 giorni validi finiti prima del mese (almeno 100, per X e per Y); variazione = chiusura su chiusura del giorno valido precedente; correlazione sulle date in comune (almeno 80); a parità, ordine alfabetico.
4. «Va sotto» e «va sopra»: strettamente. Rientro: chiusura strettamente dentro. Prima rottura del lato fra le 03:00 e le 10:59 comprese.
5. Candele: di 15 minuti valide con almeno 4 minuti presenti, di 1 ora con almeno 15 (la regola della scheda «15 minuti per ora», in proporzione). Una candela non valida si salta, si guarda la successiva. Finiscono entro le 11:00.
6. Gemella «non ha rotto»: nessun minuto di Y oltre il suo livello dalle 17:00 alla fine della candela; servono almeno 300 minuti di Y in quell'intervallo.
7. Primo segnale: per ogni X e giorno quello che finisce prima; a parità, la rottura avvenuta prima. Se poi manca il prezzo di entrata, quel giorno non si cerca un secondo segnale.
8. Entrata: prima apertura di minuto dalla fine della candela, con meno di 5 minuti di ritardo.
9. Estremo del giorno: dalle 17:00 alla fine della candela del segnale, sui prezzi dei file. Il livello così ottenuto, per chi ha venduto, si guarda sul prezzo d'acquisto (lettura prudente: protezione un poco più vicina). La distanza minima 0,15 A e l'obiettivo a 2 volte la distanza si misurano dal prezzo di entrata effettivo (differenza e scarto dentro).
10. Uscita a tempo: apertura del primo minuto dalle 15:00 di New York in poi; se in quel minuto il prezzo è già oltre la protezione il conto è lo stesso (si esce all'apertura). Se si passano le 17:00 si conta la notte e il giorno si valuta all'ultimo prezzo.
11. Conto per il calcolo della posizione = conto del momento: la posizione è una frazione del conto e la serie è il guadagno netto in frazione. Il conto di 10.000 $ serve solo a dire le cifre. Il «cambio del giorno prima» è uguale in entrata e in uscita per chi chiude in giornata.
12. Limite di 5 volte: entrate in ordine di ora e poi di coppia; se la nuova posizione porterebbe oltre 5 si salta intera.
13. Versione B: il gruppo è quello della coppia X che dà il segnale (gli stessi eventi di A), la coppia scambiata è Y, anche fuori dal gruppo. Stessa Y nello stesso giorno: vale solo la prima richiesta, anche se il verso è opposto. La protezione e A sono quelli di Y.
14. «Ognuna da sola»: posizione 1 volta il conto; in B la coppia è quella scambiata. La probabilità di una coppia da sola usa gli Sharpe di tutte le 48 coppie della stessa versione.
15. Probabilità del gruppo: gli Sharpe delle 3 versioni sul gruppo delle 28.
16. Notizie forti: dalle ore scritte per i 5 minuti dopo; riunioni di banca centrale nei 5 minuti prima e dopo; valgono per tutte le coppie (più prudente).
17. Differenza doppia: tutta la differenza raddoppiata, commissione compresa, con livelli e posizioni ricalcolati.
18. Quota per valuta: ogni operazione conta per tutte e due le sue valute. Esposizione per valuta: somma con segno delle posizioni aperte; massima in assoluto, e media sui giorni del massimo di ciascun giorno.
19. 15 gennaio 2015: conto a parte su gennaio 2015 (gemella scelta sul 2014), differenze di gennaio 2016, nessun interesse se un'operazione passa la notte (i tassi non ci sono).
20. Perdita peggiore dentro il giorno: minuto per minuto, ogni posizione al prezzo peggiore del minuto (leggermente pessimistica).

## Dove sta ogni spesa della scheda del mercato (`forex/ricerca/prova_048/motore.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita (una per giro, all'ora in cui si compra), con l'allargamento 16:55-17:00 | `spese.differenza` in `prezzi_coppia`; in `simula` dentro l'entrata di chi compra e dentro livelli e uscita di chi ha venduto |
| Commissione 0,007% a giro, mai triplicata | già dentro `spese.differenza` |
| Scarto su ogni ordine a mercato o a stop (entrata, protezione, uscita a tempo) | `spese.scarto` in `simula` |
| Notizie forti: differenza del mercato e scarto per 3 | `ore_forti`, passata a `spese.differenza`; lo stesso vettore triplica lo scarto |
| Interessi della notte | `spese.notte` in `simula`, solo se si passano le 17:00 |
| Ordine a limite eseguito solo se superato dello scarto; stop all'apertura se il minuto salta; stop prima dell'obiettivo; niente acquisti in attesa 16:55-18:00 | `simula` |
| Lira turca, interesse più alto di 20 punti per chi è venduto in lire | `analisi` (si applica alle notti di chi compra USDTRY o EURTRY) |
| Guadagno in dollari con il cambio del giorno prima | `simula` (uguale a 1 in giornata; cambio diverso solo per le operazioni che passano la notte) |
| Settimana, giorni di festa, 25 dicembre e 1° gennaio | `dati.pulisci`, `dati.calendario`, operazioni fuori calendario sommate al giorno dopo |
