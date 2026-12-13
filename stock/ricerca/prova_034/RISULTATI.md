# Prova 34: risultati (periodo 2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)

Varianti calcolate 18, fallite 0. Registro: `varianti.csv`. Letture delle regole: `VERIFICA.md`. Codice non committato al momento del calcolo.

SPY comprato e tenuto (stessi giorni, chiusura corretta): Sharpe 0.60, rendimento composto annuo 10.6%, discesa massima -51.9%. Sconto: N = 18, dispersione degli Sharpe 0.265, soglia dello Sharpe di confronto 0.49.

## Tabella delle 18 varianti (ordine di Sharpe)

| variante | Sharpe | annuo composto | discesa max | t robusto | p sconto | p batte SPY | anni non pos. | beta | corr SPY | giorni lungo/corto | cambi/anno | Sharpe senza costi | costo bp/giorno | candidata |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B premio|R=10|positivo|lungo_o_fuori | 0.89 | 13.6% | -28.4% | 4.33 | 0.97 | 0.92 | 2008,2018 | 0.63 | 0.79 | 3598/0 | 18.1 | 0.90 | 0.08 | no |
| A termine|soglia=0.95|lungo_o_fuori | 0.82 | 9.2% | -33.2% | 3.34 | 0.91 | 0.81 | 2008,2015,2022 | 0.33 | 0.58 | 3232/0 | 21.4 | 0.84 | 0.09 | no |
| B premio|R=10|positivo|lungo_o_corto | 0.80 | 15.0% | -35.6% | 3.67 | 0.92 | 0.82 | 2015,2018 | 0.25 | 0.25 | 3598/681 | 18.1 | 0.82 | 0.18 | no |
| B premio|R=21|positivo|lungo_o_fuori | 0.71 | 10.9% | -29.1% | 3.31 | 0.85 | 0.69 | 2008,2011,2018,2022 | 0.67 | 0.82 | 3607/0 | 13.3 | 0.72 | 0.06 | no |
| C picco|X=0.1|T=5 | 0.69 | 5.9% | -16.7% | 3.44 | 0.83 | 0.66 | 2008,2010,2011,2020,2022 | 0.20 | 0.45 | 1054/0 | 14.9 | 0.71 | 0.07 | no |
| A termine|soglia=0.9|lungo_o_fuori | 0.67 | 5.3% | -16.6% | 2.84 | 0.78 | 0.61 | 2008,2011,2015,2022 | 0.17 | 0.41 | 2289/0 | 27.4 | 0.71 | 0.12 | no |
| B premio|R=10|sopra_mediana_252|lungo_o_fuori | 0.59 | 7.4% | -31.2% | 2.90 | 0.69 | 0.48 | 2008,2018 | 0.46 | 0.68 | 2006/0 | 38.1 | 0.62 | 0.17 | no |
| A termine|soglia=1.0|lungo_o_fuori | 0.57 | 7.5% | -34.3% | 2.44 | 0.64 | 0.45 | 2008,2011,2015,2018,2022 | 0.52 | 0.72 | 3840/0 | 14.1 | 0.59 | 0.06 | no |
| B premio|R=21|positivo|lungo_o_corto | 0.57 | 9.8% | -37.2% | 2.52 | 0.63 | 0.43 | 2011,2014,2020,2022 | 0.35 | 0.35 | 3607/672 | 13.3 | 0.58 | 0.14 | no |
| C picco|X=0.15|T=5 | 0.50 | 3.5% | -14.0% | 2.52 | 0.52 | 0.31 | 2008,2010,2011,2023 | 0.14 | 0.37 | 638/0 | 10.6 | 0.52 | 0.05 | no |
| B premio|R=21|sopra_mediana_252|lungo_o_fuori | 0.49 | 6.2% | -27.1% | 2.44 | 0.50 | 0.28 | 2014,2018,2022 | 0.51 | 0.72 | 2027/0 | 34.4 | 0.51 | 0.15 | no |
| C picco|X=0.1|T=1 | 0.43 | 2.5% | -12.5% | 2.21 | 0.38 | 0.19 | 2008,2010,2016,2018,2020,2022 | 0.09 | 0.31 | 414/0 | 23.1 | 0.47 | 0.10 | no |
| A termine|soglia=0.95|lungo_o_corto | 0.34 | 4.9% | -48.1% | 1.53 | 0.25 | 0.12 | 2015,2019,2022 | -0.33 | -0.33 | 3232/1047 | 21.4 | 0.37 | 0.22 | no |
| C picco|X=0.15|T=1 | 0.31 | 1.4% | -11.2% | 1.69 | 0.18 | 0.06 | 2008,2009,2010,2014,2018,2020,2022,2023 | 0.06 | 0.24 | 231/0 | 14.2 | 0.35 | 0.06 | no |
| A termine|soglia=1.0|lungo_o_corto | 0.22 | 2.4% | -44.5% | 0.99 | 0.11 | 0.04 | 2008,2011,2014,2015,2018,2022 | 0.03 | 0.03 | 3840/439 | 14.1 | 0.24 | 0.14 | no |
| B premio|R=10|sopra_mediana_252|lungo_o_corto | 0.19 | 1.9% | -37.9% | 0.86 | 0.10 | 0.03 | 2009,2013,2016,2018,2019,2021,2023 | -0.08 | -0.08 | 2006/2273 | 38.1 | 0.24 | 0.40 | no |
| B premio|R=21|sopra_mediana_252|lungo_o_corto | 0.09 | -0.2% | -64.9% | 0.38 | 0.04 | 0.01 | 2009,2013,2014,2016,2017,2018,2019,2020 | 0.03 | 0.03 | 2027/2252 | 34.4 | 0.13 | 0.36 | no |
| A termine|soglia=0.9|lungo_o_corto | -0.06 | -3.1% | -63.8% | -0.28 | 0.00 | 0.00 | 2009,2011,2013,2015,2019,2020,2021,2022,2023,2024 | -0.66 | -0.66 | 2289/1990 | 27.4 | -0.02 | 0.29 | no |

## Candidate secondo l'esame scritto prima: 0
nessuna

## Quali condizioni mancano (per variante)
* A termine|soglia=0.9|lungo_o_fuori: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* A termine|soglia=0.9|lungo_o_corto: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3; discesa minore dello SPY
* A termine|soglia=0.95|lungo_o_fuori: manca ogni anno positivo
* A termine|soglia=0.95|lungo_o_corto: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* A termine|soglia=1.0|lungo_o_fuori: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* A termine|soglia=1.0|lungo_o_corto: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* B premio|R=10|positivo|lungo_o_fuori: manca ogni anno positivo
* B premio|R=10|positivo|lungo_o_corto: manca ogni anno positivo
* B premio|R=10|sopra_mediana_252|lungo_o_fuori: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* B premio|R=10|sopra_mediana_252|lungo_o_corto: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* B premio|R=21|positivo|lungo_o_fuori: manca batte SPY>=0,80; ogni anno positivo
* B premio|R=21|positivo|lungo_o_corto: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* B premio|R=21|sopra_mediana_252|lungo_o_fuori: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* B premio|R=21|sopra_mediana_252|lungo_o_corto: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3; discesa minore dello SPY
* C picco|X=0.1|T=1: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* C picco|X=0.1|T=5: manca batte SPY>=0,80; ogni anno positivo
* C picco|X=0.15|T=1: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3
* C picco|X=0.15|T=5: manca sconto>=0,80; batte SPY>=0,80; ogni anno positivo; t>=3

## Distribuzione degli Sharpe delle 18
minimo -0.06, mediana 0.53, massimo 0.89, dispersione 0.265; sopra lo Sharpe dello SPY (0.60): 6 su 18.

## Famiglie per correlazione (numero NON ufficiale)
gruppi: 6; probabilità con le famiglie nella tabella JSON (`p_famiglie`).
* B premio|R=10|positivo|lungo_o_fuori: p con sconto N=18 0.97; p con le famiglie 1.00
* A termine|soglia=0.95|lungo_o_fuori: p con sconto N=18 0.91; p con le famiglie 0.98
* B premio|R=10|positivo|lungo_o_corto: p con sconto N=18 0.92; p con le famiglie 0.99

## Anni (rendimento composto netto) della variante di Sharpe più alto

B premio|R=10|positivo|lungo_o_fuori: 2008 -6.1%, 2009 18.8%, 2010 21.4%, 2011 6.8%, 2012 11.1%, 2013 21.0%, 2014 10.0%, 2015 0.8%, 2016 8.6%, 2017 19.4%, 2018 -3.4%, 2019 22.2%, 2020 32.5%, 2021 26.4%, 2022 0.1%, 2023 24.9%, 2024 27.2%

## Anomalie e possibili errori di dati o motore
Nessuna. Dati: VIX e VIX3M completi sui giorni dello SPY 2008-2024 (VERIFICA.md); VVIX non usato. Controlli di codice: `test_prova034_motore.py` (ritardo di due giorni, nessuno sguardo nel futuro,
tenuta con riavvio, costi di un giro). Un errore mio trovato dal test prima del lancio (le prime due posizioni della famiglia C restavano a zero per una finestra senza dato) è stato corretto prima di qualsiasi calcolo registrato.
Criterio «ogni anno positivo» con la media giornaliera di `esame.py` invece del composto: l'esito non cambia (nessuna variante lo passa in nessuno dei due modi; la variante migliore ha 2008 e 2018 negativi in entrambi).

## Esito secondo l'esame scritto prima
Nessuna candidata su 18. La migliore (B, R=10, premio positivo, lungo o fuori) passa tutto tranne «ogni anno positivo» (2008: -6,1%, 2018: -3,4%); con lo sconto N=18 p 0,97; con le famiglie (6 gruppi, non ufficiale) p 0,997.
Sensibilità: R=21 con la stessa regola scende a Sharpe 0,71 e t 3,31, p di battere lo SPY 0,69; le varianti «lungo o corto» sono quasi tutte peggiori delle «lungo o fuori» (il corto sullo SPY perde).

## Varianti non previste che proporrei (non eseguite)
Nessuna cercata sui risultati (sarebbe adattamento ai dati). Se la sessione principale vuole una regola nuova scritta prima, va fatta con regole proprie e conto delle prove separato.

## Domande aperte
1. Letture 1-3 e 8 di VERIFICA.md (chiusura corretta, ritardo di due giorni, storia prima del 2008, costi): ok o da cambiare prima di una eventuale riesecuzione?
2. «Ogni anno positivo» è una soglia molto severa per «lungo o fuori» (2008 crisi): la tiene la sessione principale com'è? (Non l'ho cambiata.)
