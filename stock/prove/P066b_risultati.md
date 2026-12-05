# Prova 66b — il periodo chiuso: risultati

Calcolato da `python -m stock.prove.p066b` il 2026-12-05 14:23 UTC con le regole di `P066b_periodo_chiuso.md` (scritte prima di guardare i dati) e il programma della prova 66. IEF, TLT e SPY di Yahoo (chiusure rettificate, in memoria), DTB3 di FRED fino al 2026-09-30. Dal 2025-01-02 al 2026-09-30, il conto parte in contanti alla chiusura del 2024-12-31; 21 finestre. Giorni di IEF senza TLT (presi con la chiusura prima): 0; giorni di borsa dello SPY che mancano a IEF (nessuno negli ultimi 4 giorni di un mese): 0. Ogni rendimento «oltre i contanti» toglie i contanti anche dal primo giorno.

## L'esame (tutte e quattro le condizioni)

1. **Il segnale c'è ancora**: IEF nei 3 giorni, prima dei costi, oltre i contanti, **+0.088% al mese** (t 0.72, 12 mesi su 21 in guadagno); al giorno +2.91 punti base nei 3 giorni contro -1.47 negli altri giorni del mese → **sì**
2. **Il guadagno c'è**: la strategia oltre i contanti, composto, con i costi **+0.32%**, con i costi doppi **-1.13%** (senza costi +1.79%) → **no**
3. **Non un solo mese**: la finestra migliore è quella che finisce il 2025-03-31 (+0.869%); senza di lei, con i costi, oltre i contanti **-0.55%** → **no**
4. **Serve accanto a chi tiene le azioni**: correlazione giornaliera con lo SPY **0.03** (soglia 0,3); tre quarti di SPY e un quarto di questa parte, Sharpe oltre i contanti **0.81** contro **0.81** dello SPY da solo → **sì**

**Esito della prova 66b: non passa.**

Non passa: per le regole la prova 66 è bocciata definitivamente e il periodo chiuso della famiglia è usato. Come scritto prima («Cosa ci si aspetta»), l'esame boccia circa una volta su quattro anche con l'effetto intatto: il risultato si legge con le letture qui sotto, ma non si ritocca.

## Da leggere accanto (non cambiano l'esito)

* **La strategia**: con i costi +7.49% (Sharpe oltre i contanti 0.11, perdita massima -1.9%); lo SPY +32.7% (Sharpe oltre i contanti 0.81); i contanti +7.15%.
* **La finestra migliore** fa il 17% della somma delle finestre in guadagno; finestre in guadagno oltre i contanti, con i costi: 12 su 21.
* **TLT con la stessa regola**: nei 3 giorni -0.106% al mese oltre i contanti (t -0.42); con i costi, oltre i contanti, -3.73% (Sharpe -0.53).
* **Aprile 2025** (i dazi): la finestra 2025-04-25 → 2025-04-30: la strategia con i costi +0.758% oltre i contanti; IEF nei 3 giorni +0.845%, negli altri giorni del mese -0.141%; lo SPY nei 3 giorni +0.71%, nel mese -0.9%.

**Ogni finestra:**

| Finestra (T−3 → T) | La strategia con i costi, oltre i contanti | IEF nei 3 giorni oltre i contanti (prima dei costi) | IEF negli altri giorni del mese | Lo SPY nei 3 giorni | Lo SPY nel mese |
|---|---|---|---|---|---|
| 2025-01-28 → 2025-01-31 | -0.167% | -0.099% | +0.353% | -0.45% | +2.7% |
| 2025-02-25 → 2025-02-28 | +0.590% | +0.673% | +1.784% | -0.01% | -1.3% |
| 2025-03-26 → 2025-03-31 | +0.869% | +0.958% | -0.972% | -1.62% | -5.6% |
| 2025-04-25 → 2025-04-30 | +0.758% | +0.845% | -0.141% | +0.71% | -0.9% |
| 2025-05-27 → 2025-05-30 | +0.323% | +0.400% | -1.986% | -0.30% | +6.3% |
| 2025-06-25 → 2025-06-30 | +0.357% | +0.435% | +0.797% | +1.77% | +5.1% |
| 2025-07-28 → 2025-07-31 | +0.280% | +0.356% | -1.312% | -0.76% | +2.3% |
| 2025-08-26 → 2025-08-29 | +0.225% | +0.300% | +1.010% | -0.02% | +2.1% |
| 2025-09-25 → 2025-09-30 | +0.072% | +0.144% | +0.157% | +1.24% | +3.6% |
| 2025-10-28 → 2025-10-31 | -0.832% | -0.779% | +1.172% | -0.73% | +2.4% |
| 2025-11-24 → 2025-11-28 | +0.051% | +0.123% | +0.570% | +2.19% | +0.2% |
| 2025-12-26 → 2025-12-31 | -0.402% | -0.340% | -0.753% | -1.22% | +0.1% |
| 2026-01-27 → 2026-01-30 | -0.139% | -0.072% | -0.455% | -0.51% | +1.5% |
| 2026-02-24 → 2026-02-27 | +0.475% | +0.555% | +1.624% | -0.20% | -0.9% |
| 2026-03-26 → 2026-03-31 | +0.762% | +0.848% | -3.461% | +0.81% | -4.9% |
| 2026-04-27 → 2026-04-30 | -0.468% | -0.408% | -0.043% | +0.49% | +10.5% |
| 2026-05-26 → 2026-05-29 | +0.286% | +0.362% | -0.670% | +0.78% | +5.3% |
| 2026-06-25 → 2026-06-30 | -0.347% | -0.283% | +0.211% | +1.70% | -1.0% |
| 2026-07-28 → 2026-07-31 | -0.738% | -0.683% | -1.032% | +0.83% | +0.0% |
| 2026-08-26 → 2026-08-31 | -0.729% | -0.673% | +0.474% | +0.13% | +2.7% |
| 2026-09-25 → 2026-09-30 | -0.876% | -0.823% | -2.877% | -1.13% | -0.3% |

Nel conto: 1 prova (l'apertura del periodo chiuso), 159 in tutto.
