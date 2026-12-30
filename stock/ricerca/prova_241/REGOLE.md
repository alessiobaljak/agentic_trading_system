# Prova 241: quanto puntare con il criterio di Kelly dimezzato, sulle regole delle bande di Bollinger e del doppio 7
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Idea del proprietario (video di Irimi Labs, riga E di `stock/fonti/video_irimi_labs.md`).

## Regola del video, parola per parola
«Quanto puntare: vittorie in % meno (perdite in % diviso guadagno medio su perdita media), poi la metà.» Si applica a una strategia qualunque; qui alle regole B e C dello stesso elenco, riscritte sotto per intero: questa prova non legge risultati di nessun'altra.

## Perché dovrebbe funzionare, e fonte
La quota proporzionata al vantaggio misurato fa crescere il conto più in fretta nel lungo periodo; la metà protegge dall'errore di stima. Kelly, «A New Interpretation of Information Rate» (1956); E. Thorp, «The Kelly Criterion in Blackjack, Sports Betting and the Stock Market». La formula nasce per scommesse in cui si perde tutta la posta: usata come quota di una posizione (come fa il video) è prudente.
Parenti (solo nomi): azioni 60 (leva dosata dalla volatilità) e 125. Domanda diversa: quota decisa dalle operazioni passate della strategia.

## Dati e regole di ingresso
`stock/ricerca/dati/SPY.csv`, fino al 31/12/2024. Segnali su `Close`, rendimenti su `Adj Close` (apertura rettificata con lo stesso rapporto). Ordine all'apertura del giorno dopo il segnale.
* Regola B: entrata se chiusura < media a 20 meno 2 scarti (ddof 0) e chiusura > media a 200; uscita se chiusura > media a 20.
* Regola C: entrata se chiusura = minimo delle ultime 7 chiusure e sopra la media a 200; uscita se chiusura = massimo delle ultime 7.

## La quota (decisa solo con il passato)
A ogni ingresso, con **tutte le operazioni della stessa regola già chiuse** (dal 1993, al netto delle spese): V = quota di vinte, R = guadagno medio delle vinte diviso perdita media (in valore assoluto) delle perse; f = V − (1 − V)/R; quota = f/2 del valore del conto, fissa fino all'uscita.
Se le operazioni chiuse sono meno di 20, o non ce n'è nessuna persa o vinta, o f ≤ 0: non si entra. (Casi contati nel 1993-2015: 62 per B, 218 per C; nel 2016-2024: 29 e 86.)
Spese 0,02% per lato, tasse di vendita; debito 6,75% l'anno su 360 giorni; parte ferma agli interessi (`stock/ricerca/contanti.py`). Conto 10.000 $. Prova: 2016-2024.

## Versioni (tre, tutte riportate)
* **V1, fissata**: regola B con quota f/2.
* V2: regola C con quota f/2.
* V3: 100% SPY sempre, più la quota f/2 a debito nei giorni della regola B.

Accanto, solo come informazione (fuori dalle versioni e dalla lettura): quota media usata nel tempo.

## Lettura scritta prima (decide solo V1)
Passa se valgono **tutte**:
1. guadagno composto più alto dello SPY con dividendi negli stessi giorni, e discesa più grande non peggiore;
2. le due probabilità almeno 0,80: (a) `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)` di `prova_001/esame.py`, voce `confronto_spy.probabilita_di_battere_lo_spy` (con Sharpe sopra lo SPY); (b) `esame(x - spy, sharpe_versioni=D, n_versioni=3)`, voce `esame.sconto.probabilita`. S e D: le tre versioni di questa prova;
3. segnale rimescolato: 100 giri (seme 241) con la serie delle quote giornaliere spostata in cerchio; il criterio 1 passa in al massimo 5;
4. **esame intero** con `giudizio.giudizio()`: al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## 2025-2026 e bocciatura
Si apre una volta sola, stesso codice, solo se V1 passa tutto e il revisore scrive PASS. Passa se rende più dello SPY con discesa non superiore. Fallisce se manca una condizione o se la quota usa anche una sola operazione non ancora chiusa al momento dell'ingresso (prova sul codice obbligatoria).

## Cosa si consegna
`RISULTATI.md`, `AMBIGUITA.md`, `varianti.csv`, codice, prova che la quota non guarda avanti.
