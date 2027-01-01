# Prova 037: la tendenza dei due fattori delle valute (il dollaro e la differenza dei tassi)

Scritte il 1° gennaio 2027, prima di ogni calcolo.

## Perché dovrebbe funzionare, e la fonte
* Shaojun Zhang, «Dissecting currency momentum», Journal of Financial Economics 144(1), 2022, pagine 154-173: la tendenza fra valute viene quasi tutta dai due movimenti comuni (il dollaro contro tutte; le valute a tasso alto contro quelle a tasso basso), che si ripetono; il pezzo proprio di ogni valuta quasi non si ripete. Un fattore rende in media solo dopo essere stato positivo. Dati dal marzo 1976 al novembre 2020, fino a 48 valute.
* Riassunto letto: alphaarchitect.com, «Is currency momentum factor momentum» (settembre 2021). I rendimenti in cifre dello studio **non sono stati letti**.
* Chi paga: i fondi e le imprese che cambiano esposizione al dollaro e ai tassi lentamente, e chi tiene il rischio comune senza ridurlo dopo le perdite.
* Parente in un altro mercato: «il momento dei fattori fra monete» (crypto). Domanda diversa: nelle valute i fattori sono il dollaro e gli interessi, con forze proprie (banche centrali, copertura dei cambi).
* Parenti in forex: «la differenza dei tassi fra quindici valute con il freno sulla paura» e «tre stili insieme ogni mese». Domanda diversa: qui non si sceglie quale valuta comprare per la sua forza né si tiene sempre la differenza dei tassi; il **guadagno passato del fattore intero** decide se tenerlo diritto o rovescio.

## Dati
`dati.minuti` e `dati.giorni` (2016-2024) e, per avere storia, 2014-2015 con `python3 -m forex.ricerca.scarica storia` (già previsto per la storia di un segnale); tassi ufficiali `ricerca/tassi.csv` via `spese.tassi()` (noti il giorno prima). Gratuiti e già usati dagli strumenti.

## Gruppo (deciso prima)
15 valute contro dollaro: EUR, GBP, JPY, AUD, NZD, CAD, CHF, NOK, SEK, SGD, MXN, ZAR, PLN, HUF, CZK. Fuori: corona danese e dollaro di Hong Kong (cambio legato) e lira turca (il tasso ufficiale non è quello vero fuori dalla Turchia). Lettura in più, informativa: con la lira (e il conto con l'interesse di 20 punti più alto per chi vende lire). La regola è fra valute: non si prova coppia per coppia; gli incroci non aggiungono scommesse (sono differenze fra queste stesse posizioni).

## I due fattori
* Rendimento di una valuta contro dollaro in un giorno: variazione del prezzo di mezzo alle 16:00 di New York (rovesciata per le coppie col dollaro davanti) più (tasso della valuta meno tasso americano)/360 per i giorni di calendario. Senza margine: è il segnale.
* **Fattore dollaro**: tutte le 15 contro dollaro a parti uguali, somma dei valori assoluti 1.
* **Fattore interessi**: il giorno della decisione si ordinano le 15 per tasso ufficiale; +0,1 su ognuna delle 5 più alte, −0,1 su ognuna delle 5 più basse (somma dei valori assoluti 1). A parità di tasso, ordine alfabetico. Il rendimento passato del fattore si calcola ricostruendolo mese per mese con la lista di allora.

## Segnale, entrata, uscita (versione A, la fissata)
* Decisione all'ultimo giorno di scambio di ogni mese, dopo le 16:00 di New York. Per ciascuno dei due fattori: se il rendimento del **mese appena chiuso** è positivo si tiene il fattore diritto, se è negativo rovescio (zero: niente).
* Posizione di ogni valuta = somma delle due posizioni (le parti opposte si compensano). Leva: si moltiplica per 2, quindi al massimo 4 volte il conto.
* **Entrata alle 3:10 di New York** del primo giorno di scambio del mese (prezzo entro 5 minuti). Si scambia solo la differenza fra la posizione vecchia e la nuova; le differenze fra acquisto e vendita si pagano sulla parte scambiata (un giro intero ogni volta che una quantità si apre e poi si chiude). Nessuna protezione.
* Prezzo mancante: quella valuta si cambia al primo prezzo dopo.
* Anno parziale: il primo mese giudicato è gennaio 2016 (decisione di fine dicembre 2015).

## Versioni (tre in tutto)
* **A (fissata)**: un mese di memoria.
* **B**: il peso di ogni fattore è la media dei segni a 1, 3 e 12 mesi.
* **C**: decisione ogni venerdì sulle ultime 21 giornate, entrata il lunedì alle 3:10 di New York.

## Spese
`spese.differenza` all'ora dell'entrata, `spese.scarto`, `spese.notte` ogni notte (margine 0,75% l'anno; 2% corona ceca, fiorino, rand, peso, zloty).

## Il conto a mente
* 12 decisioni l'anno; scambio medio circa 1 volta il conto al mese a circa 4 punti base: −0,5% l'anno.
* Margine sugli interessi con esposizione di circa 2-3 volte: da −2% a −3% l'anno.
* Lo studio: rendimenti in cifre non letti. **Ipotesi nostra**: rapporto fra guadagno e oscillazione 0,6 con oscillazione del conto 8% l'anno, cioè circa +5% prima delle spese, quindi circa **+2%** dopo.
* Come può chiudere in guadagno ogni anno: nove anni tutti positivi con un guadagno di questa misura sono molto improbabili; servirebbe che il dollaro e i tassi facessero tendenze chiare in ogni anno. Probabilità di passare l'esame stimata: circa 2%.

## L'esame (2016-2024)
`ricerca/esame.py` sulla serie di A, posizioni valutate ogni giorno: netto positivo; **nessun anno in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando le versioni A, B, C. Accanto: mesi in guadagno, per anno, i due fattori separati, quota per valuta, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, differenza doppia.

## Nel 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice, A: netto positivo, rapporto fra guadagno e oscillazione almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
La ripetizione dei fattori è sparita dopo il 2008; il margine dell'intermediario supera il guadagno; giri di direzione del dollaro a metà mese; un solo anno senza tendenza.
