# Prova 242: l'incrocio delle medie mobili a 50 e 200 giorni sullo SPY
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Idea del proprietario (video di Irimi Labs, riga I di `stock/fonti/video_irimi_labs.md`).

## Da dove viene la regola
Del video si conosce **solo il titolo** («Moving Average Crossover»). Si usa la forma più classica: comprati quando la media a 50 giorni sta sopra quella a 200, fuori quando sta sotto («incrocio d'oro» e «di morte»). Fonti: J. Murphy, «Technical Analysis of the Financial Markets» (1999); studio sulle regole di medie mobili: Brock, Lakonishok e LeBaron, «Simple Technical Trading Rules and the Stochastic Properties of Stock Returns» (Journal of Finance, 1992), su dati vecchi.

## Perché dovrebbe funzionare
I ribassi lunghi si formano piano (utili che calano, vendite che si trascinano): stare fuori quando la tendenza è girata toglie una parte delle discese grandi.
Parenti (solo nomi): azioni 28 (griglia fra paesi e classi), 106 e 108 (regole con la media a 200). Domanda diversa: incrocio di due medie sul solo SPY.

## Dati
`stock/ricerca/dati/SPY.csv`, fino al 31/12/2024. Medie su `Close`, rendimenti su `Adj Close` (apertura rettificata con lo stesso rapporto). Prova: 2016-2024; il 1993-2015 si riporta accanto, fuori dalla lettura.
Casi contati: **solo 4 ingressi nel 2016-2024** (11 prima), dentro circa l'80% dei giorni: poca forza statistica, va scritto nel rapporto.

## Segnale, esecuzione, spese
Alla chiusura di t: dentro (100%) se media 50 > media 200, altrimenti contanti. Ordine all'apertura di t+1. Spese 0,02% per lato, tasse di vendita; contanti agli interessi (`stock/ricerca/contanti.py`). Conto 10.000 $.

## Versioni (tre, tutte riportate)
* **V1, fissata**: 50 e 200 su SPY.
* V2: 20 e 50 su SPY.
* V3: 50 e 200 su QQQ, confronto sempre con lo SPY.

## Lettura scritta prima (decide solo V1)
Passa se valgono **tutte**:
1. guadagno composto più alto dello SPY con dividendi negli stessi giorni, e discesa più grande non peggiore;
2. le due probabilità almeno 0,80: (a) `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)` di `prova_001/esame.py`, voce `confronto_spy.probabilita_di_battere_lo_spy` (con Sharpe sopra lo SPY); (b) `esame(x - spy, sharpe_versioni=D, n_versioni=3)`, voce `esame.sconto.probabilita`. S e D: le tre versioni di questa prova;
3. segnale rimescolato: 100 giri (seme 242) con la serie dentro/fuori spostata in cerchio; il criterio 1 passa in al massimo 5;
4. **esame intero** con `giudizio.giudizio()`: al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## 2025-2026 e bocciatura
Si apre una volta sola, stesso codice, solo se V1 passa tutto e il revisore scrive PASS. Passa se rende più dello SPY con discesa non superiore. Fallisce se manca una condizione.

## Cosa si consegna
`RISULTATI.md`, `AMBIGUITA.md`, `varianti.csv`, codice; date degli incroci, tabella contro lo SPY.
