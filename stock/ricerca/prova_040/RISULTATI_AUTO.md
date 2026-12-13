# Prova 40: risultati automatici (2008-01-02 – 2024-12-31; non è un giudizio di credibilità)

Registro: `varianti.csv`; letture: `VERIFICA.md`. Fallite: 0.

SPY comprato e tenuto: Sharpe 0.60, annuo composto 10.6%, discesa massima -51.9%. Sconto N=32, V = 24 Sharpe (18 della 34, 2 della 36, 4 di questa): dispersione 0.276, Sharpe di confronto 0.58.

| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. | p sconto N=32 | p batte SPY | anni non pos. (media / composto) | beta | corr con V1 36 | Sharpe senza costi | costo bp/giorno | cambi/anno | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X1_IEF | 0.88 | 12.8% | -26.8% | 4.08 | 5420 | 0.92 | 0.90 | 2022 / 2022 | 0.60 | 0.98 | 0.92 | 0.23 | 78.4 | no |
| X2_TLT | 1.01 | 15.8% | -27.1% | 4.60 | 5284 | 0.97 | 0.97 | 2022 / 2022 | 0.54 | 0.91 | 1.04 | 0.23 | 78.4 | no |
| X3_GLD | 0.73 | 11.3% | -37.4% | 3.47 | 5694 | 0.76 | 0.72 | 2008,2018,2022 / 2008,2011,2018,2022 | 0.64 | 0.90 | 0.77 | 0.23 | 78.4 | no |
| X4_meta_IEF_meta_GLD | 0.82 | 12.2% | -29.4% | 3.89 | 5619 | 0.87 | 0.85 | 2008,2022 / 2008,2018,2022 | 0.62 | 0.96 | 0.86 | 0.23 | 78.4 | no |

## Conti accanto (non ufficiali)
| variante | p N=32 (V dei 4) | p N=20 | p senza sconto | 2008 | 2018 | 2022 | giorni X su e SPY giù | contributo di X in quei giorni (pp) |
|---|---|---|---|---|---|---|---|---|
| X1_IEF | 1.00 | 0.95 | 1.00 | 3.0% | 0.3% | -12.5% | 1196 | 88.2 |
| X2_TLT | 1.00 | 0.99 | 1.00 | 16.6% | 2.3% | -9.2% | 1198 | 208.0 |
| X3_GLD | 0.99 | 0.83 | 1.00 | -19.2% | -1.8% | -15.8% | 971 | 137.6 |
| X4_meta_IEF_meta_GLD | 1.00 | 0.92 | 1.00 | -8.2% | -0.8% | -14.1% | 1021 | 94.9 |

* X1_IEF: manca ogni anno positivo (motivi di esame.py: anni non positivi 2022)
* X2_TLT: manca ogni anno positivo (motivi di esame.py: anni non positivi 2022)
* X3_GLD: manca sconto N=32 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo (motivi di esame.py: anni non positivi 2008,2018,2022)
* X4_meta_IEF_meta_GLD: manca ogni anno positivo (motivi di esame.py: anni non positivi 2008,2022)

## La 36 sola, la 36 con la cassa a ^IRX, i fondi da soli
| serie | Sharpe | annuo comp. | discesa max | t robusto | anni non pos. (media) | 2008 | 2018 | 2022 |
|---|---|---|---|---|---|---|---|---|
| V1_36_cassa_IRX | 0.79 | 11.3% | -29.5% | 3.72 | 2008,2022 | -7.8% | -0.7% | -9.8% |
| V1_36_cassa_zero | 0.78 | 11.1% | -29.7% | 3.66 | 2008,2018,2022 | -8.1% | -1.1% | -10.3% |
| IEF_da_solo | 0.41 | 2.7% | -23.9% | 1.76 | 2009,2013,2021,2022,2024 | 17.9% | 1.0% | -15.2% |
| TLT_da_solo | 0.24 | 2.6% | -48.4% | 1.07 | 2009,2013,2015,2018,2021,2022,2024 | 34.0% | -1.6% | -31.2% |
| GLD_da_solo | 0.45 | 6.5% | -45.6% | 1.99 | 2013,2014,2015,2018,2021 | 4.9% | -1.9% | -0.8% |

Cassa a ^IRX: tasso medio 1.14% l'anno, peso medio della cassa 15%.

## Anni (composto netto) per variante
* X1_IEF: 2008 3.0%, 2009 14.5%, 2010 23.1%, 2011 5.4%, 2012 14.9%, 2013 19.2%, 2014 5.5%, 2015 7.5%, 2016 9.3%, 2017 21.8%, 2018 0.3%, 2019 18.2%, 2020 22.1%, 2021 27.5%, 2022 -12.5%, 2023 23.3%, 2024 22.7%
* X2_TLT: 2008 16.6%, 2009 12.7%, 2010 26.7%, 2011 13.3%, 2012 14.7%, 2013 19.1%, 2014 7.0%, 2015 10.5%, 2016 13.0%, 2017 22.1%, 2018 2.3%, 2019 17.7%, 2020 32.0%, 2021 27.3%, 2022 -9.2%, 2023 26.1%, 2024 23.7%
* X3_GLD: 2008 -19.2%, 2009 15.6%, 2010 21.8%, 2011 -0.9%, 2012 12.2%, 2013 30.8%, 2014 2.7%, 2015 5.1%, 2016 14.9%, 2017 22.3%, 2018 -1.8%, 2019 21.4%, 2020 24.6%, 2021 28.9%, 2022 -15.8%, 2023 22.5%, 2024 25.5%
* X4_meta_IEF_meta_GLD: 2008 -8.2%, 2009 15.1%, 2010 22.5%, 2011 2.3%, 2012 13.5%, 2013 24.9%, 2014 4.1%, 2015 6.3%, 2016 12.1%, 2017 22.1%, 2018 -0.8%, 2019 19.8%, 2020 23.5%, 2021 28.2%, 2022 -14.1%, 2023 22.9%, 2024 24.1%
