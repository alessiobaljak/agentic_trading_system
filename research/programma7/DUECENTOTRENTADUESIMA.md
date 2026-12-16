# Prova 232 (GR): la parte del funding di Gate.io che il funding di Binance non spiega

Regole della sessione principale del 16 dicembre 2026, **scritte prima di ogni rendimento** (la prova 231 si è fermata al cancello 0, che
non guarda rendimenti: nessun rendimento di Gate è stato calcolato da nessuno).

## Da dove viene
La prova 231 (scarto fra il funding di Gate e quello di Binance) si è fermata al cancello 0: il segnale ha correlazione per rango +0,61 con
il punteggio di F5, perché contiene il funding di Binance e quello di Gate gli somiglia (+0,65 fra le monete,
`programma7/RISULTATI_DUECENTOTRENTUNESIMA.md`). L'idea di partenza resta: dove su un'altra piattaforma i compratori a leva pagano **più di
quanto ci si aspetta dal funding di Binance**, c'è domanda in più che Binance non vede ancora. Qui si prende solo quella parte: ciò che di
Gate resta dopo aver tolto quello che il funding di Binance già dice. Suggerita dal ricercatore della 231 (domanda aperta 2).

## Tutto come la prova 231, tranne il segnale
Dati, abbinamento Gate → Binance, controllo di unità, costi, varianti A, B, C, periodo di sviluppo (dal 29 gennaio 2023 al 31 dicembre
2024), controlli, «promettente», regola delle compagne e consegne sono quelli di `programma7/DUECENTOTRENTUNESIMA.md`, con il codice di
`programma7/duecentotrentunesima.py` importato e non modificato dove serve. Il controllo «terzo basso del volume di Gate» non si fa (il
volume delle candele di Gate è in contratti, senza il moltiplicatore: domanda aperta 4 della 231).

## Il segnale (fisso)
Ogni giorno di decisione *d* (00:00 UTC), fra le monete con il segnale della 231 in quel giorno:
* `g(i,d)` = somma sui N giorni prima di *d* del funding giornaliero di Gate; `b(i,d)` = la stessa somma per Binance (N = 7 per A e B, 28 per C);
* si stima fra le monete, quel giorno solo, la retta `g = α + β·b` (minimi quadrati ordinari, con l'intercetta);
* `e(i,d) = g(i,d) − (α + β·b(i,d))`, arrotondato a 12 decimali: **la parte di Gate che Binance non spiega**.
**Ipotesi decisa qui: long il quinto con *e* più alto, short il quinto con *e* più basso.** Il verso opposto è solo un controllo descrittivo.

## Cancello 0 (prima di ogni rendimento, come nella 231)
Gli stessi limiti della 231: quota sullo stesso lato di G1 o di F5 sopra 35% su un lato → si ferma; correlazione per rango con il punteggio
di F5 sopra +0,30 → si ferma (sotto −0,30 si scrive «è il contrario di F5» e si continua); correlazione con il rendimento a 7 e a 28 giorni
sopra 0,6 in valore assoluto → si ferma. Si scrive anche la correlazione per rango fra *e* e *b* (attesa vicina a 0 per costruzione).

## Conto delle prove
Tre varianti (A, B, C), nella stessa famiglia della 231 («il funding di un'altra piattaforma contro Binance»); la 231 non ha varianti
calcolate. Atteso stimato: circa 10 USDT l'anno su 1.000 (probabilità bassa, circa 0,04: il segnale è più debole dello scarto intero).
