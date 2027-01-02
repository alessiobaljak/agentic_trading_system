# Prova 043: letture chiuse prima di ogni rendimento

Scritto il 2 gennaio 2027 alle 07:11 UTC. Regole salvate nel commit indicato in `varianti.csv`. Nessuna cambia la domanda.

## Dati e calendario
1. Giorni di scambio = giorni in cui la Banca centrale europea pubblica il cambio. «Primo giorno del mese / della settimana» si contano su questi.
2. Serie dell'esame: un numero per ogni giorno da lunedì a venerdì 2001-2015, tolti 25 dicembre e 1° gennaio (come `dati.calendario`). Nei giorni senza cambio europeo il prezzo resta fermo e si conta solo la notte. Anno = 260 giorni.
3. «Dal giorno dopo»: il tasso di un giorno è quello della fonte del giorno di calendario precedente (come `spese.tassi`). Nessun riempimento all'indietro: una valuta entra quando ha tasso noto e cambio (rifà la regola di `spese` senza usare `tassi.csv`, che comincia a fine 2015).
4. Euro: tasso delle operazioni principali (minimo di offerta o fisso) fino al 31 ottobre 2008 compreso, tasso sui depositi dal 1° novembre 2008, dal sito dati della Banca centrale europea.
5. Yen: 0% nei giorni in cui la fonte non ha un valore (niente trascinamento dell'ultimo tasso). Per le altre valute l'ultimo valore resta valido.
6. Controllo dei tassi: seme 43; tre date a caso del 2001-2015 e, per ciascuna, tre valute a caso. Se la pagina di una banca centrale non si raggiunge da qui, si prende la valuta successiva dell'ordine estratto, e si scrive quale è saltata.

## Regola
7. «Valute non dollaro presenti» nel freno = quelle con cambio e tasso quel giorno. Freno come nella 004: media a 20 fino al venerdì (ultimo giorno di scambio prima), soglia sui 250 valori precedenti, almeno 60.
8. «Le sole dieci valute principali» (accanto): stessa regola della A (4 e 4, 0,375) sul gruppo USD EUR GBP JPY CHF AUD NZD CAD NOK SEK. È la modifica più piccola: cambia solo il gruppo.
9. Il 31 dicembre 2015 si chiude tutto, con le sue spese.

## Spese: dove sta ogni voce del README
10. «Alle 8:00-9:00 di New York» = la casella dell'ora 8 di `differenze.csv`, letta con `spese.differenza` alle 8:30 di ogni giorno lunedì-venerdì 2016-2024, tolto `spese.RICARICO`, media per coppia. Funzione `mercato()` di `motore.py`.
11. Raddoppiata è solo la differenza del mercato (è l'unica voce per cui le regole scrivono «due volte»); commissione e scarto come sono. «Spese non raddoppiate» = differenza una volta.
12. Differenza: `esegui()`, metà di (2 x media x moltiplicatore + commissione) a ogni ordine. Commissione 0,007% per giro: lì dentro, metà a ordine, mai triplicata. Scarto `spese.scarto` per ordine: `esegui()`.
13. Notizie forti e salti: le regole mettono il «per 3» sui giorni di composizione mensile (differenza del mercato e scarto); non c'è un calendario dei dati 2001-2015 e non si aggiunge altro. Tutti gli ordini eseguiti il primo giorno del mese hanno il per 3, freno compreso.
14. Interessi: `notte_di()`, (tasso della valuta - tasso del dollaro, col segno della posizione, meno il margine `spese.MARGINE_BASE`/`spese.MARGINE`) / 360 sul valore in dollari al prezzo del giorno; tripla il mercoledì, giovedì per USDCAD; 25 dicembre e 1° gennaio non contati.
15. Interessi sui contanti fermi: non contati. Singapore e lira turca: non nel gruppo.
16. «Differenza doppia» chiesta dal README come conto accanto: la base è già il doppio del misurato.
17. Protezioni, obiettivi, ordini in attesa: la regola non ne ha. Perdita dentro il giorno: con un prezzo al giorno non si misura; si scrive il giorno peggiore.

## Esame
18. Anno in perdita: somma dei giorni o conto composto non positivi (`esame.py`). t, discesa e anni da `esame.esame(serie, [Sharpe di A], periodo_di_sviluppo=False)`; le condizioni sono le quattro delle regole. La probabilità (una versione sola) si scrive ma non decide.

## Aggiunta del 2 gennaio 2027 alle 07:13 UTC, dopo il primo lancio
19. Nel conto accanto «sole dieci valute» il programma si è fermato: a marzo 2009 più valute hanno lo stesso tasso e il dollaro canadese risulta sia fra le 4 comprate sia fra le 4 vendute. Lettura: comprare e vendere la stessa quota si annulla (posizione zero), che è la regola presa alla lettera. Nella versione A il caso non capita mai, quindi non cambia. Quando ho scelto avevo già visto la riga di registro della A e di tre conti accanto; il conto interessato non decide niente. Il secondo lancio riscrive in registro le righe già calcolate, identiche.
