# Prova 22: dati che i prezzi non hanno, risultati (12 dicembre 2026)

## Riepilogo
* **Candidate: 0.** Esito secondo l'esame scritto prima: **non promettente** (108 varianti calcolate su 108, fallite 0).
* Sharpe netti: minimo -1.49, 25% -0.46, mediana -0.27, 75% -0.04, massimo 0.97 (RIACQUISTI||tenuta=63|quota=0.1|copertura=pari); positivi 24 su 108; positivi senza costi 68. Soglia dello sconto (N = 108, V di tutte): Sharpe annuo circa 0.98.
* Quota di azioni-giorno dell'universo con CIK e dati SEC: **95.4%**. Azioni con almeno un comunicato 2.02: 1106.
* Non ho giudicato la credibilità.

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_022/REGOLE.md` (commit e665a82, non modificate). Segnali con documenti pubblici SEC (date dei comunicati degli utili, EPS, bilanci, azioni, riacquisti) e vendite allo scoperto FINRA (2018-2024), sulle 500 azioni più scambiate del mese prima (Alpaca 2016-2024), come la prova 18: quota 10% o 20%, copertura «pari» o «spy», tenuta 21 e 63 giorni (FINRA 10 e 21), costi 0,02% (primi 100) o 0,05%, tassa SEC 0,00206%, prestito 3%. Premio prima degli utili: 4 varianti, nessuna classifica. Scala di tempo: giorni di borsa, 252 l'anno. Esame: `prova_001/esame.py` più il conto delle prove di `prova_018/conto.py` con N = 108.

## Implementazione
* `scarica_sec.py` e `scarica_finra.py` (scaricamento con ripresa; EDGAR a 2 richieste al secondo, intestazione `ricerca-azioni/1.0`; dati in `stock/ricerca/dati/p22_sec/` e `p22_finra/`, ignorati da git), `segnali22.py` (i segnali, con il controllo a campione della data di deposito), `prova.py` (la prova, usa il motore della prova 18 senza toccarlo; la gamba SPY è una funzione in `prova.py` con la stessa contabilità), `scrivi.py` (questo rapporto), `test_prova22.py` (6 test: giorno di reazione, valore mai prima del deposito, scadenza, quarto trimestre, flussi, SUE).
* Commit di partenza: vedi `varianti.csv`; il codice della prova non è ancora committato. Seme 18 (parità spezzate), nessun'altra casualità.

## Varianti provate
* Totale **108** su 108, fallite 0. Elenco: `griglia.py` (16 EAR, 16 SUE, 24 bilanci, 16 riacquisti ed emissioni, 24 FINRA, 8 combinazione, 4 premio). Registro in sola aggiunta: `stock/ricerca/prova_022/varianti.csv`. Serie giornaliere: `risultati/serie_nette.csv.gz`.

## Risultati
Tutte le varianti ordinate per Sharpe netto (252 giorni l'anno; «prob. con sconto»: N = 108, V di tutti gli Sharpe).

| variante | inizio | giorni | giorni senza posizione | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | costo (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RIACQUISTI||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | 0.97 | 5.0% | -6% | 3.05 | 0.485 | 0.62 | nessuno | +0.05 | 1.28 | 0.66 |
| RIACQUISTI||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | 0.73 | 3.8% | -6% | 2.35 | 0.210 | 0.32 | nessuno | +0.05 | 1.06 | 0.70 |
| RIACQUISTI||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | 0.45 | 2.0% | -7% | 1.35 | 0.055 | 0.10 | 2017,2022,2024 | +0.08 | 0.78 | 0.63 |
| RIACQUISTI||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | 0.41 | 1.8% | -8% | 1.22 | 0.041 | 0.08 | 2022 | +0.04 | 0.76 | 0.65 |
| RIACQUISTI||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | 0.36 | 1.6% | -8% | 1.13 | 0.025 | 0.05 | 2018,2022 | +0.04 | 0.72 | 0.69 |
| RIACQUISTI||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.35 | 1.6% | -7% | 1.08 | 0.024 | 0.05 | 2017,2022,2024 | +0.08 | 0.68 | 0.65 |
| ACCANTONAMENTI||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | 0.23 | 1.6% | -20% | 0.72 | 0.010 | 0.02 | 2016,2017,2019,2022 | +0.07 | 0.45 | 0.69 |
| SUE|tipo=su_prezzo|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.23 | 1.2% | -14% | 0.67 | 0.014 | 0.03 | 2017,2018,2019,2020 | +0.09 | 0.52 | 0.68 |
| ACCANTONAMENTI||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.22 | 1.6% | -31% | 0.62 | 0.015 | 0.03 | 2016,2017,2019,2021,2022 | +0.17 | 0.39 | 0.65 |
| REDDITIVITA||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | 0.19 | 1.0% | -16% | 0.54 | 0.014 | 0.03 | 2016,2017,2022,2023 | -0.03 | 0.44 | 0.64 |
| ACCANTONAMENTI||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | 0.17 | 1.2% | -30% | 0.48 | 0.012 | 0.03 | 2016,2017,2019,2021,2022,2024 | +0.16 | 0.34 | 0.63 |
| RIACQUISTI||tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | 0.17 | 0.7% | -11% | 0.49 | 0.009 | 0.02 | 2018,2019,2024 | +0.06 | 0.51 | 0.63 |
| ACCANTONAMENTI||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | 0.17 | 1.0% | -18% | 0.52 | 0.006 | 0.01 | 2016,2017,2019,2021,2022 | +0.07 | 0.37 | 0.65 |
| REDDITIVITA||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | 0.16 | 1.1% | -31% | 0.45 | 0.012 | 0.03 | 2016,2020,2022 | -0.07 | 0.32 | 0.65 |
| RIACQUISTI||tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | 0.14 | 0.5% | -12% | 0.43 | 0.005 | 0.01 | 2018,2019,2024 | +0.07 | 0.48 | 0.64 |
| AZIONI_12M||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | 0.13 | 0.7% | -26% | 0.34 | 0.012 | 0.02 | 2018,2020,2023 | -0.09 | 0.33 | 0.66 |
| ACCANTONAMENTI||tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | 0.11 | 0.5% | -20% | 0.32 | 0.005 | 0.01 | 2017,2019,2021,2022,2024 | +0.13 | 0.35 | 0.64 |
| ACCANTONAMENTI||tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | 0.09 | 0.4% | -20% | 0.27 | 0.006 | 0.01 | 2017,2019,2021,2022,2024 | +0.12 | 0.33 | 0.63 |
| ACCANTONAMENTI||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | 0.09 | 0.4% | -13% | 0.31 | 0.002 | 0.01 | 2016,2019,2021,2022,2024 | +0.05 | 0.38 | 0.68 |
| ACCANTONAMENTI||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | 0.08 | 0.3% | -13% | 0.28 | 0.002 | 0.00 | 2016,2017,2019,2021,2022,2024 | +0.06 | 0.36 | 0.65 |
| CRESCITA_ATTIVO||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.07 | 0.2% | -17% | 0.17 | 0.009 | 0.02 | 2017,2018,2019,2023,2024 | +0.03 | 0.35 | 0.65 |
| SUE|tipo=su_prezzo|tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | 0.04 | 0.1% | -14% | 0.12 | 0.004 | 0.01 | 2017,2018,2019,2020,2024 | +0.08 | 0.34 | 0.66 |
| CRESCITA_ATTIVO||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | 0.02 | -0.1% | -16% | 0.05 | 0.007 | 0.02 | 2017,2018,2019,2023,2024 | +0.02 | 0.30 | 0.64 |
| CRESCITA_ATTIVO||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | 0.00 | -0.4% | -35% | 0.01 | 0.003 | 0.01 | 2017,2018,2019,2020,2023,2024 | -0.14 | 0.20 | 0.70 |
| REDDITIVITA||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.01 | -0.6% | -35% | -0.02 | 0.004 | 0.01 | 2016,2017,2020,2022 | -0.07 | 0.16 | 0.68 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | -0.03 | -0.3% | -15% | -0.11 | 0.001 | 0.00 | 2016,2018,2019,2020 | -0.02 | 0.29 | 0.71 |
| SUE|tipo=su_prezzo|tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.04 | -0.5% | -24% | -0.11 | 0.001 | 0.00 | 2016,2017,2018,2019,2020 | -0.03 | 0.22 | 0.74 |
| AZIONI_12M||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.05 | -0.6% | -27% | -0.13 | 0.002 | 0.01 | 2017,2018,2019,2020,2023 | -0.08 | 0.18 | 0.65 |
| AZIONI_12M||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | -0.05 | -0.4% | -14% | -0.16 | 0.001 | 0.00 | 2018,2020,2023,2024 | +0.03 | 0.28 | 0.63 |
| CRESCITA_ATTIVO||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | -0.06 | -0.9% | -35% | -0.17 | 0.002 | 0.01 | 2017,2018,2019,2020,2023,2024 | -0.13 | 0.13 | 0.66 |
| REDDITIVITA||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.06 | -0.6% | -19% | -0.17 | 0.002 | 0.00 | 2016,2017,2019,2020,2022,2023 | -0.03 | 0.20 | 0.68 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.08 | -0.4% | -14% | -0.26 | 0.000 | 0.00 | 2016,2019,2020 | -0.01 | 0.33 | 0.68 |
| AZIONI_12M||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.10 | -1.2% | -32% | -0.25 | 0.002 | 0.00 | 2018,2020,2023 | -0.08 | 0.11 | 0.70 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.11 | -0.9% | -19% | -0.36 | 0.000 | 0.00 | 2016,2019,2020,2024 | -0.04 | 0.21 | 0.76 |
| SUE|tipo=su_prezzo|tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.13 | -0.8% | -20% | -0.40 | 0.000 | 0.00 | 2016,2018,2019,2020,2023 | -0.02 | 0.20 | 0.72 |
| SUE|tipo=su_prezzo|tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.13 | -0.7% | -12% | -0.40 | 0.000 | 0.00 | 2016,2018,2019,2020 | +0.07 | 0.24 | 0.67 |
| AZIONI_12M||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | -0.15 | -0.8% | -15% | -0.44 | 0.000 | 0.00 | 2018,2020,2023,2024 | +0.04 | 0.19 | 0.65 |
| REDDITIVITA||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | -0.15 | -1.3% | -23% | -0.45 | 0.000 | 0.00 | 2016,2019,2022,2024 | +0.07 | 0.08 | 0.64 |
| SUE|tipo=stagionale|tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.15 | -0.9% | -19% | -0.48 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023 | -0.01 | 0.20 | 0.73 |
| REDDITIVITA||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | -0.15 | -1.3% | -23% | -0.46 | 0.000 | 0.00 | 2016,2019,2021,2022,2024 | +0.06 | 0.08 | 0.63 |
| EAR|finestra=3|tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | -0.18 | -1.5% | -31% | -0.51 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2024 | +0.13 | 0.06 | 0.67 |
| SUE|tipo=stagionale|tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.19 | -1.1% | -18% | -0.57 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023 | -0.00 | 0.15 | 0.67 |
| AZIONI_12M||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.19 | -1.7% | -29% | -0.54 | 0.000 | 0.00 | 2017,2018,2020,2023,2024 | -0.07 | 0.04 | 0.69 |
| SUE|tipo=stagionale|tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | -0.20 | -1.5% | -22% | -0.58 | 0.000 | 0.00 | 2016,2017,2019,2020,2022 | -0.01 | 0.07 | 0.70 |
| SUE|tipo=su_prezzo|tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | -0.21 | -1.7% | -26% | -0.64 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021 | -0.02 | 0.03 | 0.67 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.21 | -1.0% | -19% | -0.64 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022 | -0.02 | 0.22 | 0.74 |
| SUE|tipo=su_prezzo|tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.22 | -1.3% | -21% | -0.67 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2023 | -0.01 | 0.09 | 0.64 |
| SUE|tipo=su_prezzo|tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.23 | -1.1% | -15% | -0.64 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021 | +0.06 | 0.16 | 0.65 |
| EAR|finestra=1|tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | -0.23 | -1.9% | -36% | -0.66 | 0.000 | 0.00 | 2019,2021,2022,2024 | +0.13 | -0.00 | 0.67 |
| CORTO_SU_AZIONI||tenuta=21|quota=0.2|copertura=pari | 2018-02-13 | 1732 | 0 | -0.24 | -2.9% | -37% | -0.60 | 0.001 | 0.00 | 2018,2019,2020,2021,2023 | -0.19 | -0.06 | 0.72 |
| SUE|tipo=stagionale|tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.25 | -1.9% | -21% | -0.78 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022 | -0.02 | 0.03 | 0.75 |
| CORTO_SU_AZIONI||tenuta=21|quota=0.1|copertura=pari | 2018-02-13 | 1732 | 0 | -0.26 | -4.5% | -48% | -0.63 | 0.001 | 0.01 | 2018,2019,2020,2021,2023 | -0.27 | -0.13 | 0.74 |
| EAR|finestra=3|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | -0.26 | -2.1% | -33% | -0.78 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2024 | +0.13 | -0.02 | 0.70 |
| REDDITIVITA||tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.27 | -1.6% | -21% | -0.80 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023,2024 | +0.05 | 0.02 | 0.63 |
| CRESCITA_ATTIVO||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.27 | -2.2% | -33% | -0.78 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | -0.11 | -0.03 | 0.69 |
| CORTO_SU_AZIONI||tenuta=10|quota=0.1|copertura=pari | 2018-01-29 | 1743 | 0 | -0.28 | -4.9% | -47% | -0.70 | 0.001 | 0.01 | 2018,2019,2020,2021,2023 | -0.27 | -0.14 | 0.78 |
| CRESCITA_ATTIVO||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.28 | -2.2% | -33% | -0.79 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | -0.11 | -0.05 | 0.65 |
| EAR|finestra=1|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | -0.29 | -2.4% | -36% | -0.85 | 0.000 | 0.00 | 2016,2019,2021,2022,2024 | +0.13 | -0.05 | 0.70 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | -0.30 | -1.2% | -15% | -0.85 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | +0.05 | 0.12 | 0.66 |
| AZIONI_12M||tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.31 | -1.4% | -17% | -0.88 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | +0.02 | 0.06 | 0.63 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | -0.31 | -1.3% | -14% | -0.94 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | +0.04 | 0.11 | 0.68 |
| CORTO_SU_AZIONI||tenuta=10|quota=0.2|copertura=pari | 2018-01-29 | 1743 | 0 | -0.31 | -3.6% | -38% | -0.78 | 0.001 | 0.00 | 2018,2019,2020,2021,2023 | -0.19 | -0.12 | 0.76 |
| GIORNI_COPERTURA||tenuta=21|quota=0.2|copertura=pari | 2018-02-13 | 1732 | 0 | -0.32 | -1.7% | -16% | -0.94 | 0.000 | 0.00 | 2018,2019,2020,2021,2023 | +0.05 | 0.08 | 0.80 |
| SUE|tipo=stagionale|tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.32 | -1.0% | -10% | -0.99 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | +0.03 | 0.22 | 0.67 |
| AZIONI_12M||tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.33 | -1.5% | -17% | -0.96 | 0.000 | 0.00 | 2018,2019,2020,2023,2024 | +0.03 | 0.04 | 0.64 |
| GIORNI_COPERTURA||tenuta=10|quota=0.2|copertura=pari | 2018-01-29 | 1743 | 0 | -0.33 | -1.8% | -16% | -0.97 | 0.000 | 0.00 | 2018,2019,2020,2023 | +0.05 | 0.12 | 0.94 |
| CRESCITA_ATTIVO||tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.34 | -1.5% | -16% | -0.89 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2023,2024 | +0.01 | 0.04 | 0.63 |
| CRESCITA_ATTIVO||tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.34 | -1.5% | -17% | -0.92 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | +0.01 | 0.04 | 0.64 |
| EAR|finestra=1|tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | -0.35 | -2.0% | -22% | -1.07 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2023 | +0.01 | -0.04 | 0.68 |
| PREMIO|W=3|contro=spy | 2016-04-08 | 2198 | 919 | -0.36 | -2.8% | -29% | -1.02 | 0.000 | 0.00 | 2016,2017,2018,2021,2022 | +0.05 | 0.11 | 1.36 |
| SUE|tipo=stagionale|tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | -0.36 | -1.4% | -15% | -1.06 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2024 | +0.03 | 0.10 | 0.66 |
| EAR|finestra=3|tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | -0.37 | -2.3% | -23% | -1.13 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2023 | -0.01 | -0.08 | 0.68 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.37 | -1.3% | -15% | -1.06 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | +0.04 | 0.13 | 0.65 |
| EAR|finestra=3|tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.39 | -2.0% | -25% | -1.08 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.09 | -0.04 | 0.67 |
| REDDITIVITA||tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.39 | -2.3% | -21% | -1.17 | 0.000 | 0.00 | 2016,2017,2019,2021,2022,2023,2024 | +0.06 | -0.10 | 0.64 |
| PREMIO|W=5|contro=spy | 2016-04-06 | 2200 | 570 | -0.39 | -3.1% | -33% | -1.18 | 0.000 | 0.00 | 2016,2017,2018,2021,2022 | +0.07 | 0.07 | 1.37 |
| SUE|tipo=stagionale|tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.40 | -1.2% | -12% | -1.18 | 0.000 | 0.00 | 2016,2018,2019,2020,2022,2023,2024 | +0.03 | 0.16 | 0.65 |
| SUE|tipo=stagionale|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | -0.41 | -1.6% | -15% | -1.29 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.03 | 0.05 | 0.67 |
| COMBI|parti=EAR3+SUE_stagionale+ACCANTONAMENTI+AZIONI_12M|tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.43 | -1.4% | -15% | -1.28 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023,2024 | +0.04 | 0.09 | 0.67 |
| EAR|finestra=1|tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | -0.43 | -2.2% | -26% | -1.21 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | +0.09 | -0.09 | 0.67 |
| GIORNI_COPERTURA||tenuta=21|quota=0.2|copertura=spy | 2018-02-13 | 1732 | 0 | -0.46 | -2.8% | -26% | -1.16 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.08 | -0.15 | 0.71 |
| GIORNI_COPERTURA||tenuta=10|quota=0.2|copertura=spy | 2018-01-29 | 1743 | 0 | -0.46 | -2.9% | -25% | -1.19 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.08 | -0.13 | 0.78 |
| EAR|finestra=3|tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.47 | -2.4% | -27% | -1.39 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2024 | +0.09 | -0.12 | 0.69 |
| PREMIO|W=5|contro=altre | 2016-04-06 | 2200 | 570 | -0.47 | -3.2% | -32% | -1.41 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022 | +0.03 | 0.15 | 1.62 |
| PREMIO|W=3|contro=altre | 2016-04-08 | 2198 | 919 | -0.48 | -3.3% | -33% | -1.38 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022 | +0.03 | 0.14 | 1.64 |
| GIORNI_COPERTURA||tenuta=21|quota=0.1|copertura=pari | 2018-02-13 | 1732 | 0 | -0.50 | -3.8% | -27% | -1.46 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2024 | +0.07 | -0.21 | 0.83 |
| EAR|finestra=1|tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.51 | -3.2% | -35% | -1.45 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2023 | -0.01 | -0.18 | 0.78 |
| GIORNI_COPERTURA||tenuta=10|quota=0.1|copertura=pari | 2018-01-29 | 1743 | 0 | -0.51 | -4.1% | -29% | -1.47 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2024 | +0.07 | -0.18 | 0.99 |
| EAR|finestra=1|tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | -0.52 | -2.7% | -27% | -1.49 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2024 | +0.09 | -0.17 | 0.69 |
| EAR|finestra=3|tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | -0.54 | -3.7% | -34% | -1.62 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023 | -0.02 | -0.24 | 0.78 |
| CORTO_SU_AZIONI||tenuta=10|quota=0.1|copertura=spy | 2018-01-29 | 1743 | 0 | -0.56 | -1.9% | -13% | -1.75 | 0.000 | 0.00 | 2019,2020,2021,2023,2024 | -0.07 | -0.04 | 0.68 |
| GIORNI_COPERTURA||tenuta=10|quota=0.1|copertura=spy | 2018-01-29 | 1743 | 0 | -0.57 | -4.9% | -38% | -1.44 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.09 | -0.32 | 0.81 |
| GIORNI_COPERTURA||tenuta=21|quota=0.1|copertura=spy | 2018-02-13 | 1732 | 0 | -0.57 | -4.7% | -39% | -1.44 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.09 | -0.34 | 0.72 |
| CORTO_SU_AZIONI||tenuta=21|quota=0.1|copertura=spy | 2018-02-13 | 1732 | 0 | -0.61 | -2.0% | -14% | -1.85 | 0.000 | 0.00 | 2018,2019,2020,2021,2023,2024 | -0.07 | -0.10 | 0.66 |
| EAR|finestra=3|tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.67 | -2.6% | -21% | -2.18 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2023,2024 | +0.00 | -0.24 | 0.65 |
| EAR|finestra=3|tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.68 | -2.9% | -24% | -2.18 | 0.000 | 0.00 | 2016,2017,2019,2020,2021,2022,2023 | -0.01 | -0.23 | 0.76 |
| CORTO_VARIAZIONE||tenuta=21|quota=0.1|copertura=pari | 2018-02-13 | 1732 | 0 | -0.68 | -2.6% | -19% | -1.87 | 0.000 | 0.00 | 2019,2020,2021,2022,2023,2024 | -0.02 | -0.11 | 0.89 |
| EAR|finestra=1|tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | -0.70 | -2.4% | -19% | -2.15 | 0.000 | 0.00 | 2016,2019,2020,2022,2023,2024 | +0.00 | -0.22 | 0.65 |
| CORTO_SU_AZIONI||tenuta=10|quota=0.2|copertura=spy | 2018-01-29 | 1743 | 0 | -0.81 | -2.3% | -16% | -2.44 | 0.000 | 0.00 | 2018,2019,2020,2021,2023,2024 | -0.04 | -0.22 | 0.67 |
| EAR|finestra=1|tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | -0.81 | -3.1% | -25% | -2.46 | 0.000 | 0.00 | 2016,2019,2020,2021,2022,2023 | -0.01 | -0.31 | 0.75 |
| CORTO_SU_AZIONI||tenuta=21|quota=0.2|copertura=spy | 2018-02-13 | 1732 | 0 | -0.82 | -2.4% | -16% | -2.47 | 0.000 | 0.00 | 2018,2019,2020,2021,2023,2024 | -0.04 | -0.25 | 0.65 |
| CORTO_VARIAZIONE||tenuta=10|quota=0.1|copertura=pari | 2018-01-29 | 1743 | 0 | -0.97 | -4.4% | -28% | -2.64 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2023,2024 | -0.03 | -0.24 | 1.32 |
| CORTO_VARIAZIONE||tenuta=21|quota=0.2|copertura=pari | 2018-02-13 | 1732 | 0 | -0.99 | -2.9% | -19% | -2.84 | 0.000 | 0.00 | 2018,2019,2020,2021,2023,2024 | -0.02 | -0.30 | 0.80 |
| CORTO_VARIAZIONE||tenuta=10|quota=0.1|copertura=spy | 2018-01-29 | 1743 | 0 | -1.02 | -4.3% | -27% | -2.78 | 0.000 | 0.00 | 2018,2019,2021,2023,2024 | +0.02 | -0.43 | 0.99 |
| CORTO_VARIAZIONE||tenuta=21|quota=0.2|copertura=spy | 2018-02-13 | 1732 | 0 | -1.03 | -3.6% | -23% | -2.66 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.02 | -0.47 | 0.78 |
| CORTO_VARIAZIONE||tenuta=21|quota=0.1|copertura=spy | 2018-02-13 | 1732 | 0 | -1.05 | -4.1% | -26% | -2.71 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.02 | -0.54 | 0.80 |
| CORTO_VARIAZIONE||tenuta=10|quota=0.2|copertura=spy | 2018-01-29 | 1743 | 0 | -1.24 | -4.5% | -28% | -3.39 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2023,2024 | +0.02 | -0.60 | 0.95 |
| CORTO_VARIAZIONE||tenuta=10|quota=0.2|copertura=pari | 2018-01-29 | 1743 | 0 | -1.49 | -5.1% | -31% | -3.94 | 0.000 | 0.00 | 2018,2019,2020,2021,2023,2024 | -0.02 | -0.61 | 1.23 |

### Per segnale (media e massimo degli Sharpe netti delle sue varianti)
| segnale | varianti | media | massimo | minimo |
|---|---|---|---|---|
| ACCANTONAMENTI | 8 | 0.15 | 0.23 | 0.08 |
| AZIONI_12M | 8 | -0.13 | 0.13 | -0.33 |
| COMBI | 8 | -0.23 | -0.03 | -0.43 |
| CORTO_SU_AZIONI | 8 | -0.48 | -0.24 | -0.82 |
| CORTO_VARIAZIONE | 8 | -1.06 | -0.68 | -1.49 |
| CRESCITA_ATTIVO | 8 | -0.15 | 0.07 | -0.34 |
| EAR | 16 | -0.46 | -0.18 | -0.81 |
| GIORNI_COPERTURA | 8 | -0.46 | -0.32 | -0.57 |
| PREMIO | 4 | -0.43 | -0.36 | -0.48 |
| REDDITIVITA | 8 | -0.08 | 0.19 | -0.39 |
| RIACQUISTI | 8 | 0.44 | 0.97 | 0.14 |
| SUE | 16 | -0.19 | 0.23 | -0.41 |

### Le prime 10 per Sharpe netto
| variante | inizio | giorni | giorni senza posizione | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | costo (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RIACQUISTI||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | 0.97 | 5.0% | -6% | 3.05 | 0.485 | 0.62 | nessuno | +0.05 | 1.28 | 0.66 |
| RIACQUISTI||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | 0.73 | 3.8% | -6% | 2.35 | 0.210 | 0.32 | nessuno | +0.05 | 1.06 | 0.70 |
| RIACQUISTI||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | 0.45 | 2.0% | -7% | 1.35 | 0.055 | 0.10 | 2017,2022,2024 | +0.08 | 0.78 | 0.63 |
| RIACQUISTI||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | 0.41 | 1.8% | -8% | 1.22 | 0.041 | 0.08 | 2022 | +0.04 | 0.76 | 0.65 |
| RIACQUISTI||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | 0.36 | 1.6% | -8% | 1.13 | 0.025 | 0.05 | 2018,2022 | +0.04 | 0.72 | 0.69 |
| RIACQUISTI||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.35 | 1.6% | -7% | 1.08 | 0.024 | 0.05 | 2017,2022,2024 | +0.08 | 0.68 | 0.65 |
| ACCANTONAMENTI||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | 0.23 | 1.6% | -20% | 0.72 | 0.010 | 0.02 | 2016,2017,2019,2022 | +0.07 | 0.45 | 0.69 |
| SUE|tipo=su_prezzo|tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.23 | 1.2% | -14% | 0.67 | 0.014 | 0.03 | 2017,2018,2019,2020 | +0.09 | 0.52 | 0.68 |
| ACCANTONAMENTI||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.22 | 1.6% | -31% | 0.62 | 0.015 | 0.03 | 2016,2017,2019,2021,2022 | +0.17 | 0.39 | 0.65 |
| REDDITIVITA||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | 0.19 | 1.0% | -16% | 0.54 | 0.014 | 0.03 | 2016,2017,2022,2023 | -0.03 | 0.44 | 0.64 |

Conto accanto, non ufficiale: miglior probabilità con sconto N = 108: 0.485; con le famiglie (12 gruppi per correlazione, V simmetrica su 12): 0.877.

### Candidate
Nessuna.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe netto: **RIACQUISTI||tenuta=63|quota=0.1|copertura=pari**: Sharpe 0.97, rendimento annuo composto 5.0%, discesa più grande -6%, t robusto 3.05, anni non positivi [], beta +0.05, costo 0.66 punti base al giorno, Sharpe senza costi 1.28. Le vicine (stesso segnale, altri parametri):

| variante | inizio | giorni | giorni senza posizione | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | costo (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RIACQUISTI||tenuta=63|quota=0.1|copertura=pari | 2016-07-05 | 2138 | 0 | 0.97 | 5.0% | -6% | 3.05 | 0.485 | 0.62 | nessuno | +0.05 | 1.28 | 0.66 |
| RIACQUISTI||tenuta=21|quota=0.1|copertura=pari | 2016-05-04 | 2180 | 0 | 0.73 | 3.8% | -6% | 2.35 | 0.210 | 0.32 | nessuno | +0.05 | 1.06 | 0.70 |
| RIACQUISTI||tenuta=63|quota=0.1|copertura=spy | 2016-07-05 | 2138 | 0 | 0.45 | 2.0% | -7% | 1.35 | 0.055 | 0.10 | 2017,2022,2024 | +0.08 | 0.78 | 0.63 |
| RIACQUISTI||tenuta=63|quota=0.2|copertura=pari | 2016-07-05 | 2138 | 0 | 0.41 | 1.8% | -8% | 1.22 | 0.041 | 0.08 | 2022 | +0.04 | 0.76 | 0.65 |
| RIACQUISTI||tenuta=21|quota=0.2|copertura=pari | 2016-05-04 | 2180 | 0 | 0.36 | 1.6% | -8% | 1.13 | 0.025 | 0.05 | 2018,2022 | +0.04 | 0.72 | 0.69 |
| RIACQUISTI||tenuta=21|quota=0.1|copertura=spy | 2016-05-04 | 2180 | 0 | 0.35 | 1.6% | -7% | 1.08 | 0.024 | 0.05 | 2017,2022,2024 | +0.08 | 0.68 | 0.65 |
| RIACQUISTI||tenuta=63|quota=0.2|copertura=spy | 2016-07-05 | 2138 | 0 | 0.17 | 0.7% | -11% | 0.49 | 0.009 | 0.02 | 2018,2019,2024 | +0.06 | 0.51 | 0.63 |
| RIACQUISTI||tenuta=21|quota=0.2|copertura=spy | 2016-05-04 | 2180 | 0 | 0.14 | 0.5% | -12% | 0.43 | 0.005 | 0.01 | 2018,2019,2024 | +0.07 | 0.48 | 0.64 |

## Copertura dei dati
* quota di azioni-giorno ammesse con EAR|1: 83.2%
* quota di azioni-giorno ammesse con EAR|3: 83.2%
* quota di azioni-giorno ammesse con SUE|stagionale: 76.6%
* quota di azioni-giorno ammesse con SUE|su_prezzo: 80.8%
* quota di azioni-giorno ammesse con ACCANTONAMENTI: 66.3%
* quota di azioni-giorno ammesse con CRESCITA_ATTIVO: 83.5%
* quota di azioni-giorno ammesse con REDDITIVITA: 33.9%
* quota di azioni-giorno ammesse con AZIONI_12M: 74.9%
* quota di azioni-giorno ammesse con AZIONI: 76.3%
* quota di azioni-giorno ammesse con RIACQUISTI: 53.4%
* quota di azioni-giorno ammesse con FINRA|GIORNI_COPERTURA: 76.8%
* quota di azioni-giorno ammesse con FINRA|CORTO_SU_AZIONI: 59.5%
* quota di azioni-giorno ammesse con FINRA|CORTO_VARIAZIONE: 76.8%
* quota di azioni-giorno ammesse con COMBI: 77.8%
* Comunicati con voce 2.02 per azione e anno (media sulle azioni con dati SEC): {'2016': 2.7215384615384615, '2017': 2.796153846153846, '2018': 2.896153846153846, '2019': 3.0, '2020': 3.226923076923077, '2021': 3.3223076923076924, '2022': 3.433076923076923, '2023': 3.4846153846153847, '2024': 3.5492307692307694}
* Quota di titoli FINRA abbinati: 76,8% delle azioni-giorno ammesse (59,5% con le azioni in circolazione).
* Giorni senza posizione: nella tabella (colonna «giorni senza posizione»).

## Anomalie e possibili errori di motore o dati
* **Prima esecuzione sostituita.** La prima esecuzione intera (righe 2-109 di `varianti.csv`, ora 11:3x UTC) ha avuto 8 varianti FALLITE (EAR finestra 1): 4 comunicati su 43.915 hanno la data di deposito più tarda del giorno di reazione calcolato dall'ora di accettazione (il controllo «mai prima del deposito» si è fermato, come doveva). Correzione: giorno di reazione = il più tardo fra i due (prudente). Seconda esecuzione intera dichiarata (righe con nota «RIPETIZIONE», ultime 108): sono queste i risultati. Il registro conserva anche le righe della prima.
* **Comunicati 2.02 per azione e anno**: da 2,7 (2016) a 3,5 (2024), sotto i 4 attesi: per le azioni quotate oggi il registro EDGAR ha buchi o i comunicati usano altre voci (limite dei dati; non corretto). 1.106 azioni su 1.300 con CIK hanno almeno un comunicato 2.02.
* **Prezzi aggiustati contro dati non aggiustati.** I prezzi del pannello sono aggiustati per divisioni e dividendi (Alpaca «all»), mentre azioni in circolazione, EPS e riacquisti sono quelli del giorno del deposito. Per `SUE su prezzo`, `RIACQUISTI` (azioni × prezzo) e per le divisioni di azioni avvenute dopo il deposito la capitalizzazione è sbagliata (di solito troppo bassa). Non ho prezzi non aggiustati nei dati comuni: limite non risolto, e va letto sul risultato di RIACQUISTI (la variante migliore) e di `SUE su prezzo`.
* **Società con più classi di azioni**: `companyfacts` non porta i valori per classe (con dimensione); è rimasto un solo valore per data. Non ho potuto prendere «il più grande», come scritto in VERIFICA.md punto 8: scelta di fatto, non verificabile.
* **Abbinamento FINRA**: quota di azioni-giorno ammesse con un valore FINRA 76,8% (giorni di copertura e variazione; uguali perché dallo stesso file); con le azioni in circolazione (corto su azioni) 59,5%. Simboli cambiati non agganciati.
* **Il copertura SPY ha costi veri.** La gamba corta su SPY paga 0,01% per lato, tassa SEC e prestito 3% (scelta prudente, VERIFICA.md; la regola del prestito dice solo «lato corto pari»).
* **Premio prima degli utili**: serve almeno 10 titoli con data attesa (scelta mia, regola muta): 919 giorni senza posizione con W = 3 e 570 con W = 5 (rendimento zero in quei giorni). Tutte e 4 negative.
* Motore: nessun errore trovato (motore della prova 18, non toccato; la gamba SPY è codice nuovo in `prova.py`, senza un secondo motore indipendente per confronto).

## Varianti non previste che proporrei (non eseguite)
* RIACQUISTI con la capitalizzazione calcolata con prezzi non aggiustati (serve un dato che oggi non c'è) e con i riacquisti in percentuale del flusso di cassa invece della capitalizzazione.
* RIACQUISTI con tenuta 126 giorni e quota 5%: la variante migliore migliora con la tenuta lunga (21 → 63) e con la quota stretta.
* RIACQUISTI più «azioni nette» (riacquisti meno emissioni, dalla variazione delle azioni) come segnale unico: i due insieme.
* Giorni di reazione anche da 8-K con voce 2.02 mancanti: ricostruzione dalle uscite del 10-Q.

## Domande aperte
1. Il segnale RIACQUISTI (pari, 10%, tenuta 63) ha Sharpe 0.97, t robusto 3.05, nessun anno negativo, ma probabilità con lo sconto N = 108 solo 0.49 e di battere lo SPY 0.62. Con il conto a famiglie (non ufficiale, 12 gruppi) la miglior probabilità è 0.877 (RIACQUISTI||tenuta=63|quota=0.1|copertura=pari). Per le regole non è candidata. Va riprovata con una prova nuova (regole scritte prima, N più piccolo) o lasciata?
2. I prezzi non aggiustati per la capitalizzazione: si possono scaricare (Alpaca «raw»)? Cambierebbe il segnale RIACQUISTI.
3. Per l'indirizzo SEC condiviso: il limite scatta spesso; per eventuali riprese serve la stessa cautela (2 richieste al secondo, pausa 60 secondi).

## Le letture delle regole che ho dovuto scegliere
Le 14 di `VERIFICA.md` (intestazione ed EDGAR a 2 richieste al secondo come da brief; segnale che entra alla chiusura del primo giorno di borsa dopo il deposito; direzione dei segnali; flussi trimestrali da progressivi; SUE; bilanci dall'ultimo 10-K; azioni e 12 mesi; FINRA dal 9° giorno di borsa; premio; combinazione; esame; controllo di data) più, scelte durante il calcolo:
* simboli con punto agganciati al CIK con il trattino (BRK.B → BRK-B): 6 simboli;
* giorno di reazione dall'ora di accettazione (UTC → New York) e, se la data di deposito è più tarda, la più tarda;
* REDDITIVITA = utile lordo / attivo di fine anno; ACCANTONAMENTI con attivo medio di fine anno e anno prima;
* AZIONI_12M: l'osservazione di 365 ± 45 giorni prima più vicina; RIACQUISTI: ultimi 4 trimestri consecutivi (distanza fra le fine 70-115 giorni); società senza il concetto = nessun segnale;
* PREMIO: tenuto dopo le chiusure da e-W a e (guadagna i giorni da e-W+1 a e+1); minimo 10 titoli; «altre» = azioni ammesse senza data attesa nella finestra;
* gamba SPY: costo 0,01%, tassa SEC e prestito 3%; con copertura `spy` si guadagna sul solo lato lungo del motore più la gamba SPY;
* FINRA: valore valido fino al file successivo (massimo 400 giorni); file cercati nei giorni feriali vicini al 15 e a fine mese (169 file, 29/12/2017 - 31/12/2024).
