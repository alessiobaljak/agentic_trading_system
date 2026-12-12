# Prova 1: la notte su SPY e QQQ, risultati (periodo di sviluppo, fino al 31 dicembre 2024)

Codice: `scarica.py`, `esame.py`, `prova.py`, `scrivi.py` in questa cartella; numeri completi in `risultati/risultati.json`; registro delle varianti `varianti.csv`. Non giudico la credibilità: scrivo i numeri e l'esame delle regole. Famiglie = 1: nessuno sconto per il numero delle prove (probabilità = Sharpe contro zero sui giorni efficaci). Sharpe su 252 giorni, senza togliere il tasso senza rischio (come nelle prove crypto).

## Esito secondo l'esame delle regole (con i costi)
* 1 SPY: NON PASSA: anni non positivi 2001,2002,2008,2015,2016,2022; t robusto 2.66 sotto 3; confronto con lo SPY tenuto: Sharpe NON più alto
* 2 QQQ: NON PASSA: anni non positivi 2001,2002,2008,2011,2016,2022; confronto con lo SPY tenuto: Sharpe più alto
* 3 meta SPY meta QQQ: NON PASSA: anni non positivi 2001,2002,2008,2011,2016,2022; t robusto 2.45 sotto 3; confronto con lo SPY tenuto: Sharpe NON più alto

## Tabella (ogni variante, con e senza costi; rendimento annuo composto)

| Variante | Costi | Giorni | Rend. annuo | Sharpe | Discesa max | t robusto (20 rit.) | t robusto (65 rit.) | Prob. non fortuna | Guad. medio/notte | Giorni in guadagno | Anni non positivi |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 SPY | con costi | 8037 | 4.10% | 0.43 | -39.53% | 2.66 | 2.62 | 0.995 | 0.0182% | 53.88% | 2001,2002,2008,2015,2016,2022 |
| 1 SPY | senza costi | 8037 | 10.05% | 0.96 | -32.79% | 5.89 | 5.79 | 1.000 | 0.0402% | 56.25% | 2001,2002,2008,2016,2022 |
| 2 QQQ | con costi | 6495 | 7.60% | 0.59 | -39.59% | 3.17 | 3.03 | 0.999 | 0.0331% | 54.13% | 2001,2002,2008,2011,2016,2022 |
| 2 QQQ | senza costi | 6495 | 13.75% | 0.97 | -33.54% | 5.27 | 5.04 | 1.000 | 0.0552% | 55.89% | 2001,2002,2008,2016,2022 |
| 3 meta SPY meta QQQ | con costi | 6495 | 4.84% | 0.45 | -39.06% | 2.45 | 2.40 | 0.992 | 0.0218% | 53.81% | 2001,2002,2008,2011,2016,2022 |
| 3 meta SPY meta QQQ | senza costi | 6495 | 10.83% | 0.90 | -32.29% | 4.94 | 4.83 | 1.000 | 0.0438% | 55.81% | 2001,2002,2008,2016,2022 |

## Confronto con lo SPY comprato e tenuto (stessi giorni)

| Variante | Sharpe variante (con costi) | Sharpe SPY | Rend. SPY | Discesa SPY | Prob. di battere lo SPY (con costi) |
|---|---|---|---|---|---|
| 1 SPY | 0.43 | 0.63 | 10.46% | -55.19% | 0.120 |
| 2 QQQ | 0.59 | 0.49 | 7.96% | -55.19% | 0.690 |
| 3 meta SPY meta QQQ | 0.45 | 0.49 | 7.96% | -55.19% | 0.399 |

## Il giorno (per confronto: dall'apertura alla chiusura, senza costi)

* 1 SPY: annuo composto 0.38%, Sharpe 0.10, discesa max -68.49%
* 2 QQQ: annuo composto -3.26%, Sharpe -0.03, discesa max -88.13%
* 3 meta SPY meta QQQ: annuo composto -1.37%, Sharpe 0.02, discesa max -77.68%

## Gli ultimi 5 anni (2020-2024) a parte

| Variante | Costi | Rend. annuo | Sharpe | Discesa max | Sharpe SPY tenuto | Rend. SPY |
|---|---|---|---|---|---|---|
| 1 SPY | con costi | 3.00% | 0.28 | -29.81% | 0.75 | 14.48% |
| 1 SPY | senza costi | 8.88% | 0.68 | -29.41% | 0.75 | 14.48% |
| 2 QQQ | con costi | 5.29% | 0.41 | -31.26% | 0.75 | 14.48% |
| 2 QQQ | senza costi | 11.31% | 0.76 | -27.43% | 0.75 | 14.48% |
| 3 meta SPY meta QQQ | con costi | 4.18% | 0.35 | -28.82% | 0.75 | 14.48% |
| 3 meta SPY meta QQQ | senza costi | 10.13% | 0.73 | -28.42% | 0.75 | 14.48% |

## Anni uno per uno (rendimento composto dell'anno, con costi)

| Anno | 1 SPY | 2 QQQ | 3 meta SPY meta QQQ |
|---|---|---|---|
| 1993 | 8.05% | - | - |
| 1994 | 2.93% | - | - |
| 1995 | 1.57% | - | - |
| 1996 | 13.16% | - | - |
| 1997 | 26.45% | - | - |
| 1998 | 21.25% | - | - |
| 1999 | 37.57% | 85.06% | 52.64% |
| 2000 | 19.80% | 36.92% | 28.53% |
| 2001 | -18.47% | -10.40% | -14.24% |
| 2002 | -14.63% | -19.69% | -17.07% |
| 2003 | 1.36% | 19.26% | 9.99% |
| 2004 | 0.70% | 9.65% | 5.10% |
| 2005 | 9.75% | 10.80% | 10.28% |
| 2006 | 4.22% | 1.32% | 2.78% |
| 2007 | 9.10% | 13.48% | 11.29% |
| 2008 | -18.50% | -19.93% | -19.12% |
| 2009 | 1.67% | 6.58% | 4.14% |
| 2010 | 1.77% | 11.03% | 6.32% |
| 2011 | -0.71% | -3.17% | -1.93% |
| 2012 | 0.24% | 7.38% | 3.76% |
| 2013 | 8.13% | 13.36% | 10.73% |
| 2014 | 4.97% | 11.14% | 8.02% |
| 2015 | -3.23% | 6.05% | 1.33% |
| 2016 | -8.47% | -5.96% | -7.21% |
| 2017 | 8.92% | 14.04% | 11.47% |
| 2018 | 8.49% | 9.14% | 8.84% |
| 2019 | 8.75% | 9.20% | 8.99% |
| 2020 | 8.28% | 19.14% | 13.67% |
| 2021 | 11.21% | 9.98% | 10.63% |
| 2022 | -18.01% | -25.15% | -21.63% |
| 2023 | 0.19% | 5.52% | 2.84% |
| 2024 | 17.14% | 25.00% | 21.03% |

## I 5 anni peggiori (con costi, rendimento composto)

* 1 SPY: 2008 -18.50%, 2001 -18.47%, 2022 -18.01%, 2002 -14.63%, 2016 -8.47%
* 2 QQQ: 2022 -25.15%, 2008 -19.93%, 2002 -19.69%, 2001 -10.40%, 2016 -5.96%
* 3 meta SPY meta QQQ: 2022 -21.63%, 2008 -19.12%, 2002 -17.07%, 2001 -14.24%, 2016 -7.21%

## Controlli sui dati

```
{
 "SPY": {
  "giorni": 8038,
  "primo": "1993-01-29",
  "ultimo": "2024-12-31",
  "aperture_zero_o_assenti": 0,
  "buchi_oltre_4_giorni_di_calendario": [
   [
    "2001-09-17",
    7
   ],
   [
    "2007-01-03",
    5
   ],
   [
    "2012-10-31",
    5
   ]
  ],
  "salti_notte_oltre_15%": [],
  "righe_con_valori_vuoti": 0
 },
 "QQQ": {
  "giorni": 6496,
  "primo": "1999-03-10",
  "ultimo": "2024-12-31",
  "aperture_zero_o_assenti": 0,
  "buchi_oltre_4_giorni_di_calendario": [
   [
    "2001-09-17",
    7
   ],
   [
    "2007-01-03",
    5
   ],
   [
    "2012-10-31",
    5
   ]
  ],
  "salti_notte_oltre_15%": [],
  "righe_con_valori_vuoti": 0
 },
 "date_di_SPY_dal_1999-03-11_non_in_QQQ": [],
 "date_di_QQQ_non_in_SPY": []
}
```
