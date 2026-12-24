# Prova 163: interessi più una piccola quota di rischio (24/12/2026)
**Parte A.** Nel 2023-2024, con i tassi al 5%, i fondi di titoli di Stato brevi hanno il 100% di settimane e mesi in guadagno e l'84-87% di giorni sopra zero (il resto è arrotondamento al centesimo). Nessun fondo rispetta la regola scritta su tutto il
periodo (tassi quasi zero fino al 2021): la base è il conto a interessi. File `risultati/tabella_a.csv`.
**Parte B.** Fonti 13, 20, 50, 88, 96, 116, pesi solo sul passato (`risultati/tabella_b.csv`; la 13 qui è ancora con le barre, non con le aste ufficiali):

| Oscillazione voluta | 2017-2024: annuo | giorni buoni | mesi buoni | discesa | 2025-2026 (già visto): annuo | giorni | mesi |
|---|---|---|---|---|---|---|---|
| solo interessi | 2,2% | 100% | 100% | 0 | 4,0% | 100% | 100% |
| 0,25% | 2,6% | 75,6% | 92,7% | −0,3% | 4,3% | 84,8% | 100% |
| 1% | 3,9% | 64,2% | 88,5% | −1,2% | 5,3% | 65,4% | 100% |
| **2% (V0)** | **5,7%** | **60,8%** | **82,3%** | **−2,6%** | **6,6%** | **58,6%** | **79,2%** |
| 4% | 8,8% | 58,8% | 77,1% | −5,4% | 9,2% | 55,9% | 62,5% |
| 12% | 14,0% | 56,8% | 70,8% | −13,6% | 15,4% | 53,7% | 58,3% |
| SPY | 14,7% | 55,4% | 70,8% | −33,7% | 11,1% | 53,9% | 58,3% |

**Cosa abbiamo capito.** Regolarità e guadagno si scambiano lungo una riga sola: la sposta solo una fonte migliore (Sharpe più alto), non la leva né gli stop.
