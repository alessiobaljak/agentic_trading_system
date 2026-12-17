# Prova 241 (FR): le monete che reggono quando il mercato scende

Regole della sessione principale del 17 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (17 dicembre 2026, con quattro schermate di CoinMarketCap a 24 ore e a 7 giorni): «ogni giorno ci sono crypto che anche se il
mercato scende salgono, oppure se scende scendono a doppia cifra quando magari altre sono di qualche punto [...] se lo estendi a 7 giorni è
ancora più evidente... non c'è un modo per riconoscere queste monete e creare un algoritmo?».

Già provato e chiuso, vicino ma diverso: il momento delle 3 settimane (prova 49), l'inversione di un giorno (67, 85), il momento residuo
(190), l'inversione di una settimana con il volume (192), il rischio al ribasso misurato come sensibilità al mercato (189), le monete forti
nei rialzi (207). **Mai provato**: misurare quanto una moneta ha retto (o è crollata) **nei soli giorni in cui il mercato scendeva**, e
usarlo per scegliere.

## Il perché
Una moneta che sale o tiene mentre il Bitcoin scende ha compratori suoi (una notizia, una catena che cresce, chi accumula); se quei
compratori restano, continua a fare meglio nei giorni dopo. Al contrario, chi crolla più del mercato nei giorni di discesa ha venditori
forzati o in uscita. È un'ipotesi: si misura, nei due versi.

## Dati e universo
Pannello giornaliero della ricerca (`research/programma6/seconda.pannello`, con `research/src/vault.py`, `pannello_sviluppo`: solo fino al
31 dicembre 2024); universo di G1 del giorno (le 100 monete per volume). Rendimento del giorno = chiusura su chiusura alle 00:00 UTC.
**Giorno di discesa**: rendimento del Bitcoin (BTCUSDT) sotto zero.

## Il segnale (fisso)
Per ogni moneta *i* e giorno di decisione *d* (00:00 UTC), con i soli giorni chiusi prima di *d*:
`r(i,d) = media, sui giorni di discesa fra gli N giorni prima, di (rendimento della moneta − rendimento del Bitcoin)`; servono almeno 2
giorni di discesa se N = 7, almeno 6 se N = 28; se no, la moneta non ha segnale quel giorno (e non si sceglie).
**Ipotesi decisa qui: long il quinto con r più alto (chi regge), short il quinto con r più basso (chi crolla).**

## Le varianti (fisse, nessun'altra dopo i risultati)
* **A: ogni giorno, come G1**, N = 7; quinti, banda 20/40, pesi inverso della volatilità a 30 giorni, 200%, motore e ordini a limite di G1
  (come la variante A della prova 231).
* **B: ogni lunedì, come F5**, N = 28; motore, universo, banda, pesi e ordini a limite di F5, 200% (come la variante B della 231).
* **C: la lettura alla lettera delle schermate, a settimana**: ogni lunedì, long le monete salite **almeno 10 punti più del Bitcoin** nei 7
  giorni prima, short quelle scese **almeno 10 punti più del Bitcoin**, pesi uguali per lato, ogni lato al 100% (se un lato è vuoto, quel
  lato sta in contanti), tenute 7 giorni, ordini a limite come F5.

## Cancello 0 (prima di ogni rendimento)
Per A e B, come nelle prove 231-233: quota sullo stesso lato di G1 o di F5 sopra il 35% su un lato → si ferma; correlazione per rango con il
punteggio di F5 sopra +0,30 → si ferma; correlazione per rango con il rendimento a 7 e a 28 giorni sopra 0,6 in valore assoluto → si ferma
(«è il momento già provato»). Per C, che è il rendimento relativo a 7 giorni per costruzione, solo la quota sullo stesso lato di G1 e F5;
accanto si scrive la correlazione con il momento delle 3 settimane (prova 49) e con l'inversione di una settimana (192).

## Cosa si misura e come si giudica (sul 2021-2024)
Per A, B, C, per F5 e per G1 sugli stessi giorni: composto l'anno, Sharpe a 52 settimane, discesa, ogni anno, spese e funding, monete per
lato, correlazione con F5 e G1, correlazione con il Bitcoin.
**Promettente** se, per almeno una variante: (1) l'esame in vigore (`asticella.esame`, famiglia nuova, +3) è PROMETTENTE; (2) Sharpe
sopra quello di G1 (per A) o di F5 (per B e C) sugli stessi giorni di almeno 0,10; oppure, se perde un anno, (2b) **la regola delle
compagne** (15 dicembre): accanto a F5 all'80/20 batte in Sharpe F5 da sola **e** F5 + 20% Bitcoin, con la discesa non più profonda di 5
punti; (3) **contro il caso**: 200 giri con il segnale mescolato fra le monete dentro lo stesso giorno (semi 241+i); la variante sopra il 95°
percentile; (4) il verso opposto non migliore.

## Il periodo chiuso
Dal 1° gennaio 2025 resta chiuso; si apre una volta sola, con lo stesso codice, solo per una variante promettente dopo la revisione di
backtest-auditor (`research/VAULT.md`).

## Cosa si consegna
`research/programma7/duecentoquarantunesima.py`, `RISULTATI_DUECENTOQUARANTUNESIMA.md`, `risultati_duecentoquarantunesima/` con
`settimane_A/B/C.csv.gz` (indice in giorni dall'epoca, colonna `netto`, solo fino al 2024). A schermo al massimo 20 righe.

## Conto delle prove
Tre varianti, una famiglia nuova: «chi regge nei giorni di discesa».
