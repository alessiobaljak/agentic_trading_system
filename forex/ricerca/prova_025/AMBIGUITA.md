# Prova 025: letture chiuse prima di ogni rendimento

Scritte il 2027-01-01 13:46 UTC, dopo aver guardato solo posizioni, date e tassi (nessun prezzo confrontato, nessun rendimento).

## Posizioni e segnale
1. "155 rapporti precedenti": i rapporti di quella valuta (le settimane in cui c'è), senza quello di oggi; si contano quelli con n strettamente più bassa; soglie comprese.
2. Settimana senza rapporto di una valuta (succede molto al neozelandese fino al 2006): quella valuta non ha segnale quella settimana e non entra nella media del dollaro. Non si porta avanti il dato vecchio.
3. Quale rapporto si usa al martedì g: l'ultimo con data fino a g meno 6 giorni (il martedì prima, o il lunedì/mercoledì delle settimane di festa; mai uno più fresco). Se la data è il venerdì della settimana prima non è ancora scelto.
4. Rapporti prima del 2000: servono solo a fare il posto. Il primo che muove il conto è quello del 2000, scambiato il martedì dopo.
5. Euro: solo rapporti dal 1999. Il dollaro vuole almeno cinque altre valute presenti.
6. Settimane di chiusura del governo (martedì dal 1° ottobre al 5 novembre 2013): segnale zero, cioè le posizioni si chiudono il 1° ottobre e si riaprono il 12 novembre. La pagina ufficiale degli annunci (parte che copre il 2008-2015) non mostra altre interruzioni delle valute: niente da aggiungere. Dati usciti con un giorno di ritardo per le feste stanno prima del martedì di scambio.
7. Correzioni pubblicate dopo: la fonte dà i dati di oggi, comprese le correzioni successive (per le valute un annuncio del 27 maggio 2010). Non si può ricostruire la prima stampa.

## Prezzi, ordini, conto
8. Giorni della serie: tutti i lunedì-venerdì dal 3 gennaio 2000 al 31 dicembre 2015 (Natale e Capodanno compresi, a zero).
9. Senza cambio di riferimento (feste europee) non si scambia e non si valuta: il giorno è zero, e il guadagno passa al primo giorno dopo. "Martedì dopo, se manca il primo giorno dopo": primo giorno con il cambio.
10. A ogni martedì la quantità voluta è peso per il conto del giorno prima (3 volte diviso per la somma dei pesi, al massimo 1 per coppia; l'avanzo non si ridistribuisce); si scambia solo la differenza di quantità. Fra un martedì e l'altro le quantità restano ferme.
11. Valuta del guadagno in dollari: cambio del giorno di scambio prima (scelte fisse), anche per la quantità e le spese.
12. L'ultimo giorno (31 dicembre 2015) si chiude tutto e si pagano le spese di chiusura.
13. Anno in perdita: somma dei giorni non positiva oppure conto composto non positivo (come in esame.py). Netto positivo: somma e conto finale tutti e due sopra zero. Sharpe e giorni efficaci: esame.sharpe e esame.giorni_efficaci (20 ritardi), t = Sharpe per radice di giorni efficaci/260.

## Spese (dove sta ciascuna nel calcolo: motore.py)
14. Differenza: media di spese.differenza sui giorni lunedì-venerdì 2016-2024 alle 8:00 di New York (ricarico dell'intermediario già dentro, quindi raddoppiato anche lui); si raddoppia e se ne paga metà a ogni ordine, acquisto e vendita: cioè per ogni ordine una volta la media. Funzione "costi".
15. Scarto: due volte spese.scarto per ogni ordine. Funzione "costi".
16. Interessi: per ogni notte di calendario fra due giorni con cambio, (lato per differenza dei tassi meno 0,75%) su 360, sul valore al cambio del giorno precedente. Tasso di una notte = quello del giorno di calendario prima. La notte tripla del mercoledì non serve: si contano i giorni veri (25 dicembre e 1° gennaio compresi). Nessun margine maggiorato: nelle 28 coppie non ci sono emergenti.
17. Moltiplicatore per 3 delle notizie e allargamento delle 16:55 di New York: non si applicano (lo scambio è alle 14:15 di Francoforte e le regole danno la loro spesa, raddoppiata). Interessi sui contanti: non contati. Lira turca: non è nel gruppo.
18. Margine 1,5% solo accanto.

## Tassi
19. Euro: tasso principale (BIS, area euro) fino al 31 ottobre 2008 compreso, tasso sui depositi dal 1° novembre 2008.
20. Yen: 0% dal 19 marzo 2001 al 8 marzo 2006 e dal 4 aprile 2013 (la fonte è vuota proprio lì). Buco della fonte dal 12 febbraio 1999 al 10 agosto 2000: ultimo valore (0,25%), come dice la regola sui buchi, anche se allora il tasso vero era vicino a zero.

## Accanto, senza decidere
21. Guadagno per valuta: il risultato di ogni coppia si divide fra le due valute in proporzione al valore assoluto del loro segnale.
22. Posti mescolati: per ogni valuta i suoi posti validi si rimescolano fra le sue stesse settimane (valute indipendenti, pausa 2013 esclusa), 200 giri, seme 25. Si conta in quanti giri lo Sharpe netto è più alto; accanto anche il guadagno totale.

## Controllo dei prezzi (soglie scritte prima di guardare)
23. Cambi incrociati della Banca centrale europea contro la media dei prezzi a un minuto fra le 14:10 e le 14:15 di Francoforte, 2013-2015, tutte le 28 coppie: passa se per ogni coppia la distanza mediana è sotto 0,10%, il 99° su 100 sotto 0,60% e i giorni confrontati almeno 600.

## Nota aggiunta dopo il calcolo (1° gennaio 2027, verso le 13:50 UTC; nessun cambio al programma)
24. La fonte ha rapporti settimanali anche nel 1996-1999 (allora usciti ogni due settimane): sono stati usati tutti per il posto, perché al primo segnale del 2000 erano tutti pubblici. Era la lettura del programma fin dall'inizio.
