# Prova 258: periodo chiuso, aperto una volta (decisione del proprietario, 18 dicembre 2026)

Programma `research/programma7/duecentocinquantottesima_chiuso.py` (modo `chiuso`, lanciato una sola volta, senza modifiche dopo l'apertura `research/vault/aperture.json`). Le 8 regole sono quelle scelte sul 2021-2024 (`risultati_duecentocinquantottesima/regole_scelte_2021_2024.json`), fisse. Nessun giudizio.

* Giorni: dal lunedi 30 dicembre 2024 al **6 dicembre 2026** (giorno 20793), 707 giorni, 101 settimane intere. Il pannello giornaliero arriva al giorno 20800 (13 dicembre 2026); il 6 dicembre e l'ultimo giorno in cui ogni moneta in portafoglio con candele a 1 ora le ha per l'ultima ora (le monete senza candele orarie si trattano con il solo giorno, come nello sviluppo).
* Motore orario pieno con lo stop del conto vero, conto che parte vuoto il 30 dicembre 2024 (spese di apertura il primo giorno), strategia senza regola sugli stessi giorni. Il 2024 sono 2 giorni (30 e 31 dicembre); il 2026 arriva al 6 dicembre.

| serie e regola | composto (senza regola) | Sharpe (senza) | discesa orarie (senza) | 2025 (senza) | 2026 (senza) | scatti regola | stop conto vero (senza) | diff. settimane media, t efficaci |
|---|---|---|---|---|---|---|---|---|
| G1_ST (stop 7.75% presa 9.75%) | +3.469 (+3.472) | 2.29 (2.29) | -32.4% (-32.4%) | +163.5% (+163.7%) | +67.7% (+67.7%) | 1 | 0 (0) | -0.001 punti, -1.02 |
| G1_PK (picco A 8.0% R 4.75%) | +3.472 (+3.472) | 2.29 (2.29) | -32.4% (-32.4%) | +163.7% (+163.7%) | +67.7% (+67.7%) | 0 | 0 (0) | +0.000 punti, 0.00 |
| G11_ST (stop 6.25% presa 8.75%) | +2.720 (+3.350) | 1.95 (2.18) | -41.5% (-31.9%) | +163.7% (+163.7%) | +40.3% (+64.0%) | 3 | 1 (0) | -0.152 punti, -1.63 |
| G11_PK (picco A 8.0% R 4.00%) | +3.350 (+3.350) | 2.18 (2.18) | -31.9% (-31.9%) | +163.7% (+163.7%) | +64.0% (+64.0%) | 0 | 0 (0) | +0.000 punti, 0.00 |
| F5_ST (stop 7.25% presa 8.75%) | +2.518 (+2.460) | 1.85 (1.78) | -38.5% (-44.7%) | +96.0% (+95.8%) | +77.3% (+74.6%) | 4 | 1 (1) | +0.001 punti, 0.01 |
| F5_PK (picco A 8.0% R 0.50%) | +2.460 (+2.460) | 1.78 (1.78) | -44.7% (-44.7%) | +95.8% (+95.8%) | +74.6% (+74.6%) | 0 | 1 (1) | +0.000 punti, 0.00 |
| G1N_ST (stop 6.25% presa 8.00%) | +1.975 (+2.348) | 1.81 (1.99) | -37.4% (-34.8%) | +117.4% (+117.4%) | +35.4% (+52.3%) | 1 | 1 (0) | -0.113 punti, -1.26 |
| G1N_PK (picco A 8.0% R 4.75%) | +2.348 (+2.348) | 1.99 (1.99) | -34.8% (-34.8%) | +117.4% (+117.4%) | +52.3% (+52.3%) | 0 | 0 (0) | +0.000 punti, 0.00 |

Le serie dei giorni: `risultati_duecentocinquantottesima_chiuso/giorni_chiuso_<strategia>_<griglia>.csv.gz` (e `..._senza_regola`); numeri completi in `risultati_chiuso.json`. Righe nel registro delle varianti `research/trials/duecentocinquantottesima.csv` (id `<strategia>_<griglia>_chiuso`). Le regole PK non scattano mai nei 707 giorni (le serie coincidono con la senza regola, salvo F5 dove lo stop del conto vero e uguale).
