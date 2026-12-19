# Prova 273 sul periodo chiuso (aperto una volta, apertura 19 dicembre 2026)

Programma: `duecentosettantatreesima_chiuso.py` (modo «chiuso»; correzione del solo limite dei giorni, regole 36dc4a1). Controllo sullo sviluppo rifatto prima: ×52,41 (a=3), ×11,84 (a=2), G1 uguale a base_G1 della 257 byte per byte. Un primo tentativo di «chiuso» si era fermato per un errore sul limite dei giorni, prima di ogni calcolo.
Ultimo giorno: 15 marzo 2026 (ultimo giorno con tutte le 24 candele a 1 ora per ogni moneta con peso G1; limite delle settimane intere non raggiunto prima). Giorni: 441 dal 30 dicembre 2024. Capitale riportato a 1 il 30 dicembre 2024. Risultati: `risultati_duecentosettantatreesima_chiuso/` (`risultati_chiuso.json`, `giorni_chiuso_*.csv.gz`).

| | a = 3 senza stop | a = 2 senza stop | G1 com'è |
|---|---|---|---|
| composto | +2,37 | +1,94 | +2,04 |
| Sharpe | 2,58 | 2,20 | 3,00 |
| discesa oraria | -17,9% | -24,8% | -13,7% |
| 2024 (2 giorni) | +1,2% | +1,5% | +1,2% |
| 2025 | +182,0% | +145,9% | +163,7% |
| 2026 (fino al 15 marzo) | +17,9% | +17,6% | +13,8% |
| prese al giorno (giorni attivi) | 1,04 (459 in totale) | 3,30 (1454) | 0 |
| differenza settimanale contro G1: media | +0,235% | +0,021% | |
| t con le settimane efficaci (circa 60 e 57) | 0,40 | 0,03 | |
| costo medio al giorno (punti) | 0,000335 | 0,000420 | 0,000296 |

Stop del conto vero nel periodo: 0 per tutte e tre.

Errore di stampa da dire: nel file `risultati_chiuso.json` e nella riga a schermo il campo «prese_al_giorno_sui_giorni_attivi» (5,69 per a=3, 15,22 per a=2) divide per i giorni del chiuso le prese contate da tutto il periodo dal 2021 (`n_uscite`). Il valore giusto è prese_totali (dal 30 dicembre 2024) diviso i 441 giorni, nella tabella sopra. Non ho rilanciato per non riaprire il periodo.

## Esteso (nota abb7d19): tutto il periodo, monete senza 24 candele trattate con il solo giorno
Opzione `esteso` di `duecentosettantatreesima_chiuso.py` (giorni dal 30 dicembre 2024 al limite delle settimane intere del pannello: **13 dicembre 2026**, 714 giorni, non il 6 dicembre; la regola scritta dava «stessi giorni della 258», il limite del codice dà il 13). Monete-giorno tenute 39.239, di cui 2.902 (7,4%) trattate con il solo giorno e senza uscita. Prese al giorno corrette (uscite dal 30 dicembre 2024 diviso giorni attivi).

| fino al 13 dic 2026 | a=3 | a=2 | G1 |
|---|---|---|---|
| composto | +1,99 | +1,33 | +3,23 |
| Sharpe | 1,53 | 1,19 | 2,19 |
| discesa oraria | -40,8% | -43,1% | -32,4% |
| 2025 | +182,0% | +145,9% | +163,7% |
| 2026 | +4,6% | -6,5% | +58,4% |
| prese al giorno | 1,04 | 3,06 | 0 |
| differenza settimanale: media, t | -0,30%, -0,73 | -0,54%, -1,16 | |

Fino al 6 dicembre 2026 (stesse serie tagliate, 707 giorni; la discesa è a fine giorno, non oraria): composto +2,16 / +1,47 / +3,47; Sharpe 1,61 / 1,26 / 2,29; discesa -39,1% / -41,5% / -30,0%; 2026 +10,8% / -1,1% / +67,7%.
Fino al 15 marzo 2026 (primo lancio): vedi tabella sopra (composto +2,37 / +1,94 / +2,04).
