# Prova 28: la griglia fra paesi e classi — risultati (12 dicembre 2026)

Periodo di sviluppo: 18 marzo 1996 - 31 dicembre 2024 (il periodo chiuso dal 1° gennaio 2025 non è stato toccato). Non è un giudizio di credibilità: quello spetta a backtest-auditor.

### Riepilogo
* **Nessuna delle 102 varianti è candidata** (con il conto ufficiale e con gli altri tre modi di contare lo sconto: 0, 0, 0, 0). Anche con i soli ultimi 9 anni: 0 candidate.
* Esame scritto prima: **non promettente**. Nessuna variante ha ogni anno positivo (il minimo è 3 anni negativi); nessuna passa la probabilità con sconto da 0,80 (la più alta è 0,68).
* Migliore per Sharpe: inverso della volatilità su SPY, TLT e GLD a 63 giorni (Sharpe 0,98, rendimento composto annuo 8,7%, discesa più grande −22,4%, t robusto 4,3, beta 0,19; 4 anni negativi: 2013, 2015, 2018, 2022; probabilità con sconto 0,68; batte lo SPY con probabilità 0,95 per Sharpe, ma rende il 2,9% l'anno in meno dello SPY). Parte dal 2005 (GLD).
* Le famiglie: G (miscele con obbligazioni e oro), B (tendenza nel tempo su SPY) e K (volatilità gestita) hanno Sharpe positivi (0,4-1,0) ma sono **sotto o vicino allo SPY come rendimento**; A, C, D, H, I «pari» (long-short fra paesi) hanno Sharpe fra −0,5 e 0; la famiglia F (notte americana) perde con Sharpe da −2,3 a +0,5: i costi (1,5-10,8 punti base al giorno) uccidono tutto, e la parte senza costi è positiva solo in alcune celle.
* Sulla lunghezza: sulle 102 varianti, 13 hanno il t robusto da 3 e 48 la probabilità da 0,80 **senza** sconto; con lo sconto 0. Sui 9 anni (2016-2024) 2 hanno il t robusto da 3 e nessuna ha ogni anno positivo.

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `stock/ricerca/prova_028/REGOLE.md` (commit 4b6f6bf), griglia `stock/ricerca/prova_028/griglia.py` (102 varianti, 10 famiglie: A tendenza fra paesi 16, B tendenza nel tempo 16, C rimbalzo 8, D bassa volatilità 12, E stagione 6, F notte americana 24, G miscele 10, H perdenti a 3 e 5 anni 4, I vicino al massimo 4, K volatilità gestita 2). Citazioni: «Segnale con i dati fino alla chiusura del giorno t. Ordine alla chiusura del giorno t+1 (un giorno di ritardo). Ribilancio mensile (primo giorno di borsa del mese) salvo C (ogni H giorni) e F (ogni giorno).» «Una variante è candidata solo se, con lo sconto: probabilità di non essere fortuna ≥ 0,80, ogni anno positivo, t robusto ≥ 3, e batte lo SPY con probabilità ≥ 0,80 sullo stesso periodo.» Scala di tempo: giorni di borsa di New York, ordini alla chiusura (F: dalla chiusura all'apertura successiva); costi: scarto 0,05% per lato sui fondi per paese, 0,01% su SPY, TLT, IEF, GLD; tassa 0,00206% sulle vendite; prestito 3% l'anno; contanti a zero.

### Implementazione (file, commit)
Commit di partenza: efa3392 (il codice della prova **non è committato**: lo committa la sessione principale). File: `scarica.py` (dati Yahoo dal 1996 in `dati/p28_yahoo_*.csv`: i file `yahoo_*.csv` partono dal 1999 e non hanno i fondi per paese), `motore.py` (motore dei pesi con deriva, tutti i segnali, famiglia F), `test_motore.py` (8 test: costi a mano, deriva, prestito, errore su fondo senza prezzo, classifica, calendario, rendimento su finestra, **nessuno sguardo nel futuro** su 15+ varianti, famiglia F a mano: tutti verdi), `prova.py` (lancio), `scrivi.py` (tabelle), `VERIFICA.md` (22 letture chiuse prima del calcolo). Esame: `prova_001/esame.py` e `prova_018/conto.py` riusati senza modifiche. Il motore della prova 18 non serve (titoli singoli e tenute sovrapposte). Il lancio di collaudo (in cartella di prova) e quello vero hanno dato risultati identici.

### Varianti provate (numero totale, elenco, percorso del registro)
102 su 102, nessuna fallita. Elenco: `griglia.py`. Registro: `stock/ricerca/prova_028/varianti.csv` (102 righe più intestazione, in sola aggiunta). Serie nette: `risultati/serie_nette.csv.gz`; misure complete: `risultati/risultati.json`, `risultati/tabella.csv`; tabelle: `risultati/tabelle.md`.

Conti dello sconto (N = 102 sempre salvo dove scritto):

| Conto dello sconto | Candidate |
|---|---|
| ufficiale (N = 102, V simmetrica) | 0 |
| V di tutte le 102 | 0 |
| famiglie per correlazione (16) | 0 |
| 10 famiglie dichiarate | 0 |

Sharpe di confronto dello sconto (annuo): 0.88 (V simmetrica, 73 varianti in V) contro 1.65 (V di tutte le 102).

Famiglie per correlazione: `gruppi` (taglio 0,5) ne trova 16 contro le 10 dichiarate (differenza: A, B, C, D, E, F, G ecc. si spezzano: per esempio la F in 6 gruppi e la C in 3; elenco in `risultati.json`, voce `gruppi_elenco`). Nessun conto cambia l'esito (0 candidate).

### Risultati (per variante: giorni, rendimento, discesa più grande, Sharpe su 252 giorni, costo medio)
Ordinate per Sharpe netto. Sharpe su 252 giorni di borsa; «Prob. con sconto» = ufficiale (N = 102, V simmetrica); «Prob. batte SPY» = probabilità di battere lo SPY per Sharpe sullo stesso periodo; «Eccesso su SPY» = rendimento annuo (somma dei giorni × 252) meno quello dello SPY sugli stessi giorni; «Sharpe senza costi» = senza scarto, tassa e prestito. Contanti a zero (le varianti spesso fuori mercato sono penalizzate; l'eccesso su SPY lo mostra).

| Variante | Inizio | Giorni | Sharpe | Rend. composto annuo | Discesa max | t robusto | Anni negativi | Beta | Costo (punti base/giorno) | Prob. con sconto | Prob. batte SPY | Eccesso su SPY (annuo) | Sharpe senza costi | Giorni investiti |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G miscele classi / inverso_volatilita_63 / classi=SPY,TLT,GLD | 2005-03-01 | 4994 | 0.98 | 8.7% | -22.4% | 4.3 | 4 | 0.19 | 0.00 | 0.68 | 0.95 | -2.9% | 0.99 | 100.0% |
| G miscele classi / inverso_volatilita_252 / classi=SPY,TLT,GLD | 2005-12-01 | 4802 | 0.91 | 8.2% | -22.9% | 3.9 | 4 | 0.20 | 0.00 | 0.55 | 0.90 | -3.6% | 0.91 | 100.0% |
| G miscele classi / faber_5_classi_media_126 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 2005-06-01 | 4930 | 0.90 | 5.6% | -10.2% | 4.5 | 3 | 0.08 | 0.02 | 0.54 | 0.91 | -6.2% | 0.90 | 96.6% |
| G miscele classi / faber_5_classi_media_210 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 2005-10-03 | 4844 | 0.75 | 4.7% | -11.2% | 3.7 | 3 | 0.09 | 0.02 | 0.26 | 0.74 | -7.1% | 0.75 | 96.5% |
| B tendenza nel tempo / sopra_media_126 / lato=lungo / cosa=SPY | 1996-10-01 | 7110 | 0.74 | 8.9% | -25.8% | 4.6 | 8 | 0.42 | 0.01 | 0.19 | 0.84 | -1.9% | 0.74 | 72.8% |
| B tendenza nel tempo / sopra_media_210 / lato=lungo / cosa=SPY | 1997-02-03 | 7024 | 0.73 | 9.1% | -27.5% | 4.6 | 7 | 0.45 | 0.01 | 0.19 | 0.86 | -1.3% | 0.73 | 75.9% |
| B tendenza nel tempo / rend_252_positivo / lato=lungo / cosa=SPY | 1997-04-01 | 6985 | 0.69 | 9.6% | -33.7% | 4.3 | 7 | 0.58 | 0.00 | 0.12 | 0.78 | -0.8% | 0.69 | 79.7% |
| G miscele classi / doppio_slancio_126 / classi=SPY,cesto_paesi,IEF | 2005-06-01 | 4930 | 0.68 | 9.8% | -33.7% | 3.4 | 4 | 0.49 | 0.04 | 0.16 | 0.62 | -1.3% | 0.69 | 100.0% |
| K volatilita gestita / spy_target10_21 / cosa=SPY | 1996-05-01 | 7216 | 0.68 | 7.1% | -30.3% | 4.2 | 7 | 0.51 | 0.01 | 0.11 | 0.72 | -3.8% | 0.68 | 100.0% |
| B tendenza nel tempo / rend_126_positivo / lato=lungo / cosa=SPY | 1996-10-01 | 7110 | 0.66 | 8.5% | -33.7% | 4.1 | 10 | 0.50 | 0.01 | 0.10 | 0.69 | -2.1% | 0.66 | 73.2% |
| K volatilita gestita / spy_target10_63 / cosa=SPY | 1996-07-01 | 7174 | 0.63 | 6.5% | -28.9% | 3.8 | 8 | 0.52 | 0.00 | 0.07 | 0.61 | -4.3% | 0.63 | 100.0% |
| G miscele classi / migliori_2_su_5_rend_252 / filtro_positivo=no / classi=SPY,cesto_paesi,TLT,IEF,GLD | 2005-12-01 | 4802 | 0.61 | 7.6% | -25.7% | 2.9 | 6 | 0.22 | 0.03 | 0.11 | 0.49 | -3.6% | 0.62 | 100.0% |
| E stagione / novembre_aprile / cosa=cesto_paesi / lato=lungo | 1996-04-01 | 7237 | 0.58 | 7.4% | -36.5% | 3.4 | 6 | 0.42 | 0.04 | 0.04 | 0.49 | -3.2% | 0.59 | 48.7% |
| E stagione / novembre_aprile / cosa=SPY / lato=lungo | 1996-04-01 | 7237 | 0.58 | 7.2% | -33.7% | 3.6 | 5 | 0.50 | 0.01 | 0.03 | 0.48 | -3.5% | 0.58 | 48.7% |
| G miscele classi / doppio_slancio_252 / classi=SPY,cesto_paesi,IEF | 2005-12-01 | 4802 | 0.57 | 8.4% | -33.7% | 2.9 | 3 | 0.60 | 0.03 | 0.06 | 0.41 | -2.4% | 0.58 | 100.0% |
| G miscele classi / migliori_2_su_5_rend_252 / filtro_positivo=si / classi=SPY,cesto_paesi,TLT,IEF,GLD | 2005-12-01 | 4802 | 0.57 | 6.8% | -25.0% | 2.7 | 7 | 0.18 | 0.03 | 0.07 | 0.41 | -4.4% | 0.57 | 96.4% |
| B tendenza nel tempo / rend_126_positivo / lato=lungo / cosa=cesto_paesi | 1996-10-01 | 7110 | 0.53 | 5.8% | -33.5% | 2.9 | 11 | 0.35 | 0.04 | 0.03 | 0.40 | -4.9% | 0.54 | 89.7% |
| F notte americana / rend_spy_meno_fondo / universo=europa10 / soglia=0.01 / lato=pari | 1996-03-20 | 7245 | 0.53 | 4.1% | -58.8% | 2.7 | 15 | 0.03 | 3.18 | 0.04 | 0.40 | -6.9% | 1.49 | 77.1% |
| B tendenza nel tempo / rend_252_positivo / lato=pari / cosa=SPY | 1997-04-01 | 6985 | 0.48 | 7.7% | -45.0% | 2.9 | 7 | 0.20 | 0.25 | 0.01 | 0.31 | -1.9% | 0.52 | 100.0% |
| B tendenza nel tempo / sopra_media_126 / lato=lungo / cosa=cesto_paesi | 1996-10-01 | 7110 | 0.47 | 4.8% | -26.0% | 2.7 | 12 | 0.30 | 0.05 | 0.01 | 0.28 | -5.9% | 0.49 | 89.6% |
| B tendenza nel tempo / sopra_media_210 / lato=lungo / cosa=cesto_paesi | 1997-02-03 | 7024 | 0.46 | 4.8% | -29.6% | 2.6 | 12 | 0.31 | 0.04 | 0.01 | 0.30 | -5.5% | 0.47 | 90.1% |
| A tendenza fra paesi / rend_252_21 / Q=3 / lato=lungo | 1997-04-01 | 6985 | 0.43 | 7.3% | -63.2% | 2.5 | 9 | 0.84 | 0.14 | 0.01 | 0.23 | -1.7% | 0.45 | 100.0% |
| A tendenza fra paesi / rend_63_0 / Q=3 / lato=lungo | 1996-07-01 | 7174 | 0.43 | 7.0% | -60.2% | 2.5 | 7 | 0.81 | 0.24 | 0.00 | 0.18 | -2.1% | 0.45 | 100.0% |
| D bassa volatilita / meno_dev_252 / Q=3 / lato=lungo | 1997-04-01 | 6985 | 0.42 | 6.2% | -56.7% | 2.4 | 10 | 0.70 | 0.06 | 0.00 | 0.21 | -3.4% | 0.43 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=europa10 / soglia=0.01 / lato=lungo | 1996-03-20 | 7245 | 0.42 | 2.5% | -41.9% | 2.4 | 11 | 0.11 | 1.53 | 0.01 | 0.20 | -8.6% | 1.03 | 46.0% |
| D bassa volatilita / meno_dev_126 / Q=5 / lato=lungo | 1996-10-01 | 7110 | 0.42 | 6.1% | -58.8% | 2.4 | 10 | 0.72 | 0.07 | 0.00 | 0.19 | -3.7% | 0.43 | 100.0% |
| A tendenza fra paesi / rend_252_21 / Q=5 / lato=lungo | 1997-04-01 | 6985 | 0.42 | 6.8% | -61.5% | 2.3 | 10 | 0.85 | 0.11 | 0.01 | 0.20 | -2.3% | 0.43 | 100.0% |
| B tendenza nel tempo / sopra_media_210 / lato=pari / cosa=SPY | 1997-02-03 | 7024 | 0.42 | 6.3% | -39.3% | 2.5 | 7 | -0.06 | 0.30 | 0.00 | 0.20 | -3.0% | 0.46 | 100.0% |
| D bassa volatilita / meno_dev_63 / Q=5 / lato=lungo | 1996-07-01 | 7174 | 0.42 | 6.0% | -56.3% | 2.4 | 9 | 0.71 | 0.11 | 0.00 | 0.18 | -3.8% | 0.43 | 100.0% |
| D bassa volatilita / meno_dev_252 / Q=5 / lato=lungo | 1997-04-01 | 6985 | 0.40 | 5.7% | -59.0% | 2.3 | 9 | 0.74 | 0.05 | 0.00 | 0.17 | -3.8% | 0.40 | 100.0% |
| A tendenza fra paesi / rend_126_0 / Q=5 / lato=lungo | 1996-10-01 | 7110 | 0.39 | 6.2% | -63.6% | 2.2 | 8 | 0.83 | 0.15 | 0.00 | 0.15 | -3.1% | 0.41 | 100.0% |
| D bassa volatilita / meno_dev_126 / Q=3 / lato=lungo | 1996-10-01 | 7110 | 0.39 | 5.4% | -54.6% | 2.2 | 8 | 0.68 | 0.10 | 0.00 | 0.13 | -4.4% | 0.40 | 100.0% |
| B tendenza nel tempo / rend_252_positivo / lato=lungo / cosa=cesto_paesi | 1997-04-01 | 6985 | 0.39 | 4.0% | -30.5% | 2.2 | 11 | 0.35 | 0.03 | 0.00 | 0.15 | -6.4% | 0.39 | 92.8% |
| A tendenza fra paesi / rend_63_0 / Q=5 / lato=lungo | 1996-07-01 | 7174 | 0.39 | 6.0% | -62.8% | 2.2 | 8 | 0.83 | 0.20 | 0.00 | 0.13 | -3.3% | 0.41 | 100.0% |
| A tendenza fra paesi / rend_252_0 / Q=5 / lato=lungo | 1997-04-01 | 6985 | 0.38 | 5.9% | -62.1% | 2.1 | 11 | 0.83 | 0.10 | 0.00 | 0.15 | -3.2% | 0.39 | 100.0% |
| G miscele classi / migliori_1_su_5_rend_252 / filtro_positivo=no / classi=SPY,cesto_paesi,TLT,IEF,GLD | 2005-12-01 | 4802 | 0.38 | 5.2% | -38.0% | 1.7 | 6 | 0.16 | 0.05 | 0.01 | 0.14 | -5.3% | 0.38 | 100.0% |
| B tendenza nel tempo / sopra_media_126 / lato=pari / cosa=SPY | 1996-10-01 | 7110 | 0.38 | 5.4% | -34.8% | 2.3 | 10 | -0.10 | 0.35 | 0.00 | 0.11 | -4.2% | 0.42 | 100.0% |
| E stagione / stesso_mese_anni_prima / Q=5 / lato=lungo | 2001-04-02 | 5975 | 0.37 | 5.9% | -57.8% | 2.0 | 9 | 0.96 | 0.34 | 0.00 | 0.18 | -2.4% | 0.41 | 100.0% |
| D bassa volatilita / meno_dev_63 / Q=3 / lato=lungo | 1996-07-01 | 7174 | 0.37 | 5.1% | -55.4% | 2.2 | 9 | 0.68 | 0.14 | 0.00 | 0.11 | -4.7% | 0.39 | 100.0% |
| G miscele classi / migliori_1_su_5_rend_252 / filtro_positivo=si / classi=SPY,cesto_paesi,TLT,IEF,GLD | 2005-12-01 | 4802 | 0.37 | 4.9% | -38.0% | 1.7 | 6 | 0.14 | 0.04 | 0.01 | 0.13 | -5.6% | 0.37 | 96.4% |
| A tendenza fra paesi / rend_126_0 / Q=3 / lato=lungo | 1996-10-01 | 7110 | 0.36 | 5.5% | -63.8% | 2.0 | 10 | 0.82 | 0.18 | 0.00 | 0.11 | -3.5% | 0.38 | 100.0% |
| B tendenza nel tempo / rend_126_positivo / lato=pari / cosa=SPY | 1996-10-01 | 7110 | 0.35 | 4.9% | -56.4% | 2.1 | 10 | 0.04 | 0.34 | 0.00 | 0.09 | -4.6% | 0.39 | 100.0% |
| I vicino al massimo / chiusura_su_max_252 / Q=5 / lato=lungo | 1997-04-01 | 6985 | 0.35 | 5.0% | -62.3% | 1.9 | 10 | 0.80 | 0.19 | 0.00 | 0.11 | -4.3% | 0.37 | 100.0% |
| E stagione / stesso_mese_anni_prima / Q=3 / lato=lungo | 2001-04-02 | 5975 | 0.33 | 5.0% | -57.0% | 1.7 | 9 | 0.94 | 0.42 | 0.00 | 0.13 | -3.2% | 0.38 | 100.0% |
| I vicino al massimo / chiusura_su_max_252 / Q=3 / lato=lungo | 1997-04-01 | 6985 | 0.30 | 4.0% | -62.0% | 1.7 | 9 | 0.77 | 0.25 | 0.00 | 0.07 | -5.1% | 0.33 | 100.0% |
| A tendenza fra paesi / rend_252_0 / Q=3 / lato=lungo | 1997-04-01 | 6985 | 0.30 | 4.2% | -64.5% | 1.7 | 10 | 0.83 | 0.14 | 0.00 | 0.07 | -4.6% | 0.31 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=asia4 / soglia=0.01 / lato=lungo | 1996-03-20 | 7245 | 0.27 | 1.7% | -41.6% | 1.5 | 16 | 0.09 | 1.71 | 0.00 | 0.04 | -9.3% | 0.85 | 40.5% |
| B tendenza nel tempo / rend_126_positivo / lato=pari / cosa=cesto_paesi | 1996-10-01 | 7110 | 0.20 | 1.9% | -64.3% | 1.1 | 13 | -0.15 | 0.54 | 0.00 | 0.02 | -8.1% | 0.28 | 100.0% |
| B tendenza nel tempo / sopra_media_210 / lato=pari / cosa=cesto_paesi | 1997-02-03 | 7024 | 0.08 | -0.1% | -74.5% | 0.4 | 15 | -0.22 | 0.53 | 0.00 | 0.00 | -9.6% | 0.16 | 100.0% |
| B tendenza nel tempo / sopra_media_126 / lato=pari / cosa=cesto_paesi | 1996-10-01 | 7110 | 0.07 | -0.3% | -65.4% | 0.4 | 17 | -0.24 | 0.58 | 0.00 | 0.00 | -10.1% | 0.15 | 100.0% |
| C rimbalzo fra paesi / meno_rend_5 / H=21 / Q=3 / lato=pari | 1996-03-26 | 7241 | -0.02 | -0.5% | -36.3% | -0.1 | 15 | 0.02 | 0.99 | 0.00 | 0.00 | -11.4% | 0.29 | 100.0% |
| B tendenza nel tempo / rend_252_positivo / lato=pari / cosa=cesto_paesi | 1997-04-01 | 6985 | -0.02 | -1.7% | -86.8% | -0.1 | 15 | -0.15 | 0.52 | 0.00 | 0.00 | -11.4% | 0.06 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=EWJ / soglia=0.01 / lato=lungo | 1996-03-20 | 7245 | -0.03 | -0.7% | -55.2% | -0.2 | 18 | 0.08 | 1.54 | 0.00 | 0.00 | -11.5% | 0.41 | 15.1% |
| C rimbalzo fra paesi / meno_rend_5 / H=21 / Q=5 / lato=pari | 1996-03-26 | 7241 | -0.07 | -0.6% | -36.2% | -0.4 | 16 | 0.01 | 0.94 | 0.00 | 0.00 | -11.7% | 0.31 | 100.0% |
| A tendenza fra paesi / rend_63_0 / Q=3 / lato=pari | 1996-07-01 | 7174 | -0.08 | -1.1% | -60.6% | -0.5 | 14 | -0.06 | 0.84 | 0.00 | 0.00 | -12.0% | 0.16 | 100.0% |
| C rimbalzo fra paesi / meno_rend_21 / H=21 / Q=3 / lato=pari | 1996-04-18 | 7225 | -0.09 | -1.1% | -41.6% | -0.6 | 19 | 0.04 | 1.00 | 0.00 | 0.00 | -12.1% | 0.20 | 100.0% |
| A tendenza fra paesi / rend_126_0 / Q=5 / lato=pari | 1996-10-01 | 7110 | -0.13 | -1.1% | -56.8% | -0.7 | 19 | -0.05 | 0.75 | 0.00 | 0.00 | -12.1% | 0.14 | 100.0% |
| A tendenza fra paesi / rend_126_0 / Q=3 / lato=pari | 1996-10-01 | 7110 | -0.14 | -1.6% | -68.3% | -0.7 | 18 | -0.07 | 0.78 | 0.00 | 0.00 | -12.5% | 0.08 | 100.0% |
| A tendenza fra paesi / rend_252_21 / Q=3 / lato=pari | 1997-04-01 | 6985 | -0.18 | -2.0% | -72.3% | -0.9 | 18 | -0.06 | 0.75 | 0.00 | 0.00 | -12.7% | 0.03 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=asia4 / soglia=0.01 / lato=pari | 1996-03-20 | 7245 | -0.18 | -2.3% | -66.7% | -1.0 | 19 | 0.01 | 3.50 | 0.00 | 0.00 | -13.1% | 0.71 | 68.0% |
| H inversione lunga / meno_rend_1260 / Q=3 / lato=pari | 2001-04-02 | 5975 | -0.19 | -1.6% | -47.3% | -1.0 | 13 | 0.02 | 0.67 | 0.00 | 0.00 | -11.8% | 0.05 | 100.0% |
| A tendenza fra paesi / rend_252_21 / Q=5 / lato=pari | 1997-04-01 | 6985 | -0.20 | -1.6% | -62.8% | -1.0 | 17 | -0.05 | 0.71 | 0.00 | 0.00 | -12.4% | 0.06 | 100.0% |
| H inversione lunga / meno_rend_756 / Q=3 / lato=pari | 1999-04-01 | 6480 | -0.21 | -1.9% | -58.3% | -1.1 | 17 | 0.04 | 0.69 | 0.00 | 0.00 | -11.2% | 0.01 | 100.0% |
| A tendenza fra paesi / rend_63_0 / Q=5 / lato=pari | 1996-07-01 | 7174 | -0.24 | -1.8% | -64.2% | -1.4 | 19 | -0.05 | 0.81 | 0.00 | 0.00 | -12.9% | 0.06 | 100.0% |
| D bassa volatilita / meno_dev_63 / Q=3 / lato=pari | 1996-07-01 | 7174 | -0.24 | -2.7% | -73.7% | -1.3 | 19 | -0.20 | 0.73 | 0.00 | 0.00 | -13.5% | -0.04 | 100.0% |
| C rimbalzo fra paesi / meno_rend_5 / H=5 / Q=3 / lato=pari | 1996-03-26 | 7241 | -0.24 | -2.4% | -61.1% | -1.5 | 20 | 0.05 | 2.26 | 0.00 | 0.00 | -13.4% | 0.43 | 100.0% |
| C rimbalzo fra paesi / meno_rend_21 / H=21 / Q=5 / lato=pari | 1996-04-18 | 7225 | -0.26 | -1.9% | -44.7% | -1.6 | 18 | 0.03 | 0.94 | 0.00 | 0.00 | -13.1% | 0.10 | 100.0% |
| D bassa volatilita / meno_dev_252 / Q=3 / lato=pari | 1997-04-01 | 6985 | -0.27 | -3.0% | -75.4% | -1.4 | 17 | -0.19 | 0.66 | 0.00 | 0.00 | -13.6% | -0.10 | 100.0% |
| C rimbalzo fra paesi / meno_rend_5 / H=5 / Q=5 / lato=pari | 1996-03-26 | 7241 | -0.27 | -2.0% | -51.4% | -1.6 | 19 | 0.04 | 2.06 | 0.00 | 0.00 | -13.1% | 0.52 | 100.0% |
| D bassa volatilita / meno_dev_126 / Q=3 / lato=pari | 1996-10-01 | 7110 | -0.29 | -3.2% | -76.9% | -1.6 | 17 | -0.19 | 0.69 | 0.00 | 0.00 | -14.0% | -0.11 | 100.0% |
| D bassa volatilita / meno_dev_63 / Q=5 / lato=pari | 1996-07-01 | 7174 | -0.29 | -2.4% | -71.1% | -1.6 | 19 | -0.17 | 0.71 | 0.00 | 0.00 | -13.4% | -0.05 | 100.0% |
| A tendenza fra paesi / rend_252_0 / Q=5 / lato=pari | 1997-04-01 | 6985 | -0.30 | -2.3% | -69.7% | -1.5 | 17 | -0.05 | 0.71 | 0.00 | 0.00 | -13.2% | -0.05 | 100.0% |
| C rimbalzo fra paesi / meno_rend_21 / H=5 / Q=5 / lato=pari | 1996-04-18 | 7225 | -0.30 | -2.3% | -49.4% | -1.9 | 19 | 0.06 | 1.33 | 0.00 | 0.00 | -13.4% | 0.19 | 100.0% |
| C rimbalzo fra paesi / meno_rend_21 / H=5 / Q=3 / lato=pari | 1996-04-18 | 7225 | -0.31 | -3.1% | -60.6% | -2.0 | 17 | 0.08 | 1.49 | 0.00 | 0.00 | -14.1% | 0.12 | 100.0% |
| D bassa volatilita / meno_dev_252 / Q=5 / lato=pari | 1997-04-01 | 6985 | -0.31 | -2.6% | -70.6% | -1.7 | 16 | -0.16 | 0.65 | 0.00 | 0.00 | -13.4% | -0.10 | 100.0% |
| D bassa volatilita / meno_dev_126 / Q=5 / lato=pari | 1996-10-01 | 7110 | -0.32 | -2.7% | -70.1% | -1.8 | 18 | -0.16 | 0.67 | 0.00 | 0.00 | -13.7% | -0.10 | 100.0% |
| E stagione / stesso_mese_anni_prima / Q=3 / lato=pari | 2001-04-02 | 5975 | -0.32 | -2.2% | -49.2% | -1.8 | 15 | 0.03 | 0.99 | 0.00 | 0.00 | -12.5% | 0.07 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=EWJ / soglia=0.01 / lato=pari | 1996-03-20 | 7245 | -0.33 | -4.7% | -84.3% | -1.6 | 24 | 0.01 | 3.11 | 0.00 | 0.00 | -15.3% | 0.30 | 28.8% |
| H inversione lunga / meno_rend_756 / Q=5 / lato=pari | 1999-04-01 | 6480 | -0.34 | -2.2% | -54.4% | -1.8 | 17 | 0.03 | 0.67 | 0.00 | 0.00 | -11.6% | -0.06 | 100.0% |
| I vicino al massimo / chiusura_su_max_252 / Q=5 / lato=pari | 1997-04-01 | 6985 | -0.35 | -2.6% | -70.0% | -1.9 | 19 | -0.10 | 0.77 | 0.00 | 0.00 | -13.4% | -0.06 | 100.0% |
| H inversione lunga / meno_rend_1260 / Q=5 / lato=pari | 2001-04-02 | 5975 | -0.35 | -2.0% | -50.5% | -1.8 | 17 | 0.01 | 0.66 | 0.00 | 0.00 | -12.4% | -0.04 | 100.0% |
| A tendenza fra paesi / rend_252_0 / Q=3 / lato=pari | 1997-04-01 | 6985 | -0.35 | -3.6% | -81.7% | -1.8 | 18 | -0.06 | 0.74 | 0.00 | 0.00 | -14.3% | -0.15 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=europa10 / soglia=0.0 / lato=lungo | 1996-03-20 | 7245 | -0.41 | -4.8% | -91.1% | -2.2 | 20 | 0.23 | 5.11 | 0.00 | 0.00 | -15.6% | 0.81 | 88.5% |
| I vicino al massimo / chiusura_su_max_252 / Q=3 / lato=pari | 1997-04-01 | 6985 | -0.45 | -4.3% | -84.4% | -2.4 | 20 | -0.12 | 0.82 | 0.00 | 0.00 | -15.1% | -0.22 | 100.0% |
| E stagione / stesso_mese_anni_prima / Q=5 / lato=pari | 2001-04-02 | 5975 | -0.52 | -2.6% | -48.1% | -3.0 | 21 | 0.02 | 0.94 | 0.00 | 0.00 | -13.0% | -0.04 | 100.0% |
| F notte americana / rend_spy_meno_fondo / universo=asia4 / soglia=0.0 / lato=lungo | 1996-03-20 | 7245 | -0.56 | -6.1% | -93.2% | -3.0 | 18 | 0.18 | 5.22 | 0.00 | 0.00 | -17.1% | 0.71 | 84.5% |
| F notte americana / rend_spy / universo=europa10 / soglia=0.01 / lato=lungo | 1996-03-20 | 7245 | -0.57 | -4.9% | -85.9% | -2.8 | 18 | 0.11 | 1.52 | 0.00 | 0.00 | -15.9% | -0.10 | 14.9% |
| F notte americana / rend_spy / universo=europa10 / soglia=0.01 / lato=pari | 1996-03-20 | 7245 | -0.60 | -7.6% | -96.3% | -3.0 | 21 | -0.02 | 3.06 | 0.00 | 0.00 | -18.5% | 0.04 | 28.4% |
| F notte americana / rend_spy / universo=asia4 / soglia=0.01 / lato=lungo | 1996-03-20 | 7245 | -0.72 | -5.9% | -90.1% | -3.5 | 23 | 0.08 | 1.52 | 0.00 | 0.00 | -17.0% | -0.24 | 14.9% |
| F notte americana / rend_spy_meno_fondo / universo=EWJ / soglia=0.0 / lato=lungo | 1996-03-20 | 7245 | -0.85 | -11.4% | -97.3% | -4.6 | 26 | 0.18 | 5.26 | 0.00 | 0.00 | -22.5% | 0.15 | 51.6% |
| F notte americana / rend_spy / universo=EWJ / soglia=0.01 / lato=lungo | 1996-03-20 | 7245 | -0.94 | -7.6% | -91.3% | -4.9 | 26 | 0.08 | 1.52 | 0.00 | 0.00 | -18.8% | -0.47 | 14.9% |
| F notte americana / rend_spy_meno_fondo / universo=europa10 / soglia=0.0 / lato=pari | 1996-03-20 | 7245 | -0.96 | -11.8% | -99.4% | -4.6 | 21 | 0.02 | 10.80 | 0.00 | 0.00 | -23.0% | 1.26 | 100.0% |
| F notte americana / rend_spy / universo=europa10 / soglia=0.0 / lato=lungo | 1996-03-20 | 7245 | -0.99 | -11.7% | -98.6% | -5.4 | 25 | 0.21 | 5.53 | 0.00 | 0.00 | -23.0% | 0.18 | 54.2% |
| F notte americana / rend_spy / universo=asia4 / soglia=0.01 / lato=pari | 1996-03-20 | 7245 | -1.04 | -11.7% | -98.4% | -5.2 | 24 | -0.02 | 3.06 | 0.00 | 0.00 | -23.0% | -0.36 | 28.4% |
| F notte americana / rend_spy_meno_fondo / universo=EWJ / soglia=0.0 / lato=pari | 1996-03-20 | 7245 | -1.22 | -21.5% | -99.9% | -6.3 | 27 | 0.02 | 10.78 | 0.00 | 0.00 | -33.7% | 0.26 | 100.0% |
| F notte americana / rend_spy / universo=asia4 / soglia=0.0 / lato=lungo | 1996-03-20 | 7245 | -1.24 | -14.0% | -99.3% | -6.6 | 24 | 0.16 | 5.53 | 0.00 | 0.00 | -25.7% | -0.04 | 54.2% |
| F notte americana / rend_spy / universo=EWJ / soglia=0.01 / lato=pari | 1996-03-20 | 7245 | -1.26 | -14.6% | -99.2% | -6.5 | 26 | -0.04 | 3.06 | 0.00 | 0.00 | -26.3% | -0.62 | 28.4% |
| F notte americana / rend_spy / universo=europa10 / soglia=0.0 / lato=pari | 1996-03-20 | 7245 | -1.41 | -22.4% | -100.0% | -7.6 | 23 | -0.02 | 10.70 | 0.00 | 0.00 | -35.2% | 0.18 | 99.5% |
| F notte americana / rend_spy_meno_fondo / universo=asia4 / soglia=0.0 / lato=pari | 1996-03-20 | 7245 | -1.45 | -17.9% | -99.7% | -7.9 | 22 | -0.00 | 10.79 | 0.00 | 0.00 | -30.1% | 0.64 | 100.0% |
| F notte americana / rend_spy / universo=EWJ / soglia=0.0 / lato=lungo | 1996-03-20 | 7245 | -1.71 | -20.2% | -99.9% | -10.0 | 27 | 0.15 | 5.53 | 0.00 | 0.00 | -33.1% | -0.62 | 54.2% |
| F notte americana / rend_spy / universo=asia4 / soglia=0.0 / lato=pari | 1996-03-20 | 7245 | -2.06 | -30.1% | -100.0% | -11.3 | 27 | -0.02 | 10.70 | 0.00 | 0.00 | -45.6% | -0.44 | 99.5% |
| F notte americana / rend_spy / universo=EWJ / soglia=0.0 / lato=pari | 1996-03-20 | 7245 | -2.29 | -35.4% | -100.0% | -12.7 | 28 | -0.04 | 10.70 | 0.00 | 0.00 | -53.3% | -0.82 | 99.5% |

Distribuzione degli Sharpe netti: min -2.29, 10% -0.96, mediana -0.02, 90% 0.62, max 0.98; sopra 0: 50; sopra 0,5: 18; sopra 0,8: 3; Sharpe di SPY sullo stesso periodo (1996-03-18 / 2024-12-31): 0.58

Per famiglia:

| Famiglia | Varianti | Sharpe min | mediana | max | Sharpe della media della famiglia |
|---|---|---|---|---|---|
| G miscele classi | 10 | 0.37 | 0.64 | 0.98 | 0.77 |
| B tendenza nel tempo | 16 | -0.02 | 0.44 | 0.74 | 0.55 |
| K volatilita gestita | 2 | 0.63 | 0.65 | 0.68 | 0.66 |
| E stagione | 6 | -0.52 | 0.35 | 0.58 | 0.45 |
| F notte americana | 24 | -2.29 | -0.90 | 0.53 | -1.80 |
| A tendenza fra paesi | 16 | -0.35 | 0.11 | 0.43 | 0.30 |
| D bassa volatilita | 12 | -0.32 | 0.06 | 0.42 | 0.28 |
| I vicino al massimo | 4 | -0.45 | -0.02 | 0.35 | 0.15 |
| C rimbalzo fra paesi | 8 | -0.31 | -0.25 | -0.02 | -0.28 |
| H inversione lunga | 4 | -0.35 | -0.28 | -0.19 | -0.22 |

Le prime 10 e perché nessuna è candidata:

| # | Variante | Sharpe | Sharpe 1996-2007 | Sharpe 2008-2024 | Perché non candidata |
|---|---|---|---|---|---|
| 1 | G miscele classi / inverso_volatilita_63 / classi=SPY,TLT,GLD | 0.98 | 1.68 | 0.90 | anni non positivi 2013,2015,2018,2022; con lo sconto 0.68 sotto 0,80 |
| 2 | G miscele classi / inverso_volatilita_252 / classi=SPY,TLT,GLD | 0.91 | 1.71 | 0.83 | anni non positivi 2013,2015,2018,2022; con lo sconto 0.55 sotto 0,80 |
| 3 | G miscele classi / faber_5_classi_media_126 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.90 | 1.47 | 0.80 | anni non positivi 2015,2018,2022; con lo sconto 0.54 sotto 0,80 |
| 4 | G miscele classi / faber_5_classi_media_210 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.75 | 1.62 | 0.60 | anni non positivi 2015,2018,2022; con lo sconto 0.26 sotto 0,80; batte lo SPY con probabilità 0.74 |
| 5 | B tendenza nel tempo / sopra_media_126 / lato=lungo / cosa=SPY | 0.74 | 0.60 | 0.84 | anni non positivi 2000,2001,2002,2005,2008,2015,2018,2022; con lo sconto 0.19 sotto 0,80 |
| 6 | B tendenza nel tempo / sopra_media_210 / lato=lungo / cosa=SPY | 0.73 | 0.72 | 0.75 | anni non positivi 2001,2002,2008,2011,2015,2018,2022; con lo sconto 0.19 sotto 0,80 |
| 7 | B tendenza nel tempo / rend_252_positivo / lato=lungo / cosa=SPY | 0.69 | 0.72 | 0.67 | anni non positivi 2000,2001,2002,2008,2015,2018,2022; con lo sconto 0.12 sotto 0,80; batte lo SPY con probabilità 0.78 |
| 8 | G miscele classi / doppio_slancio_126 / classi=SPY,cesto_paesi,IEF | 0.68 | 1.34 | 0.57 | anni non positivi 2015,2018,2020,2022; con lo sconto 0.16 sotto 0,80; batte lo SPY con probabilità 0.62 |
| 9 | K volatilita gestita / spy_target10_21 / cosa=SPY | 0.68 | 0.56 | 0.76 | anni non positivi 2000,2001,2002,2008,2015,2018,2022; con lo sconto 0.11 sotto 0,80; batte lo SPY con probabilità 0.72 |
| 10 | B tendenza nel tempo / rend_126_positivo / lato=lungo / cosa=SPY | 0.66 | 0.76 | 0.60 | anni non positivi 2000,2001,2002,2008,2010,2011,2015,2018,2020,2022; con lo sconto 0.10 sotto 0,80; batte lo SPY con probabilità 0.69 |

### Tabella sui soli ultimi 9 anni (2016-2024; non decide niente)
Stessa procedura con i soli giorni dal 1° gennaio 2016 (sconto con V simmetrica calcolata sugli Sharpe di quei 9 anni). Prime 20 per Sharpe:

| Variante | Sharpe 2016-2024 | Rend. composto annuo | Discesa max | t robusto | Anni non positivi | Prob. con sconto | Prob. batte SPY | Candidata |
|---|---|---|---|---|---|---|---|---|
| K volatilita gestita / spy_target10_21 / cosa=SPY | 0.94 | 10.2% | -17.6% | 3.2 | 2 | 0.11 | 0.62 | no |
| G miscele classi / inverso_volatilita_63 / classi=SPY,TLT,GLD | 0.92 | 8.4% | -22.4% | 2.7 | 2 | 0.13 | 0.59 | no |
| B tendenza nel tempo / sopra_media_126 / lato=lungo / cosa=SPY | 0.90 | 10.6% | -23.6% | 3.1 | 2 | 0.09 | 0.57 | no |
| G miscele classi / inverso_volatilita_252 / classi=SPY,TLT,GLD | 0.88 | 8.2% | -22.9% | 2.5 | 2 | 0.11 | 0.54 | no |
| K volatilita gestita / spy_target10_63 / cosa=SPY | 0.81 | 9.0% | -24.1% | 2.7 | 3 | 0.05 | 0.46 | no |
| G miscele classi / faber_5_classi_media_126 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.80 | 4.6% | -10.2% | 2.7 | 2 | 0.05 | 0.44 | no |
| B tendenza nel tempo / sopra_media_210 / lato=lungo / cosa=SPY | 0.74 | 8.8% | -27.5% | 2.5 | 2 | 0.03 | 0.37 | no |
| B tendenza nel tempo / rend_252_positivo / lato=lungo / cosa=SPY | 0.68 | 10.0% | -33.7% | 2.3 | 2 | 0.02 | 0.29 | no |
| G miscele classi / migliori_2_su_5_rend_252 / filtro_positivo=no / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.59 | 6.8% | -25.7% | 2.0 | 3 | 0.01 | 0.20 | no |
| B tendenza nel tempo / rend_126_positivo / lato=lungo / cosa=SPY | 0.58 | 7.8% | -33.7% | 2.0 | 3 | 0.01 | 0.19 | no |
| G miscele classi / faber_5_classi_media_210 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.57 | 3.2% | -11.2% | 1.9 | 2 | 0.01 | 0.18 | no |
| E stagione / novembre_aprile / cosa=SPY / lato=lungo | 0.57 | 7.4% | -33.7% | 1.8 | 2 | 0.01 | 0.19 | no |
| G miscele classi / doppio_slancio_252 / classi=SPY,cesto_paesi,IEF | 0.54 | 7.7% | -33.7% | 1.8 | 2 | 0.01 | 0.16 | no |
| G miscele classi / migliori_2_su_5_rend_252 / filtro_positivo=si / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.49 | 5.1% | -25.0% | 1.7 | 4 | 0.00 | 0.12 | no |
| G miscele classi / doppio_slancio_126 / classi=SPY,cesto_paesi,IEF | 0.48 | 6.4% | -33.7% | 1.6 | 3 | 0.00 | 0.12 | no |
| E stagione / novembre_aprile / cosa=cesto_paesi / lato=lungo | 0.45 | 5.4% | -36.5% | 1.3 | 4 | 0.01 | 0.14 | no |
| D bassa volatilita / meno_dev_252 / Q=3 / lato=lungo | 0.43 | 5.6% | -33.3% | 1.3 | 3 | 0.01 | 0.11 | no |
| A tendenza fra paesi / rend_252_21 / Q=5 / lato=lungo | 0.38 | 5.4% | -38.5% | 1.2 | 3 | 0.00 | 0.08 | no |
| D bassa volatilita / meno_dev_126 / Q=5 / lato=lungo | 0.37 | 4.6% | -36.1% | 1.1 | 3 | 0.00 | 0.08 | no |
| D bassa volatilita / meno_dev_126 / Q=3 / lato=lungo | 0.36 | 4.3% | -35.3% | 1.1 | 2 | 0.00 | 0.07 | no |

Senza sconto: 0 varianti con ogni anno positivo, 2 con t robusto da 3, 0 con probabilità con sconto da 0,80 (su 102).

Il confronto con `CONTROLLO_ESAME.md`: con la storia corta nessuna variante passa (0 su 102); con la storia lunga nemmeno (0 su 102). Quindi sulla lunghezza **la storia lunga non cambia l'esito di questa griglia**: non c'è una variante vera che i 9 anni nascondevano e i 28 anni mostrano (almeno non con questi segnali e queste regole). Il 2008-2024 contro 1996-2007: per le prime della classifica G lo Sharpe del primo periodo è molto più alto (1,3-1,7) che del secondo (0,6-0,9): le miscele con obbligazioni sono state meglio negli anni 2000.

### Variante migliore e sua sensibilità alle varianti vicine
Migliore: `G miscele classi / inverso_volatilita_63 / SPY,TLT,GLD` (Sharpe 0,98). Le vicine nella stessa famiglia:

| Variante della stessa famiglia | Sharpe | t robusto | Anni negativi | Prob. con sconto |
|---|---|---|---|---|
| G miscele classi / inverso_volatilita_63 / classi=SPY,TLT,GLD | 0.98 | 4.3 | 4 | 0.68 |
| G miscele classi / inverso_volatilita_252 / classi=SPY,TLT,GLD | 0.91 | 3.9 | 4 | 0.55 |
| G miscele classi / faber_5_classi_media_126 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.90 | 4.5 | 3 | 0.54 |
| G miscele classi / faber_5_classi_media_210 / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.75 | 3.7 | 3 | 0.26 |
| G miscele classi / doppio_slancio_126 / classi=SPY,cesto_paesi,IEF | 0.68 | 3.4 | 4 | 0.16 |
| G miscele classi / migliori_2_su_5_rend_252 / filtro_positivo=no / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.61 | 2.9 | 6 | 0.11 |
| G miscele classi / doppio_slancio_252 / classi=SPY,cesto_paesi,IEF | 0.57 | 2.9 | 3 | 0.06 |
| G miscele classi / migliori_2_su_5_rend_252 / filtro_positivo=si / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.57 | 2.7 | 7 | 0.07 |
| G miscele classi / migliori_1_su_5_rend_252 / filtro_positivo=no / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.38 | 1.7 | 6 | 0.01 |
| G miscele classi / migliori_1_su_5_rend_252 / filtro_positivo=si / classi=SPY,cesto_paesi,TLT,IEF,GLD | 0.37 | 1.7 | 6 | 0.01 |

Lettura: la lunghezza 252 invece di 63 dà 0,91 (stesso segno, stessa forma: l'inverso della volatilità regge), Faber a 126 giorni 0,90 e a 210 giorni 0,75: la famiglia G è coerente (tutte e 10 positive, 0,37-0,98), ma quelle con la scelta del «migliore» (migliori 1 o 2 su 5) sono molto più deboli (0,37-0,61). Tutte hanno 3-7 anni negativi (2015, 2018 e 2022 quasi sempre) e rendimento sotto lo SPY.

### Anomalie e possibili errori di motore o dati
* **Controllo con l'apertura di Alpaca (richiesto dalle regole per la famiglia F) non eseguito**: `barre_alpaca` ha risposto 502 (Bad Gateway) per EWJ, EWG, EWH, EWU. Non l'ho aggirato. Resta il controllo su Yahoo: quota di giorni con volume sotto 1.000 azioni (EWJ 0,2%, EWH 0,5%, EWS 1,0%, EWM 2,1%; europei: EWG 0,7%, EWU 2,6%, EWI 4,4%, EWP 5,6%, EWN 6,5%, EWD 7,7%, EWO 8,3%, EWK 10,9%; tabella sotto).
* **Famiglia F, due fatti da leggere insieme**: (1) il segno: dopo un giorno di SPY in salita, la notte seguente EWJ ha in media −5,8 punti base e dopo un giorno di discesa +6,3 (correlazione −0,08): «rend_spy» pura perde anche senza costi (Sharpe senza costi fino a −0,8); (2) «rend_spy_meno_fondo» (compro quando SPY ha fatto meglio del fondo) ha Sharpe senza costi fino a +1,49 (europa10, soglia 1%, pari) e +1,26 (europa10, soglia 0, pari) ma il costo (1,5-10,8 punti base al giorno) lo azzera. Il guadagno senza costi può essere in parte un effetto del prezzo di chiusura e di apertura dei fondi (acquisto al prezzo «denaro» e vendita al «lettera»: rimbalzo fra chiusura e apertura), non una reazione vera alla notte. Non verificato (manca il controllo Alpaca).
* Costo medio al giorno: G e K sotto 0,05 punti base, A-D 0,3-1,4, F 1,5-10,8 punti base. La famiglia F con scarto 0,05% per lato (come dicono le regole) è molto sfavorita: è l'idea con la probabilità più bassa, come dicono le regole.
* Volume a zero (prezzi dell'ultimo scambio, tenuti): EWK 258 giorni, EWO 250, EWD 123, EWN 114, EWP 111, EWC 104, EWL 61, EWU 59 (tabella sotto). Lo scarto 0,05% è probabilmente ottimista per EWK, EWO, EWD, EWN, EWP. Non ci sono giorni senza prezzo dopo la nascita (conteggio 0 per tutti i 21 fondi).
* Nessun errore di motore trovato: costi a mano, deriva dei pesi, nessuno sguardo nel futuro (stessa serie con dati troncati e interi) verificati dai test. Prezzi di SPY prima del 18 marzo 1996 non usati.
* **Limite del confronto con SPY**: contanti a zero e senza tasso senza rischio; le varianti che stanno spesso fuori mercato (B, E, G) risultano meno rischiose ma con rendimento inferiore: per tutte l'eccesso su SPY è negativo (da −0,8% a −53% l'anno).

Giorni mancanti e volumi per fondo:

| Fondo | Prima data | Giorni | Senza prezzo dopo la nascita | Volume zero | Volume sotto 1.000 | Quota volume sotto 1.000 |
|---|---|---|---|---|---|---|
| EWA | 1996-03-18 | 7247 | 0 | 20 | 101 | 1.4% |
| EWC | 1996-03-18 | 7247 | 0 | 104 | 311 | 4.3% |
| EWD | 1996-03-18 | 7247 | 0 | 123 | 555 | 7.7% |
| EWG | 1996-03-18 | 7247 | 0 | 9 | 50 | 0.7% |
| EWH | 1996-03-18 | 7247 | 0 | 6 | 33 | 0.5% |
| EWI | 1996-03-18 | 7247 | 0 | 32 | 322 | 4.4% |
| EWJ | 1996-03-18 | 7247 | 0 | 0 | 17 | 0.2% |
| EWK | 1996-03-18 | 7247 | 0 | 258 | 793 | 10.9% |
| EWL | 1996-03-18 | 7247 | 0 | 61 | 208 | 2.9% |
| EWM | 1996-03-18 | 7247 | 0 | 5 | 149 | 2.1% |
| EWN | 1996-03-18 | 7247 | 0 | 114 | 468 | 6.5% |
| EWO | 1996-03-18 | 7247 | 0 | 250 | 604 | 8.3% |
| EWP | 1996-03-18 | 7247 | 0 | 111 | 408 | 5.6% |
| EWQ | 1996-03-18 | 7247 | 0 | 27 | 133 | 1.8% |
| EWS | 1996-03-18 | 7247 | 0 | 2 | 70 | 1.0% |
| EWU | 1996-03-18 | 7247 | 0 | 59 | 186 | 2.6% |
| EWW | 1996-03-18 | 7247 | 0 | 11 | 81 | 1.1% |
| SPY | 1996-03-18 | 7247 | 0 | 0 | 0 | 0.0% |
| TLT | 2002-07-30 | 5645 | 0 | 0 | 0 | 0.0% |
| IEF | 2002-07-30 | 5645 | 0 | 0 | 0 | 0.0% |
| GLD | 2004-11-18 | 5063 | 0 | 0 | 0 | 0.0% |

### Varianti non previste che proporrei (non eseguite)
* Famiglia F con il **segno rovesciato** (compro dopo un giorno di SPY in discesa, vendo dopo una salita) e con **altre uscite** (apertura contro mezzogiorno): una prova nuova, e solo con un controllo dell'apertura su un'altra fonte, perché il guadagno senza costi potrebbe essere un effetto dei prezzi «denaro e lettera»; con 0,05% per lato resta comunque in salita.
* Per G e K: un tasso senza rischio per i contanti e uno **scarto tipo ETF più realistico** (0,01% è già basso); e, se si vuole una prova nuova solo su «inverso della volatilità» con più classi (azioni americane, obbligazioni lunghe e corte, oro, paesi) e lunghezze 21, 63, 126, 252: sono poche celle, quindi sconto piccolo; va scritta come prova nuova con le sue regole **prima**, sapendo che nasce dal risultato di questa (si dichiara) e che il periodo chiuso non si guarda.
* Lettura alternativa del mese della stagione (punto 9 della verifica) e ordine un giorno dopo (punto 1): non cambiano le conclusioni in modo plausibile (le varianti E sono sotto 0,6), ma sono varianti non previste.

### Domande aperte
1. **Giorno dell'ordine mensile** (VERIFICA punto 1): ho letto «segnale con la chiusura dell'ultimo giorno del mese prima, ordine alla chiusura del primo giorno di borsa del mese». Se Alessio voleva un giorno in più di ritardo, le serie cambiano di poco ma vanno rifatte.
2. **Stagione (E)**: ho usato il mese che si sta per tenere (non quello del giorno del segnale). Va bene?
3. **Famiglia G dal 2004-11-19 più la finestra per tutte** (anche per doppio slancio, che usa solo IEF dal 2002): lettura alla lettera di «G dal 2004-11-19 più la finestra». Va bene?
4. **Sconto**: ho preso come ufficiale N = 102 con V simmetrica (varianti con |t| fino a 3). Le regole dicono anche «10 famiglie»: riportato accanto (0 candidate in tutti e quattro i modi), ma l'ufficiale è una scelta mia.
5. **Controllo dell'apertura con Alpaca** non fatto (errore 502 del servizio): va rifatto quando il servizio risponde, per la sola famiglia F, se si vuole tenere aperta quella strada.
6. Nessuna variante tocca mai «ogni anno positivo» (minimo 3 anni negativi): conferma o smentita su un'asticella così stretta per strategie che stanno in mercato per intero? (Lo dico perché `CONTROLLO_ESAME.md` mostra che l'asticella boccia anche strategie vere; qui non cambia niente: anche senza la condizione degli anni, nessuna supera lo sconto.)

### Letture delle regole che ho dovuto scegliere
Le 22 voci di `VERIFICA.md`; le più importanti: ordine mensile (1), stagione (9), «pari» della famiglia B come ±1/17 e ±100% su SPY (8), pesi lasciati andare fra ribilanci (11), famiglia F con guadagno assegnato al giorno t+1 e pesi 1/n (13), famiglia G da 2004-11-19 più la finestra (14), esposizione di K con ribilancio mensile (15), sconto ufficiale N = 102 con V simmetrica (18), beta decisivo solo per le «pari» fuori dalla famiglia B (19).
