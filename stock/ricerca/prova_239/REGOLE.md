# Prova 239: il «doppio 7» di Connors sullo SPY
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Idea del proprietario (video di Irimi Labs, riga C di `stock/fonti/video_irimi_labs.md`).

## Regola del video, parola per parola
«S&P 500 sopra la media a 200 giorni: si compra quando chiude al minimo degli ultimi 7 giorni, si vende quando chiude al massimo degli ultimi 7.»

## Perché dovrebbe funzionare, e fonte
Sopra la tendenza lunga i cali di pochi giorni tendono a rientrare: chi vende per paura paga chi compra. Fonte: Larry Connors e Cesar Alvarez, «Short Term Trading Strategies That Work» (2008), strategia «Double 7s».
Parente (solo nome): azioni 35 (ritorno alla media con IBS e RSI a 2 giorni). Domanda diversa: segnale sul minimo e massimo di 7 chiusure.

## Dati
`stock/ricerca/dati/SPY.csv`, fino al 31/12/2024. Segnali su `Close` (senza dividendi), rendimenti su `Adj Close` (apertura rettificata con lo stesso rapporto). Prova: 2016-2024; il 1993-2015 si riporta accanto, fuori dalla lettura.
Casi contati: 86 ingressi nel 2016-2024, dentro circa il 29% dei giorni.

## Segnale, esecuzione, spese
* Alla chiusura di t: si entra se la chiusura è il minimo delle ultime 7 chiusure (oggi compreso) ed è sopra la media a 200; si esce se è il massimo delle ultime 7. Il filtro vale solo per entrare.
* Ordine all'apertura di t+1 (Connors compra alla chiusura: qui no, il segnale si sa solo a chiusura fatta). Spese 0,02% per lato, tasse di vendita; debito 6,75% l'anno su 360 giorni; contanti agli interessi (`stock/ricerca/contanti.py`). Conto 10.000 $.

## Versioni (tre, tutte riportate)
* **V1, fissata**: 100% SPY nei giorni del segnale, contanti negli altri.
* V2: 100% SPY sempre e un altro 100% a debito nei giorni del segnale (la forma «in più» dello stesso autore dei video per le bande di Bollinger).
* V3: V1 su QQQ, confronto sempre con lo SPY.

## Lettura scritta prima (decide solo V1)
Passa se valgono **tutte**:
1. guadagno composto più alto dello SPY con dividendi negli stessi giorni, e discesa più grande non peggiore;
2. le due probabilità almeno 0,80: (a) `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)` di `prova_001/esame.py`, voce `confronto_spy.probabilita_di_battere_lo_spy` (con Sharpe sopra lo SPY); (b) `esame(x - spy, sharpe_versioni=D, n_versioni=3)`, voce `esame.sconto.probabilita`. S e D: le tre versioni di questa prova;
3. segnale rimescolato: 100 giri (seme 239) con la serie dentro/fuori spostata in cerchio; il criterio 1 passa in al massimo 5;
4. **esame intero** con `giudizio.giudizio()`: al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

V2 e V3 si leggono con le stesse condizioni e si riportano; non sostituiscono V1.

## 2025-2026 e bocciatura
Si apre una volta sola, stesso codice, solo se V1 passa tutto e il revisore scrive PASS. Passa se rende più dello SPY con discesa non superiore. Fallisce se manca una condizione.

## Cosa si consegna
`RISULTATI.md`, `AMBIGUITA.md`, `varianti.csv`, codice; operazioni, quota di vinte, tabella contro lo SPY.
