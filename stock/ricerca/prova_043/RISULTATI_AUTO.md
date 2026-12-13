# Prova 43: risultati automatici (non è un giudizio di credibilità)

Registro: `varianti.csv`; letture: `VERIFICA.md`. Fallite: 0. Dispersione degli 8 Sharpe 0.233, Sharpe di confronto N=8 0.34.

| variante | inizio | Sharpe | annuo comp. | discesa max | t robusto | p sconto N=8 | p batte SPY | Sharpe SPY | anni non pos. | mese peggiore | beta | ordini/anno | costo bp/giorno | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1_TQQQ_SQQQ_mensile | 2010-02-11 | 0.02 | -0.3% | -20.9% | 0.08 | 0.08 | 0.00 | 0.87 | 2010,2012,2013,2014,2015,2016,2017,2019,2023,2024 | -6.0% (2010-09) | 0.18 | 24.1 | 2.01 | no |
| V2_TQQQ_SQQQ_trimestrale | 2010-02-11 | -0.15 | -3.7% | -48.4% | -0.73 | 0.01 | 0.00 | 0.87 | 2010,2012,2013,2017,2019,2023 | -12.9% (2020-06) | 0.09 | 8.1 | 2.01 | no |
| V3_UPRO_SPXU_mensile | 2009-06-25 | -0.14 | -1.7% | -26.5% | -0.70 | 0.01 | 0.00 | 0.90 | 2009,2010,2012,2013,2014,2015,2016,2017,2018,2019,2021,2022,2023,2024 | -4.2% (2020-11) | 0.18 | 24.1 | 2.01 | no |
| V4_UPRO_SPXU_trimestrale | 2009-06-25 | -0.14 | -3.4% | -46.0% | -0.85 | 0.00 | 0.00 | 0.90 | 2009,2010,2012,2013,2014,2017,2018,2019,2021,2023,2024 | -6.2% (2022-06) | 0.21 | 8.1 | 2.00 | no |
| V5_SOXL_SOXS_mensile | 2010-03-11 | 0.46 | 6.9% | -34.4% | 2.08 | 0.72 | 0.04 | 0.84 | 2017,2019,2023 | -11.0% (2019-05) | 0.26 | 24.1 | 2.01 | no |
| V6_SOXL_SOXS_trimestrale | 2010-03-11 | 0.29 | 4.5% | -39.0% | 1.55 | 0.40 | 0.00 | 0.84 | 2012,2013,2016,2017,2019,2023 | -17.1% (2022-06) | 0.22 | 8.1 | 1.95 | no |
| V7_TNA_TZA_mensile | 2008-11-19 | 0.25 | 3.0% | -39.1% | 1.38 | 0.31 | 0.00 | 0.84 | 2013,2014,2016,2017,2018,2019,2023,2024 | -10.3% (2020-11) | 0.33 | 24.1 | 2.01 | no |
| V8_TNA_TZA_trimestrale | 2008-11-19 | 0.19 | 0.1% | -70.7% | 1.03 | 0.21 | 0.00 | 0.84 | 2013,2018,2019 | -20.2% (2020-12) | 0.60 | 8.1 | 1.90 | no |

## Condizioni mancanti
* V1_TQQQ_SQQQ_mensile: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; netto positivo (esame.py: anni non positivi 2010,2012,2013,2014,2015,2016,2017,2019,2023,2024; t robusto 0.08 sotto 3; probabilita' 0.53 sotto 0,80); p N=100 0.01
* V2_TQQQ_SQQQ_trimestrale: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; discesa non oltre -35%; netto positivo (esame.py: netto non positivo; anni non positivi 2010,2012,2013,2017,2019,2023; t robusto -0.73 sotto 3; probabilita' 0.24 sotto 0,80); p N=100 0.00
* V3_UPRO_SPXU_mensile: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; netto positivo (esame.py: netto non positivo; anni non positivi 2009,2010,2012,2013,2014,2015,2016,2017,2018,2019,2021,2022,2023,2024; t robusto -0.70 sotto 3; probabilita' 0.25 sotto 0,80); p N=100 0.00
* V4_UPRO_SPXU_trimestrale: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; discesa non oltre -35%; netto positivo (esame.py: netto non positivo; anni non positivi 2009,2010,2012,2013,2014,2017,2018,2019,2021,2023,2024; t robusto -0.85 sotto 3; probabilita' 0.21 sotto 0,80); p N=100 0.00
* V5_SOXL_SOXS_mensile: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3 (esame.py: anni non positivi 2017,2019,2023; t robusto 2.08 sotto 3); p N=100 0.27
* V6_SOXL_SOXS_trimestrale: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; discesa non oltre -35% (esame.py: anni non positivi 2012,2013,2016,2017,2019,2023; t robusto 1.55 sotto 3); p N=100 0.05
* V7_TNA_TZA_mensile: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; discesa non oltre -35% (esame.py: anni non positivi 2013,2014,2016,2017,2018,2019,2023,2024; t robusto 1.38 sotto 3); p N=100 0.03
* V8_TNA_TZA_trimestrale: manca sconto N=8 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3; discesa non oltre -35% (esame.py: anni non positivi 2013,2018,2019; t robusto 1.03 sotto 3); p N=100 0.01

## Anni chiave (composto netto)
* SPY: 2011 1.9%, 2015 1.2%, 2018 -4.6%, 2020 18.3%, 2022 -18.2%
* V1_TQQQ_SQQQ_mensile: 2011 14.2%, 2015 -1.6%, 2018 3.5%, 2020 19.7%, 2022 5.1% | tutti: 2010 -8, 2011 14, 2012 -5, 2013 -3, 2014 -1, 2015 -2, 2016 -1, 2017 -5, 2018 3, 2019 -7, 2020 20, 2021 2, 2022 5, 2023 -12, 2024 -0
* V2_TQQQ_SQQQ_trimestrale: 2011 16.3%, 2015 4.3%, 2018 -1.6%, 2020 -4.4%, 2022 13.2% | tutti: 2010 -12, 2011 16, 2012 -15, 2013 -10, 2014 0, 2015 4, 2016 2, 2017 -10, 2018 -2, 2019 -11, 2020 -4, 2021 0, 2022 13, 2023 -22, 2024 1
* V3_UPRO_SPXU_mensile: 2011 11.0%, 2015 -0.8%, 2018 -2.3%, 2020 19.5%, 2022 -2.1% | tutti: 2009 -1, 2010 -5, 2011 11, 2012 -2, 2013 -4, 2014 -2, 2015 -1, 2016 -1, 2017 -5, 2018 -2, 2019 -8, 2020 19, 2021 -4, 2022 -2, 2023 -10, 2024 -7
* V4_UPRO_SPXU_trimestrale: 2011 5.0%, 2015 2.7%, 2018 -4.4%, 2020 5.7%, 2022 4.5% | tutti: 2009 -7, 2010 -7, 2011 5, 2012 -5, 2013 -9, 2014 -1, 2015 3, 2016 2, 2017 -7, 2018 -4, 2019 -9, 2020 6, 2021 -6, 2022 4, 2023 -9, 2024 -6
* V5_SOXL_SOXS_mensile: 2011 24.6%, 2015 1.4%, 2018 8.5%, 2020 52.9%, 2022 2.8% | tutti: 2010 5, 2011 25, 2012 2, 2013 0, 2014 2, 2015 1, 2016 0, 2017 -2, 2018 9, 2019 -14, 2020 53, 2021 26, 2022 3, 2023 -20, 2024 36
* V6_SOXL_SOXS_trimestrale: 2011 24.4%, 2015 10.4%, 2018 17.6%, 2020 -0.7%, 2022 39.7% | tutti: 2010 9, 2011 24, 2012 -4, 2013 -6, 2014 2, 2015 10, 2016 -3, 2017 -6, 2018 18, 2019 -10, 2020 -1, 2021 7, 2022 40, 2023 -24, 2024 27
* V7_TNA_TZA_mensile: 2011 27.2%, 2015 1.7%, 2018 -7.4%, 2020 22.4%, 2022 1.4% | tutti: 2008 14, 2009 19, 2010 -0, 2011 27, 2012 3, 2013 -1, 2014 -0, 2015 2, 2016 -2, 2017 -1, 2018 -7, 2019 -8, 2020 22, 2021 12, 2022 1, 2023 -14, 2024 -8
* V8_TNA_TZA_trimestrale: 2011 11.9%, 2015 1.9%, 2018 -15.9%, 2020 -27.6%, 2022 12.6% | tutti: 2008 9, 2009 9, 2010 0, 2011 12, 2012 2, 2013 -7, 2014 3, 2015 2, 2016 4, 2017 0, 2018 -16, 2019 -6, 2020 -28, 2021 9, 2022 13, 2023 -0, 2024 6

## Conti accanto (Sharpe / annuo composto / discesa max / mese peggiore)
* V1_TQQQ_SQQQ_mensile: prestito_3: 0.22 / 1.7% / -17.1% / -5.8% ; prestito_10: -0.49 / -5.2% / -55.8% / -6.4% ; lordo_0.5: 0.01 / -0.1% / -10.9% / -3.0% ; entrambi_lunghi: -0.53 / -5.6% / -61.3% / -27.4% ; solo_A_corto: -0.94 / -52.1% / -100.0% / -47.0% ; solo_B_corto: 0.94 / 53.8% / -81.5% / -46.1%
* V2_TQQQ_SQQQ_trimestrale: prestito_3: -0.03 / -1.8% / -36.9% / -12.6% ; prestito_10: -0.44 / -8.5% / -74.7% / -13.6% ; lordo_0.5: -0.17 / -1.7% / -25.8% / -6.0% ; entrambi_lunghi: -0.13 / -3.1% / -49.8% / -26.5% ; solo_A_corto: -0.99 / -100.0% / -100.0% / -100.0% ; solo_B_corto: 0.70 / 47.1% / -98.2% / -60.0%
* V3_UPRO_SPXU_mensile: prestito_3: 0.08 / 0.3% / -18.9% / -4.0% ; prestito_10: -0.68 / -6.5% / -64.9% / -4.6% ; lordo_0.5: -0.15 / -0.8% / -14.0% / -2.1% ; entrambi_lunghi: -0.38 / -4.0% / -52.6% / -26.0% ; solo_A_corto: -0.89 / -42.7% / -100.0% / -37.7% ; solo_B_corto: 0.77 / 38.2% / -77.6% / -31.5%
* V4_UPRO_SPXU_trimestrale: prestito_3: -0.01 / -1.4% / -33.0% / -6.0% ; prestito_10: -0.44 / -8.2% / -73.7% / -6.7% ; lordo_0.5: -0.18 / -1.6% / -25.9% / -3.1% ; entrambi_lunghi: -0.08 / -2.2% / -39.8% / -20.6% ; solo_A_corto: -0.56 / -46.4% / -100.0% / -37.7% ; solo_B_corto: 0.34 / -100.0% / -100.0% / -100.0%
* V5_SOXL_SOXS_mensile: prestito_3: 0.57 / 9.1% / -31.8% / -10.8% ; prestito_10: 0.18 / 1.7% / -40.4% / -11.4% ; lordo_0.5: 0.45 / 3.7% / -18.5% / -5.5% ; entrambi_lunghi: -0.69 / -13.4% / -88.3% / -41.0% ; solo_A_corto: -0.51 / -60.6% / -100.0% / -63.7% ; solo_B_corto: 0.95 / 59.7% / -91.6% / -65.3%
* V6_SOXL_SOXS_trimestrale: prestito_3: 0.36 / 6.5% / -37.8% / -16.9% ; prestito_10: 0.12 / -0.6% / -48.8% / -17.6% ; lordo_0.5: 0.26 / 2.6% / -21.3% / -9.1% ; entrambi_lunghi: -0.34 / -12.5% / -86.5% / -38.3% ; solo_A_corto: -0.45 / -100.0% / -100.0% / -100.0% ; solo_B_corto: 0.95 / 68.6% / -85.5% / -76.1%
* V7_TNA_TZA_mensile: prestito_3: 0.36 / 5.1% / -34.7% / -10.2% ; prestito_10: -0.03 / -2.0% / -57.7% / -10.8% ; lordo_0.5: 0.23 / 1.6% / -21.2% / -5.2% ; entrambi_lunghi: -0.49 / -8.8% / -80.6% / -22.5% ; solo_A_corto: -0.47 / -46.0% / -100.0% / -62.4% ; solo_B_corto: 0.40 / -100.0% / -100.0% / -100.0%
* V8_TNA_TZA_trimestrale: prestito_3: 0.24 / 2.1% / -69.0% / -19.8% ; prestito_10: 0.08 / -4.8% / -82.2% / -21.0% ; lordo_0.5: 0.10 / 0.3% / -39.4% / -9.4% ; entrambi_lunghi: -0.15 / -6.5% / -72.1% / -25.9% ; solo_A_corto: -0.38 / -100.0% / -100.0% / -100.0% ; solo_B_corto: -0.29 / -100.0% / -100.0% / -100.0%

## 5 mesi peggiori
* V1_TQQQ_SQQQ_mensile: 2010-09 -6.0%, 2022-04 -4.6%, 2015-10 -4.5%, 2023-11 -4.3%, 2020-08 -4.0%
* V2_TQQQ_SQQQ_trimestrale: 2020-06 -12.9%, 2020-08 -11.0%, 2023-03 -9.9%, 2022-06 -9.8%, 2020-05 -8.8%
* V3_UPRO_SPXU_mensile: 2020-11 -4.2%, 2023-11 -3.2%, 2010-09 -2.6%, 2022-07 -2.6%, 2015-10 -2.5%
* V4_UPRO_SPXU_trimestrale: 2022-06 -6.2%, 2020-08 -5.6%, 2018-12 -5.2%, 2020-05 -4.8%, 2010-09 -4.3%
* V5_SOXL_SOXS_mensile: 2019-05 -11.0%, 2020-11 -10.3%, 2023-11 -8.2%, 2022-06 -8.1%, 2023-01 -6.0%
* V6_SOXL_SOXS_trimestrale: 2022-06 -17.1%, 2020-06 -14.0%, 2023-03 -13.1%, 2023-12 -11.8%, 2020-11 -10.5%
* V7_TNA_TZA_mensile: 2020-11 -10.3%, 2023-12 -4.3%, 2019-01 -4.1%, 2018-12 -4.0%, 2010-09 -3.9%
* V8_TNA_TZA_trimestrale: 2020-12 -20.2%, 2018-12 -15.0%, 2020-11 -13.6%, 2009-02 -10.7%, 2011-09 -8.0%

* V1_TQQQ_SQQQ_mensile: correlazione con lo SPY 0.32, beta 0.18
* V2_TQQQ_SQQQ_trimestrale: correlazione con lo SPY 0.09, beta 0.09
* V3_UPRO_SPXU_mensile: correlazione con lo SPY 0.33, beta 0.18
* V4_UPRO_SPXU_trimestrale: correlazione con lo SPY 0.23, beta 0.21
* V5_SOXL_SOXS_mensile: correlazione con lo SPY 0.25, beta 0.26
* V6_SOXL_SOXS_trimestrale: correlazione con lo SPY 0.13, beta 0.22
* V7_TNA_TZA_mensile: correlazione con lo SPY 0.34, beta 0.33
* V8_TNA_TZA_trimestrale: correlazione con lo SPY 0.27, beta 0.60
