# Prova 238: bande di Bollinger sullo SPY (si compra sotto la banda bassa, sopra la media a 200)
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Idea del proprietario (video di Irimi Labs, riga B di `stock/fonti/video_irimi_labs.md`).

## Regola del video, parola per parola
«S&P 500: si compra quando chiude sotto la banda bassa, solo se sta sopra la media a 200 giorni; si vende quando torna sopra la sua media; in più: tenere sempre l'S&P e raddoppiare a debito solo in quei giorni.»

## Perché dovrebbe funzionare, e fonte
In un mercato in salita un calo brusco viene spesso da vendite forzate o di paura: chi compra in quel momento è pagato per dare liquidità. Fonte: John Bollinger, «Bollinger on Bollinger Bands» (2001); la regola d'acquisto è quella del video.
Parente (solo nome): azioni 35 (ritorno alla media con IBS e RSI a 2 giorni). Domanda diversa: segnale con bande a due scarti e filtro a 200 giorni.

## Dati
`stock/ricerca/dati/SPY.csv` (Yahoo, dal 1993), fino al 31/12/2024. Segnali sulla chiusura senza dividendi (`Close`), rendimenti con dividendi (`Adj Close`; apertura rettificata con lo stesso rapporto). Prova: 2016-2024; il prima serve solo a riempire le medie (il 1993-2015 si riporta accanto, fuori dalla lettura).
Casi contati (solo ingressi): 29 nel 2016-2024, dentro circa il 12% dei giorni.

## Segnale, esecuzione, spese
* Alla chiusura del giorno t: media = media delle ultime 20 chiusure; banda bassa = media meno 2 scarti (scarto della popolazione, ddof 0).
* Si entra se chiusura < banda bassa e chiusura > media delle ultime 200; si esce se chiusura > media a 20. Il filtro a 200 vale solo per entrare.
* Ordine all'apertura del giorno t+1. Spese 0,02% per lato, tasse di vendita, commissione 0; debito 6,75% l'anno su 360 giorni; contanti fermi agli interessi (`stock/ricerca/contanti.py`). Conto di partenza 10.000 $.

## Versioni (tre, tutte riportate)
* **V1, fissata**: la forma completa del video: 100% SPY sempre, 200% (un altro 100% a debito) nei giorni del segnale.
* V2: la regola base: 100% SPY nei giorni del segnale, contanti negli altri.
* V3: la regola base su QQQ (`dati/QQQ.csv`), confronto sempre con lo SPY.
Scelta della sessione principale il 30 dicembre 2026, prima di ogni calcolo: la regola base sta in borsa circa il 12% dei giorni e da sola non può battere lo SPY; il video stesso presenta come arrivo la forma completa.

## Lettura scritta prima (decide solo V1)
Passa se valgono **tutte**:
1. criterio del proprietario: guadagno composto più alto dello SPY con dividendi negli stessi giorni, e discesa più grande non peggiore;
2. le due probabilità almeno 0,80: (a) `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)` di `prova_001/esame.py`, voce `confronto_spy.probabilita_di_battere_lo_spy` (con Sharpe sopra lo SPY); (b) `esame(x - spy, sharpe_versioni=D, n_versioni=3)`, voce `esame.sconto.probabilita`. S e D: le tre versioni di questa prova;
3. segnale rimescolato: 100 giri (seme 238) con la serie dentro/fuori spostata in cerchio di un numero di giorni a caso; il criterio 1 passa in al massimo 5;
4. **esame intero** con `giudizio.giudizio()`: al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

V2 e V3 si leggono con le stesse condizioni e si riportano; non sostituiscono V1.

## 2025-2026 e bocciatura
Si apre una volta sola, stesso codice, solo se V1 passa tutto e il revisore scrive PASS. Passa se rende più dello SPY con discesa non superiore. Fallisce se manca una condizione.

## Cosa si consegna
`RISULTATI.md`, `AMBIGUITA.md`, `varianti.csv`, codice; operazioni, quota di vinte, guadagno medio e perdita media, tabella contro lo SPY.
