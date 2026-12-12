# Prova 18: la fabbrica dei segnali fra azioni, risultati (12 dicembre 2026)

## Riepilogo
* **Candidate: 0.** Esito secondo l'esame scritto prima: **non promettente** per tutte le 111 varianti calcolate (nessuna candidata).
* **Varianti calcolate: 111, fallite: 0.** Le regole dicono 129 (43 segnali × 3 tenute), ma i segnali scritti sono 37 (VERIFICA.md punto 1): 6 segnali non esistono nel testo e non li ho inventati. Per lo sconto del conto delle prove uso comunque N = 129.
* Lo Sharpe più alto netto è 0.38 (2 tendenza K252 S21 | H5); lo SPY tenuto sugli stessi giorni ha Sharpe circa 0.84. Sharpe netti: minimo -2.42, 25% -0.5, mediana -0.29, 75% -0.08, massimo 0.38; positivi 17 su 111; positivi senza costi 60.
* Tre varianti (la tendenza lunga 252-21, con tenute 1, 5 e 21) passano la probabilità senza sconto (0,81-0,89) ma non il resto: anni negativi (2018, 2021, 2023), t robusto sotto 1,3, probabilità con sconto 0,001, probabilità di battere lo SPY sotto 0,08.
* Non ho giudicato la credibilità.

## La prova come è scritta e scala di tempo
Regole: `stock/ricerca/prova_018/REGOLE.md` (commit d4f177e): 12 famiglie di segnali sui titoli dell'universo mensile delle 500 azioni più scambiate (Alpaca, 2016-2024, con le uscite dalla borsa), comprato il 10% più alto e venduto il 10% più basso, in pari, tenuta di 1, 5 o 21 giorni di borsa con portafogli sovrapposti, entrata e uscita alla chiusura. Costi 0,02% (primi 100) o 0,05% per lato sul valore cambiato, tassa SEC 0,00206% sulle vendite, prestito 3% l'anno. Scala di tempo: giorni di borsa, 252 l'anno. Esame: `prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) più lo sconto del conto delle prove (N = 129), ogni anno positivo, t robusto almeno 3, beta fra −0,3 e +0,3.

## Implementazione
* `fabbrica.py` (motore vettoriale giorni × titoli, riusabile), `segnali.py` (i 37 segnali), `conto.py` (sconto per le prove e famiglie per correlazione, adattati da `research/programma6/asticella.py` senza toccarlo), `prova.py` (la prova), `scrivi.py` (questo rapporto), `test_fabbrica.py` (10 test, tutti passati: nessuno sguardo nel futuro per ogni segnale vero e un segnale finto con il domani che viene scoperto; il motore non paga il segnale sulla barra stessa; portafogli sovrapposti a mano; costi sul valore cambiato con compensazione; costi alti fuori dai primi 100; uscita dalla borsa; classifica del 10%; meno di 50 ammessi).
* Commit di partenza: d4f177e; il codice della prova non è ancora committato (lo fa la sessione principale). Seme 18. Risultati in `risultati/` (`risultati.json`, `serie_nette.csv.gz`). Tempo di calcolo circa 70 secondi.

## Varianti provate
* Totale **111** (37 segnali × tenute 1, 5, 21); nessuna fallita. Registro: `stock/ricerca/prova_018/varianti.csv` (una riga per variante, in sola aggiunta, con ora, parametri, commit, seme, giorni, misure ed esito).
* Elenco dei segnali: rimbalzo K1-2-3-5-10; tendenza (21,0), (63,0), (126,21), (252,21); notte, giorno e notte meno giorno su K5-21-63-252; volatilità bassa K21-63; lotteria K21-63; asimmetria K63-252; volume insolito (1 giorno e 5 giorni); salto della notte (rimbalzo e continuazione); distanza dal massimo K63-252; stagione (mese e giorno della settimana); beta basso 252; combinazione semplice.

## Risultati
Tutte le varianti ordinate per Sharpe netto (Sharpe su 252 giorni; «prob. senza sconto» e «prob. con sconto» sono le probabilità che non sia fortuna; con sconto: N = 129, V di tutti gli Sharpe).

| variante | inizio | giorni | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. senza sconto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | Sharpe senza salti >100% | costo (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 tendenza K252 S21 | H5 | 2017-01-11 | 2006 | 0.38 | 5.3% | -29% | 1.22 | 0.89 | 0.001 | 0.07 | 2018,2021,2023 | -0.05 | 0.51 | 0.36 | 0.91 |
| 2 tendenza K252 S21 | H21 | 2017-02-03 | 1990 | 0.31 | 3.9% | -31% | 0.96 | 0.83 | 0.001 | 0.05 | 2017,2018,2021,2023 | -0.03 | 0.42 | 0.30 | 0.77 |
| 2 tendenza K252 S21 | H1 | 2017-01-05 | 2010 | 0.27 | 3.3% | -29% | 0.87 | 0.81 | 0.000 | 0.03 | 2018,2021,2023 | -0.05 | 0.45 | 0.25 | 1.25 |
| 6 asimmetria K252 | H1 | 2017-01-04 | 2011 | 0.16 | 1.1% | -20% | 0.51 | 0.70 | 0.000 | 0.01 | 2018,2020,2024 | +0.01 | 0.40 | 0.19 | 0.91 |
| 2 tendenza K126 S21 | H21 | 2016-08-04 | 2116 | 0.15 | 1.2% | -26% | 0.52 | 0.70 | 0.000 | 0.01 | 2016,2019,2021 | -0.05 | 0.28 | 0.15 | 0.81 |
| 12 combinazione | H21 | 2017-02-03 | 1990 | 0.15 | 1.1% | -27% | 0.46 | 0.68 | 0.000 | 0.01 | 2019,2020,2023 | -0.20 | 0.34 | 0.15 | 0.91 |
| 12 combinazione | H5 | 2017-01-11 | 2006 | 0.12 | 0.7% | -31% | 0.36 | 0.64 | 0.000 | 0.01 | 2017,2019,2020,2023 | -0.20 | 0.44 | 0.12 | 1.76 |
| 2 tendenza K126 S21 | H5 | 2016-07-13 | 2132 | 0.12 | 0.6% | -27% | 0.40 | 0.66 | 0.000 | 0.01 | 2016,2019,2023 | -0.08 | 0.27 | 0.09 | 1.02 |
| 6 asimmetria K63 | H21 | 2016-05-04 | 2180 | 0.10 | 0.4% | -19% | 0.30 | 0.62 | 0.000 | 0.01 | 2017,2018,2020,2023,2024 | -0.00 | 0.42 | 0.12 | 0.81 |
| 3 giorno K21 | H5 | 2016-04-12 | 2196 | 0.06 | -0.1% | -28% | 0.20 | 0.58 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.18 | 0.33 | 0.06 | 1.44 |
| 9 dal massimo K252 | H21 | 2017-02-01 | 1992 | 0.05 | -0.7% | -43% | 0.16 | 0.56 | 0.000 | 0.01 | 2019,2020,2023 | -0.40 | 0.17 | 0.06 | 0.84 |
| 1 rimbalzo K3 | H5 | 2016-04-12 | 2196 | 0.05 | -0.0% | -31% | 0.14 | 0.56 | 0.000 | 0.01 | 2016,2017,2018,2019,2021,2023 | +0.14 | 0.55 | 0.04 | 2.07 |
| 5 lotteria K21 | H21 | 2016-05-04 | 2180 | 0.04 | -0.5% | -41% | 0.12 | 0.55 | 0.000 | 0.01 | 2016,2020,2023,2024 | -0.36 | 0.19 | 0.06 | 0.91 |
| 6 asimmetria K252 | H5 | 2017-01-10 | 2007 | 0.02 | -0.2% | -18% | 0.07 | 0.53 | 0.000 | 0.01 | 2018,2020,2021,2023,2024 | -0.01 | 0.24 | 0.05 | 0.80 |
| 1 rimbalzo K5 | H5 | 2016-04-12 | 2196 | 0.02 | -0.5% | -32% | 0.04 | 0.52 | 0.000 | 0.01 | 2016,2017,2019,2021,2023,2024 | +0.16 | 0.45 | 0.01 | 2.12 |
| 5 lotteria K63 | H21 | 2016-05-04 | 2180 | 0.00 | -1.1% | -43% | 0.01 | 0.50 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.35 | 0.13 | 0.01 | 0.80 |
| 2 tendenza K126 S21 | H1 | 2016-07-07 | 2136 | 0.00 | -1.3% | -31% | 0.01 | 0.50 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023 | -0.08 | 0.23 | -0.02 | 1.48 |
| 6 asimmetria K63 | H5 | 2016-04-12 | 2196 | -0.02 | -0.4% | -23% | -0.07 | 0.47 | 0.000 | 0.00 | 2017,2018,2020,2023,2024 | +0.03 | 0.30 | 0.01 | 0.94 |
| 3 notte meno giorno K21 | H5 | 2016-04-12 | 2196 | -0.03 | -0.9% | -25% | -0.11 | 0.45 | 0.000 | 0.00 | 2016,2017,2018,2020,2024 | +0.11 | 0.30 | -0.04 | 1.41 |
| 10 stagione giorno settimana | H21 | 2016-11-02 | 2053 | -0.04 | -0.7% | -19% | -0.12 | 0.45 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023 | -0.04 | 0.19 | -0.06 | 0.76 |
| 6 asimmetria K252 | H21 | 2017-02-02 | 1991 | -0.04 | -0.7% | -22% | -0.11 | 0.46 | 0.000 | 0.01 | 2018,2020,2021,2023,2024 | -0.03 | 0.17 | -0.02 | 0.74 |
| 3 notte K252 | H21 | 2017-02-02 | 1991 | -0.06 | -1.6% | -32% | -0.16 | 0.44 | 0.000 | 0.00 | 2017,2018,2019,2023 | +0.01 | 0.09 | -0.07 | 0.75 |
| 4 vol bassa K21 | H21 | 2016-05-04 | 2180 | -0.07 | -2.7% | -51% | -0.20 | 0.42 | 0.000 | 0.00 | 2016,2017,2019,2020,2023 | -0.46 | 0.06 | -0.05 | 0.87 |
| 5 lotteria K63 | H5 | 2016-04-12 | 2196 | -0.07 | -2.2% | -43% | -0.20 | 0.42 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.36 | 0.08 | -0.05 | 0.89 |
| 3 notte K252 | H5 | 2017-01-10 | 2007 | -0.07 | -1.8% | -35% | -0.21 | 0.42 | 0.000 | 0.00 | 2017,2018,2019,2023 | -0.02 | 0.09 | -0.09 | 0.86 |
| 1 rimbalzo K10 | H21 | 2016-05-04 | 2180 | -0.07 | -1.0% | -20% | -0.26 | 0.40 | 0.000 | 0.00 | 2018,2020,2021,2022,2024 | +0.10 | 0.17 | -0.07 | 0.86 |
| 1 rimbalzo K5 | H21 | 2016-05-04 | 2180 | -0.07 | -0.7% | -16% | -0.25 | 0.40 | 0.000 | 0.00 | 2018,2020,2021,2022,2024 | +0.09 | 0.21 | -0.07 | 0.76 |
| 5 lotteria K63 | H1 | 2016-04-06 | 2200 | -0.08 | -2.4% | -43% | -0.24 | 0.40 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.36 | 0.08 | -0.06 | 1.01 |
| 9 dal massimo K63 | H21 | 2016-05-04 | 2180 | -0.08 | -2.5% | -44% | -0.25 | 0.40 | 0.000 | 0.00 | 2016,2019,2020,2023 | -0.37 | 0.06 | -0.07 | 0.89 |
| 1 rimbalzo K2 | H5 | 2016-04-12 | 2196 | -0.08 | -1.1% | -30% | -0.24 | 0.40 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023 | +0.12 | 0.48 | -0.09 | 2.02 |
| 3 giorno K5 | H5 | 2016-04-12 | 2196 | -0.09 | -1.6% | -33% | -0.24 | 0.41 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023,2024 | +0.14 | 0.38 | -0.09 | 2.11 |
| 4 vol bassa K63 | H21 | 2016-05-04 | 2180 | -0.10 | -3.6% | -52% | -0.29 | 0.39 | 0.000 | 0.00 | 2016,2017,2019,2020,2023,2024 | -0.49 | 0.00 | -0.08 | 0.76 |
| 9 dal massimo K252 | H5 | 2017-01-09 | 2008 | -0.11 | -4.0% | -49% | -0.35 | 0.36 | 0.000 | 0.00 | 2018,2019,2020,2023,2024 | -0.47 | 0.05 | -0.10 | 1.25 |
| 1 rimbalzo K10 | H5 | 2016-04-12 | 2196 | -0.12 | -2.5% | -31% | -0.45 | 0.33 | 0.000 | 0.00 | 2017,2019,2020,2021,2023,2024 | +0.19 | 0.20 | -0.13 | 1.74 |
| 6 asimmetria K63 | H1 | 2016-04-06 | 2200 | -0.13 | -1.3% | -29% | -0.43 | 0.33 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | +0.04 | 0.24 | -0.10 | 1.15 |
| 3 giorno K21 | H21 | 2016-05-04 | 2180 | -0.13 | -1.8% | -21% | -0.47 | 0.32 | 0.000 | 0.00 | 2017,2018,2021,2022,2024 | +0.11 | 0.10 | -0.12 | 0.94 |
| 1 rimbalzo K3 | H21 | 2016-05-04 | 2180 | -0.13 | -0.9% | -16% | -0.45 | 0.33 | 0.000 | 0.00 | 2017,2018,2020,2021,2022,2023,2024 | +0.08 | 0.19 | -0.13 | 0.70 |
| 3 notte K252 | H1 | 2017-01-04 | 2011 | -0.14 | -2.7% | -39% | -0.42 | 0.34 | 0.000 | 0.00 | 2017,2018,2019,2023 | -0.03 | 0.07 | -0.16 | 1.10 |
| 3 giorno K63 | H21 | 2016-05-04 | 2180 | -0.15 | -2.7% | -38% | -0.50 | 0.31 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2024 | +0.12 | 0.02 | -0.13 | 0.86 |
| 10 stagione giorno settimana | H5 | 2016-10-11 | 2069 | -0.15 | -1.7% | -21% | -0.49 | 0.31 | 0.000 | 0.00 | 2016,2018,2019,2021,2023 | -0.07 | 0.11 | -0.17 | 0.91 |
| 12 combinazione | H1 | 2017-01-05 | 2010 | -0.16 | -3.2% | -34% | -0.50 | 0.31 | 0.000 | 0.00 | 2017,2019,2020,2021,2023 | -0.18 | 0.40 | -0.16 | 3.22 |
| 4 vol bassa K21 | H5 | 2016-04-12 | 2196 | -0.19 | -5.1% | -53% | -0.58 | 0.28 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.51 | -0.04 | -0.17 | 1.12 |
| 3 giorno K21 | H1 | 2016-04-06 | 2200 | -0.19 | -3.5% | -37% | -0.65 | 0.26 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.21 | 0.26 | -0.20 | 2.48 |
| 3 giorno K5 | H21 | 2016-05-04 | 2180 | -0.19 | -1.4% | -18% | -0.67 | 0.25 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.09 | 0.11 | -0.19 | 0.77 |
| 2 tendenza K63 S0 | H21 | 2016-05-05 | 2179 | -0.19 | -4.0% | -42% | -0.67 | 0.25 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | -0.14 | -0.05 | -0.21 | 0.85 |
| 4 vol bassa K63 | H5 | 2016-04-12 | 2196 | -0.20 | -5.7% | -55% | -0.62 | 0.27 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.53 | -0.09 | -0.18 | 0.86 |
| 3 giorno K63 | H5 | 2016-04-12 | 2196 | -0.20 | -3.7% | -39% | -0.71 | 0.24 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | +0.16 | -0.00 | -0.19 | 1.12 |
| 3 notte meno giorno K21 | H21 | 2016-05-04 | 2180 | -0.20 | -2.0% | -21% | -0.72 | 0.24 | 0.000 | 0.00 | 2016,2017,2019,2024 | +0.07 | 0.07 | -0.19 | 0.94 |
| 4 vol bassa K63 | H1 | 2016-04-06 | 2200 | -0.22 | -6.1% | -54% | -0.69 | 0.25 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.54 | -0.09 | -0.20 | 1.05 |
| 5 lotteria K21 | H5 | 2016-04-12 | 2196 | -0.22 | -4.4% | -46% | -0.66 | 0.25 | 0.000 | 0.00 | 2017,2019,2020,2023,2024 | -0.36 | -0.02 | -0.20 | 1.20 |
| 1 rimbalzo K10 | H1 | 2016-04-06 | 2200 | -0.23 | -4.6% | -40% | -0.76 | 0.23 | 0.000 | 0.00 | 2016,2017,2019,2021,2023,2024 | +0.23 | 0.28 | -0.25 | 3.18 |
| 1 rimbalzo K2 | H21 | 2016-05-04 | 2180 | -0.25 | -1.2% | -14% | -0.87 | 0.19 | 0.000 | 0.00 | 2017,2018,2020,2021,2022,2023,2024 | +0.07 | 0.11 | -0.25 | 0.65 |
| 4 vol bassa K21 | H1 | 2016-04-06 | 2200 | -0.26 | -6.4% | -55% | -0.81 | 0.21 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.52 | -0.06 | -0.24 | 1.52 |
| 9 dal massimo K252 | H1 | 2017-01-03 | 2012 | -0.28 | -7.2% | -50% | -0.87 | 0.19 | 0.000 | 0.00 | 2017,2018,2019,2020,2023,2024 | -0.51 | 0.02 | -0.26 | 2.35 |
| 9 dal massimo K63 | H5 | 2016-04-12 | 2196 | -0.28 | -6.1% | -54% | -0.91 | 0.18 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.44 | -0.07 | -0.26 | 1.43 |
| 1 rimbalzo K1 | H5 | 2016-04-12 | 2196 | -0.29 | -2.2% | -28% | -0.97 | 0.17 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023 | +0.10 | 0.40 | -0.30 | 1.94 |
| 3 notte meno giorno K5 | H21 | 2016-05-04 | 2180 | -0.30 | -1.7% | -17% | -1.09 | 0.14 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.06 | 0.06 | -0.30 | 0.77 |
| 3 notte meno giorno K21 | H1 | 2016-04-06 | 2200 | -0.30 | -3.9% | -34% | -1.04 | 0.15 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2023,2024 | +0.12 | 0.22 | -0.31 | 2.36 |
| 3 giorno K63 | H1 | 2016-04-06 | 2200 | -0.31 | -5.3% | -45% | -1.10 | 0.14 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2024 | +0.19 | -0.01 | -0.30 | 1.73 |
| 3 notte meno giorno K5 | H5 | 2016-04-12 | 2196 | -0.32 | -3.5% | -31% | -0.96 | 0.17 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2023,2024 | +0.09 | 0.22 | -0.33 | 2.10 |
| 11 beta basso 252 | H21 | 2017-02-02 | 1991 | -0.33 | -8.0% | -54% | -1.05 | 0.15 | 0.000 | 0.00 | 2017,2019,2020,2021,2023,2024 | -0.61 | -0.24 | -0.33 | 0.71 |
| 2 tendenza K21 S0 | H21 | 2016-05-04 | 2180 | -0.33 | -4.3% | -41% | -1.25 | 0.11 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.12 | -0.13 | -0.36 | 0.93 |
| 8 salto rimbalzo | H5 | 2016-04-12 | 2196 | -0.33 | -2.0% | -25% | -1.06 | 0.15 | 0.000 | 0.00 | 2017,2018,2019,2021,2023 | +0.05 | 0.51 | -0.33 | 1.90 |
| 3 notte meno giorno K252 | H5 | 2017-01-10 | 2007 | -0.33 | -4.0% | -35% | -0.95 | 0.17 | 0.000 | 0.00 | 2017,2018,2019,2022,2023,2024 | +0.09 | -0.12 | -0.32 | 0.90 |
| 5 lotteria K21 | H1 | 2016-04-06 | 2200 | -0.34 | -6.3% | -47% | -1.06 | 0.14 | 0.000 | 0.00 | 2016,2017,2019,2020,2023,2024 | -0.36 | -0.10 | -0.32 | 1.49 |
| 3 notte meno giorno K63 | H5 | 2016-04-12 | 2196 | -0.35 | -4.1% | -37% | -1.19 | 0.12 | 0.000 | 0.00 | 2016,2017,2018,2019,2024 | +0.10 | -0.09 | -0.34 | 1.09 |
| 2 tendenza K63 S0 | H5 | 2016-04-13 | 2195 | -0.37 | -6.9% | -53% | -1.28 | 0.10 | 0.000 | 0.00 | 2016,2018,2019,2021,2022,2023,2024 | -0.19 | -0.19 | -0.39 | 1.10 |
| 11 beta basso 252 | H5 | 2017-01-10 | 2007 | -0.37 | -9.1% | -60% | -1.22 | 0.11 | 0.000 | 0.00 | 2017,2019,2020,2021,2023,2024 | -0.66 | -0.28 | -0.39 | 0.76 |
| 3 notte meno giorno K63 | H21 | 2016-05-04 | 2180 | -0.38 | -4.0% | -36% | -1.29 | 0.10 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | +0.08 | -0.15 | -0.36 | 0.85 |
| 10 stagione mese | H21 | 2018-02-01 | 1740 | -0.38 | -3.5% | -32% | -1.02 | 0.15 | 0.000 | 0.00 | 2018,2019,2021,2022,2023 | +0.11 | -0.10 | -0.40 | 0.92 |
| 8 salto continuazione | H21 | 2016-05-04 | 2180 | -0.39 | -1.1% | -12% | -1.34 | 0.09 | 0.000 | 0.00 | 2016,2017,2018,2020,2023,2024 | -0.02 | 0.13 | -0.38 | 0.60 |
| 3 notte meno giorno K252 | H21 | 2017-02-02 | 1991 | -0.40 | -4.5% | -34% | -1.15 | 0.13 | 0.000 | 0.00 | 2017,2018,2019,2022,2023,2024 | +0.08 | -0.21 | -0.38 | 0.77 |
| 11 beta basso 252 | H1 | 2017-01-04 | 2011 | -0.41 | -9.8% | -62% | -1.34 | 0.09 | 0.000 | 0.00 | 2017,2019,2020,2021,2023,2024 | -0.68 | -0.30 | -0.42 | 0.89 |
| 3 notte K21 | H21 | 2016-05-04 | 2180 | -0.42 | -4.0% | -32% | -1.43 | 0.07 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.04 | -0.15 | -0.44 | 0.93 |
| 3 notte K63 | H21 | 2016-05-04 | 2180 | -0.42 | -5.2% | -39% | -1.49 | 0.07 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2023,2024 | -0.03 | -0.23 | -0.43 | 0.83 |
| 1 rimbalzo K1 | H21 | 2016-05-04 | 2180 | -0.42 | -1.5% | -14% | -1.48 | 0.07 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | +0.06 | 0.01 | -0.43 | 0.60 |
| 2 tendenza K63 S0 | H1 | 2016-04-07 | 2199 | -0.44 | -8.1% | -59% | -1.54 | 0.06 | 0.000 | 0.00 | 2016,2018,2019,2020,2021,2022,2023,2024 | -0.22 | -0.18 | -0.46 | 1.67 |
| 3 notte meno giorno K63 | H1 | 2016-04-06 | 2200 | -0.44 | -5.2% | -39% | -1.54 | 0.06 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2024 | +0.12 | -0.06 | -0.43 | 1.65 |
| 9 dal massimo K63 | H1 | 2016-04-06 | 2200 | -0.45 | -9.3% | -59% | -1.50 | 0.06 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.48 | -0.05 | -0.44 | 2.93 |
| 3 notte meno giorno K252 | H1 | 2017-01-04 | 2011 | -0.46 | -5.4% | -39% | -1.35 | 0.09 | 0.000 | 0.00 | 2017,2018,2019,2022,2023,2024 | +0.10 | -0.18 | -0.45 | 1.21 |
| 10 stagione mese | H5 | 2018-01-09 | 1756 | -0.49 | -4.9% | -35% | -1.44 | 0.08 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.11 | -0.22 | -0.50 | 0.99 |
| 3 giorno K252 | H21 | 2017-02-01 | 1992 | -0.49 | -8.1% | -50% | -1.61 | 0.06 | 0.000 | 0.00 | 2017,2018,2019,2020,2022,2023,2024 | +0.10 | -0.36 | -0.47 | 0.77 |
| 1 rimbalzo K5 | H1 | 2016-04-06 | 2200 | -0.50 | -8.3% | -56% | -1.71 | 0.05 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | +0.20 | 0.19 | -0.51 | 4.18 |
| 3 notte K63 | H5 | 2016-04-12 | 2196 | -0.50 | -6.3% | -47% | -1.74 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.07 | -0.28 | -0.51 | 1.04 |
| 3 giorno K252 | H5 | 2017-01-09 | 2008 | -0.51 | -8.6% | -52% | -1.63 | 0.06 | 0.000 | 0.00 | 2017,2018,2019,2020,2022,2023,2024 | +0.13 | -0.36 | -0.49 | 0.91 |
| 10 stagione mese | H1 | 2018-01-03 | 1760 | -0.53 | -5.5% | -37% | -1.53 | 0.06 | 0.000 | 0.00 | 2018,2019,2021,2022,2023,2024 | +0.11 | -0.26 | -0.53 | 1.06 |
| 3 notte K21 | H5 | 2016-04-12 | 2196 | -0.53 | -6.0% | -43% | -1.74 | 0.04 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.08 | -0.22 | -0.56 | 1.35 |
| 3 notte K5 | H21 | 2016-05-04 | 2180 | -0.54 | -3.0% | -24% | -1.84 | 0.03 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2023,2024 | -0.04 | -0.18 | -0.55 | 0.77 |
| 3 giorno K252 | H1 | 2017-01-03 | 2012 | -0.54 | -9.3% | -55% | -1.74 | 0.04 | 0.000 | 0.00 | 2017,2018,2019,2020,2021,2022,2023,2024 | +0.15 | -0.35 | -0.53 | 1.24 |
| 2 tendenza K21 S0 | H5 | 2016-04-12 | 2196 | -0.59 | -9.0% | -62% | -2.08 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.20 | -0.34 | -0.61 | 1.42 |
| 3 notte K63 | H1 | 2016-04-06 | 2200 | -0.59 | -7.5% | -53% | -2.15 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.08 | -0.29 | -0.60 | 1.45 |
| 3 notte K21 | H1 | 2016-04-06 | 2200 | -0.60 | -7.1% | -49% | -2.03 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2023,2024 | -0.10 | -0.14 | -0.62 | 2.08 |
| 3 giorno K5 | H1 | 2016-04-06 | 2200 | -0.65 | -9.4% | -59% | -2.15 | 0.02 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.18 | 0.12 | -0.66 | 4.28 |
| 8 salto rimbalzo | H21 | 2016-05-04 | 2180 | -0.67 | -2.0% | -20% | -2.33 | 0.01 | 0.000 | 0.00 | 2018,2019,2020,2021,2022,2023,2024 | +0.02 | -0.15 | -0.67 | 0.60 |
| 2 tendenza K21 S0 | H1 | 2016-04-06 | 2200 | -0.70 | -11.2% | -69% | -2.48 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.24 | -0.31 | -0.71 | 2.38 |
| 1 rimbalzo K3 | H1 | 2016-04-06 | 2200 | -0.81 | -12.2% | -70% | -2.63 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.17 | 0.06 | -0.80 | 5.20 |
| 3 notte K5 | H5 | 2016-04-12 | 2196 | -0.88 | -8.3% | -54% | -2.48 | 0.01 | 0.000 | 0.00 | 2016,2017,2018,2020,2022,2023,2024 | -0.08 | -0.33 | -0.88 | 2.08 |
| 7 volume insolito 5g | H21 | 2016-05-04 | 2180 | -1.06 | -1.9% | -15% | -3.89 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.03 | -0.26 | -1.08 | 0.59 |
| 7 volume insolito 1g | H21 | 2016-05-04 | 2180 | -1.09 | -2.3% | -19% | -3.99 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.02 | -0.35 | -1.10 | 0.62 |
| 3 notte meno giorno K5 | H1 | 2016-04-06 | 2200 | -1.15 | -13.0% | -72% | -3.88 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.11 | -0.26 | -1.16 | 4.17 |
| 3 notte K5 | H1 | 2016-04-06 | 2200 | -1.18 | -13.7% | -73% | -4.30 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | -0.11 | -0.39 | -1.18 | 3.80 |
| 8 salto continuazione | H5 | 2016-04-12 | 2196 | -1.38 | -7.6% | -50% | -4.37 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2020,2021,2022,2023,2024 | -0.05 | -0.54 | -1.38 | 1.90 |
| 1 rimbalzo K2 | H1 | 2016-04-06 | 2200 | -1.38 | -18.2% | -83% | -5.19 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.16 | -0.28 | -1.37 | 6.17 |
| 7 volume insolito 5g | H5 | 2016-04-12 | 2196 | -1.49 | -5.6% | -40% | -5.37 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.04 | -0.31 | -1.48 | 1.81 |
| 8 salto rimbalzo | H1 | 2016-04-06 | 2200 | -1.53 | -18.3% | -83% | -5.05 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.05 | 0.05 | -1.54 | 8.08 |
| 10 stagione giorno settimana | H1 | 2016-10-05 | 2073 | -1.65 | -18.5% | -82% | -5.46 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.05 | 0.02 | -1.67 | 8.08 |
| 8 salto continuazione | H1 | 2016-04-06 | 2200 | -1.68 | -19.9% | -86% | -5.55 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.05 | -0.12 | -1.67 | 8.08 |
| 7 volume insolito 1g | H5 | 2016-04-12 | 2196 | -1.74 | -7.3% | -48% | -5.89 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.04 | -0.61 | -1.72 | 1.95 |
| 1 rimbalzo K1 | H1 | 2016-04-06 | 2200 | -1.85 | -23.1% | -90% | -6.07 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | +0.12 | -0.36 | -1.85 | 8.27 |
| 7 volume insolito 5g | H1 | 2016-04-06 | 2200 | -1.98 | -15.0% | -76% | -6.48 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2021,2022,2023,2024 | -0.08 | 0.04 | -1.98 | 6.57 |
| 7 volume insolito 1g | H1 | 2016-04-06 | 2200 | -2.42 | -19.3% | -85% | -8.05 | 0.00 | 0.000 | 0.00 | 2016,2017,2018,2019,2020,2021,2022,2023,2024 | -0.08 | -0.26 | -2.41 | 7.62 |

### Distribuzione degli Sharpe netti (quanto ci si aspetta dal caso)
Percentili 0/10/25/50/75/90/100: [-2.42, -1.15, -0.5, -0.29, -0.08, 0.05, 0.38]. Media -0.40, deviazione 0.51. Con 111 prove e questa dispersione, lo Sharpe annuo che serve per valere come «non fortuna» con N = 129 è circa **1.34** (soglia dello sconto, prima ancora della lunghezza della serie); il massimo trovato è 0.38. La dispersione è larga soprattutto perché molti segnali perdono (volume insolito da −1,1 a −2,4, salto con continuazione fino a −1,7): per questo V è alta e lo sconto severo. Senza lo sconto resterebbero comunque fuori dall'esame tutte (anni negativi, t robusto sotto 3).
Conto accanto, non ufficiale: con N = 111 la miglior probabilità con sconto è 0.002; con il metodo a famiglie (14 gruppi per correlazione, V simmetrica su 9 gruppi) la miglior probabilità è 0.502. Candidate sul periodo comune 2018-2024 (solo informativo): 0.

### Le prime 10 per Sharpe netto
| variante | inizio | giorni | Sharpe | rendimento annuo composto | discesa più grande | t robusto | prob. senza sconto | prob. con sconto | prob. di battere lo SPY | anni non positivi | beta | Sharpe senza costi | Sharpe senza salti >100% | costo (punti base al giorno) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 tendenza K252 S21 | H5 | 2017-01-11 | 2006 | 0.38 | 5.3% | -29% | 1.22 | 0.89 | 0.001 | 0.07 | 2018,2021,2023 | -0.05 | 0.51 | 0.36 | 0.91 |
| 2 tendenza K252 S21 | H21 | 2017-02-03 | 1990 | 0.31 | 3.9% | -31% | 0.96 | 0.83 | 0.001 | 0.05 | 2017,2018,2021,2023 | -0.03 | 0.42 | 0.30 | 0.77 |
| 2 tendenza K252 S21 | H1 | 2017-01-05 | 2010 | 0.27 | 3.3% | -29% | 0.87 | 0.81 | 0.000 | 0.03 | 2018,2021,2023 | -0.05 | 0.45 | 0.25 | 1.25 |
| 6 asimmetria K252 | H1 | 2017-01-04 | 2011 | 0.16 | 1.1% | -20% | 0.51 | 0.70 | 0.000 | 0.01 | 2018,2020,2024 | +0.01 | 0.40 | 0.19 | 0.91 |
| 2 tendenza K126 S21 | H21 | 2016-08-04 | 2116 | 0.15 | 1.2% | -26% | 0.52 | 0.70 | 0.000 | 0.01 | 2016,2019,2021 | -0.05 | 0.28 | 0.15 | 0.81 |
| 12 combinazione | H21 | 2017-02-03 | 1990 | 0.15 | 1.1% | -27% | 0.46 | 0.68 | 0.000 | 0.01 | 2019,2020,2023 | -0.20 | 0.34 | 0.15 | 0.91 |
| 12 combinazione | H5 | 2017-01-11 | 2006 | 0.12 | 0.7% | -31% | 0.36 | 0.64 | 0.000 | 0.01 | 2017,2019,2020,2023 | -0.20 | 0.44 | 0.12 | 1.76 |
| 2 tendenza K126 S21 | H5 | 2016-07-13 | 2132 | 0.12 | 0.6% | -27% | 0.40 | 0.66 | 0.000 | 0.01 | 2016,2019,2023 | -0.08 | 0.27 | 0.09 | 1.02 |
| 6 asimmetria K63 | H21 | 2016-05-04 | 2180 | 0.10 | 0.4% | -19% | 0.30 | 0.62 | 0.000 | 0.01 | 2017,2018,2020,2023,2024 | -0.00 | 0.42 | 0.12 | 0.81 |
| 3 giorno K21 | H5 | 2016-04-12 | 2196 | 0.06 | -0.1% | -28% | 0.20 | 0.58 | 0.000 | 0.00 | 2017,2018,2020,2021,2023,2024 | +0.18 | 0.33 | 0.06 | 1.44 |

### Candidate
Nessuna.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore: **2 tendenza K252 S21 | H5**, Sharpe 0.38, rendimento annuo composto 5.3%, discesa più grande -29%, t robusto 1.22, anni non positivi [2018, 2021, 2023], beta -0.05, costo 0.91 punti base al giorno, Sharpe senza costi 0.51. Le vicine: la tendenza 252-21 è positiva in tutte e tre le tenute (0.27, 0.38, 0.31 con tenuta 1, 5, 21); la 126-21 è debole (0.00, 0.12, 0.15); le finestre corte 63 e 21 sono negative (-0.19 e -0.33 con tenuta 21). Il risultato tiene solo sulla tendenza lunga che salta l'ultimo mese, ma con Sharpe 0,3-0,4 (lo SPY tenuto ne ha circa 0,84) e tre o quattro anni su nove non positivi.

## Anomalie e possibili errori di motore o dati
* **Il numero dei segnali.** 37 segnali scritti, non 43 (111 varianti, non 129): vedi sopra e VERIFICA.md punto 1.
* **Rendimenti assurdi nei dati** (241 giorni-titolo con rendimento sopra +100%, fino a +52.600%, probabilmente simboli riusati dopo un fallimento o nomi con pochi scambi; per esempio GPOR 18/05/2021, AQB 2017, ERNA 2016, LINE 2024). Non corretti. Sensibilità: azzerando i salti sopra 100% lo Sharpe cambia al massimo di 0,03 (media 0,01), quindi nessun risultato dipende da loro.
* **Compensazione dei titoli.** Con tenute lunghe lo stesso titolo lungo in una parte e corto in un'altra si compensa (e non si pagano i costi): il lordo medio tenuto scende a circa 0,83 con tenuta 21 e 0,92 con tenuta 5 (1,0 con tenuta 1). È la lettura di «sul valore cambiato»; non cambia lo Sharpe, ma rende più piccolo il rendimento in valore.
* Costi: il costo medio va da 0.59 a 8.27 punti base al giorno (mediana 1.09); 60 varianti su 111 sono positive senza costi, 17 dopo i costi.
* Entrata alla chiusura di t con segnale di t (limite scritto nelle regole): per i segnali di un solo giorno (rimbalzo K1, salto della notte, volume insolito) la perdita netta potrebbe essere in parte un artefatto dell'ipotesi, ma peggiorerebbe, non migliorerebbe.
* Il motore e i dati: niente errori trovati; il motore è nuovo (test piccoli passati, ma nessun confronto con un secondo motore indipendente). `pann.ammessi` è 0 nel primo mese (l'universo parte da febbraio 2016).

## Varianti non previste che proporrei (non eseguite)
* I 6 segnali che mancano per arrivare a 43: vanno scritti.
* Stagione con il mese e il giorno della settimana **del giorno che si guadagna** (t+1), non di t.
* La tendenza lunga 252-21 (l'unica famiglia debole ma positiva) ripulita dal beta o dal settore, e su un universo di 1000 titoli.
* Entrata all'apertura del giorno dopo, con il segnale della chiusura di t (più realistica).
* Quota più stretta (5%) o più larga (20%) per i segnali di tendenza; ribilanciamento con peso uguale al capitale.

## Domande aperte
1. Quali sono i 6 segnali mancanti (43 contro 37)? Vanno scritti prima di rifare il conto con 129 varianti.
2. N = 129 con V di 111 Sharpe è la lettura che ho scelto (più severa); con N = 111 o con le famiglie nessuna cambia l'esito (nessuna candidata in nessuno dei due conti).
3. La stagione si riferisce al giorno t (lettura alla lettera) o al giorno guadagnato?
4. Va bene che i titoli opposti in cohorti diverse si compensino (lordo sotto 100% con tenuta lunga)?

## Le letture delle regole che ho dovuto scegliere
Elencate in `VERIFICA.md` (24 punti): numero dei segnali, finestra inclusiva della tendenza, denominatore e segno del volume insolito, stagione riferita al giorno t, k = 10% arrotondato per difetto con parità a seme fisso, ammessi, compensazione dei costi, classe dei costi dal mese prima, prestito sui giorni di calendario, ultima chiusura per le uscite, periodo di ogni variante (dal primo segnale più H giorni), N = 129 e V di tutte, beta della variante sullo SPY, candidata.
