# Prova 240: uscire dallo SPY a meno 20% dal massimo e rientrare a più 5% dal minimo
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Idea del proprietario (video di Irimi Labs, riga D di `stock/fonti/video_irimi_labs.md`).

## Regola del video, parola per parola
«S&P 500: si vende quando è sceso del 20% dal massimo, si ricompra quando è risalito del 5% dal minimo.»

## Perché dovrebbe funzionare, e fonte
Nei grandi ribassi le vendite si trascinano (richiami di margine, fondi che tagliano il rischio): uscire evita la parte finale, e il 5% dal minimo dice che la vendita forzata è finita. Fonte della regola: il video. Studio sul quando gli stop aiutano: Kaminski e Lo, «When do stop-loss rules stop losses?» (Journal of Financial Markets, 2014): solo se i rendimenti si trascinano.
Parenti (solo nomi): azioni 96 (modello a stati sullo SPY) e 125 (assicurazione di portafoglio). Domanda diversa: soglie fisse dal massimo e dal minimo.

## Dati
`stock/ricerca/dati/SPY.csv`, fino al 31/12/2024. Soglie su `Close`, rendimenti su `Adj Close`. Prova: 2016-2024; lo stato all'inizio del 2016 viene dalla regola applicata dal 1993 (il 1993-2015 si riporta accanto, fuori dalla lettura).
Casi contati: **solo 3 uscite nel 2016-2024** (7 prima): la prova ha pochissima forza statistica, va scritto nel rapporto.

## Segnale, esecuzione, spese
* Da dentro: «massimo» = la chiusura più alta dall'ultimo rientro (dal 1993 la prima volta). Si esce se chiusura ≤ 0,80 × massimo.
* Da fuori: «minimo» = la chiusura più bassa dall'uscita. Si rientra se chiusura ≥ 1,05 × minimo; il massimo riparte da quella chiusura (senza questo si rivenderebbe subito).
* Ordine all'apertura del giorno dopo. Spese 0,02% per lato, tasse di vendita; contanti agli interessi (`stock/ricerca/contanti.py`). Conto 10.000 $.

## Versioni (tre, tutte riportate)
* **V1, fissata**: meno 20%, più 5%.
* V2: meno 10%, più 5%.
* V3: meno 20%, più 10%.

## Lettura scritta prima (decide solo V1)
Passa se valgono **tutte**:
1. guadagno composto più alto dello SPY con dividendi negli stessi giorni, e discesa più grande non peggiore;
2. le due probabilità almeno 0,80: (a) `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)` di `prova_001/esame.py`, voce `confronto_spy.probabilita_di_battere_lo_spy` (con Sharpe sopra lo SPY); (b) `esame(x - spy, sharpe_versioni=D, n_versioni=3)`, voce `esame.sconto.probabilita`. S e D: le tre versioni di questa prova;
3. segnale rimescolato: 100 giri (seme 240) con la serie dentro/fuori spostata in cerchio; il criterio 1 passa in al massimo 5;
4. **esame intero** con `giudizio.giudizio()`: al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## 2025-2026 e bocciatura
Si apre una volta sola, stesso codice, solo se V1 passa tutto e il revisore scrive PASS. Passa se rende più dello SPY con discesa non superiore. Fallisce se manca una condizione.

## Cosa si consegna
`RISULTATI.md`, `AMBIGUITA.md`, `varianti.csv`, codice; date di uscita e rientro, tabella contro lo SPY.
