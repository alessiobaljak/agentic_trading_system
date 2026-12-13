# Prova 42: risultati automatici (2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)

Registro: `varianti.csv`; letture: `VERIFICA.md`; codice non committato al calcolo. Fallite: 0.

SPY comprato e tenuto: Sharpe 0.60, annuo composto 10.6%, discesa massima -51.9%. Sconto ufficiale N=32, V = 24 Sharpe (18 della 34 + 2 della 36 + 4 di questa): dispersione 0.248, Sharpe di confronto 0.52.

## Le 4 varianti e, accanto, la 36 sola e voto_C da solo

| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. | p sconto N=32 | p batte SPY | anni non pos. (media / composto) | beta | peso medio | cambi/anno | Sharpe senza costi | costo bp/giorno | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1_media_M50 | 0.69 | 8.0% | -28.9% | 3.13 | 5203 | 0.78 | 0.65 | 2008,2018,2022 / 2008,2018,2022 | 0.49 | 0.74 | 91.4 | 0.72 | 0.13 | no |
| V2_media_M100 | 0.75 | 8.7% | -30.0% | 3.40 | 5178 | 0.85 | 0.74 | 2008,2018,2022 / 2008,2018,2022 | 0.48 | 0.75 | 86.4 | 0.77 | 0.10 | no |
| V3_prodotto_M50 | 0.50 | 4.9% | -30.3% | 2.22 | 5066 | 0.45 | 0.31 | 2014,2015,2018,2022 / 2009,2014,2015,2018,2022 | 0.30 | 0.57 | 57.7 | 0.54 | 0.19 | no |
| V4_prodotto_M100 | 0.62 | 6.1% | -32.2% | 2.73 | 4929 | 0.66 | 0.52 | 2008,2014,2015,2018,2022 / 2008,2014,2015,2018,2022 | 0.29 | 0.59 | 49.5 | 0.65 | 0.14 | no |
| 36_V1_sola | 0.78 | 11.1% | -29.7% | 3.66 | 5540 | 0.89 | 0.79 | 2008,2018,2022 / 2008,2018,2022 | 0.63 | 0.85 | 78.4 | 0.80 | 0.11 | (accanto) |
| voto_C_da_solo_M50 | 0.45 | 4.6% | -39.1% | 1.98 | 4972 | 0.37 | 0.24 | 2009,2011,2014,2015,2018,2022 / 2009,2011,2014,2015,2018,2022 | 0.34 | 0.63 | 19.2 | 0.48 | 0.16 | (accanto) |
| voto_C_da_solo_M100 | 0.56 | 5.9% | -40.4% | 2.42 | 4712 | 0.57 | 0.42 | 2008,2014,2015,2018,2022 / 2008,2014,2015,2018,2022 | 0.33 | 0.65 | 12.9 | 0.58 | 0.11 | (accanto) |

## Conti accanto (non ufficiali)
| variante | p N=32 (V 24) | p N=32 (V dei 20) | p N=32 (V dei 4) | p N=100 | p senza sconto | discesa minore dello SPY |
|---|---|---|---|---|---|---|
| V1_media_M50 | 0.78 | 0.73 | 0.98 | 0.61 | 1.00 | si |
| V2_media_M100 | 0.85 | 0.81 | 0.99 | 0.71 | 1.00 | si |
| V3_prodotto_M50 | 0.45 | 0.39 | 0.88 | 0.28 | 0.99 | si |
| V4_prodotto_M100 | 0.66 | 0.61 | 0.95 | 0.48 | 1.00 | si |

* V1_media_M50: manca sconto N=32 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo (motivi di esame.py: anni non positivi 2008,2018,2022)
* V2_media_M100: manca batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo (motivi di esame.py: anni non positivi 2008,2018,2022)
* V3_prodotto_M50: manca sconto N=32 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3 (motivi di esame.py: anni non positivi 2014,2015,2018,2022; t robusto 2.22 sotto 3)
* V4_prodotto_M100: manca sconto N=32 >=0,80; batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo; t robusto >=3 (motivi di esame.py: anni non positivi 2008,2014,2015,2018,2022; t robusto 2.73 sotto 3)

## Correlazioni dei voti (periodo 2008-2024, non ritardati)
* voto_C_M50 vs w36_V1: 0.233
* voto_C_M50 vs voto_36_V2_maggioranza: 0.217
* voto_C_M50 vs voto_S_0.95: 0.349
* voto_C_M50 vs voto_S_1.00: 0.336
* voto_C_M50 giorni a 1: 0.633
* voto_C_M100 vs w36_V1: 0.250
* voto_C_M100 vs voto_36_V2_maggioranza: 0.217
* voto_C_M100 vs voto_S_0.95: 0.356
* voto_C_M100 vs voto_S_1.00: 0.326
* voto_C_M100 giorni a 1: 0.652

## Anni 2008, 2018, 2022 (composto netto)
* SPY: 2008 -36.8%, 2018 -4.6%, 2022 -18.2%
* V1_media_M50: 2008 -3.5%, 2018 -3.7%, 2022 -23.3%
* V2_media_M100: 2008 -7.4%, 2018 -1.0%, 2022 -22.7%
* V3_prodotto_M50: 2008 0.4%, 2018 -4.2%, 2022 -23.1%
* V4_prodotto_M100: 2008 -6.8%, 2018 -2.4%, 2022 -22.3%
* 36_V1_sola: 2008 -8.1%, 2018 -1.1%, 2022 -10.3%

## Tutti gli anni (composto netto)
* V1_media_M50: 2008 -3.5%, 2009 5.2%, 2010 17.8%, 2011 0.2%, 2012 14.9%, 2013 19.8%, 2014 2.4%, 2015 2.3%, 2016 6.2%, 2017 16.6%, 2018 -3.7%, 2019 12.7%, 2020 24.2%, 2021 24.6%, 2022 -23.3%, 2023 14.4%, 2024 17.3%
* V2_media_M100: 2008 -7.4%, 2009 18.3%, 2010 14.9%, 2011 3.5%, 2012 11.8%, 2013 25.6%, 2014 2.2%, 2015 2.2%, 2016 8.5%, 2017 17.1%, 2018 -1.0%, 2019 12.6%, 2020 17.7%, 2021 21.8%, 2022 -22.7%, 2023 15.3%, 2024 18.8%
* V3_prodotto_M50: 2008 0.4%, 2009 -0.1%, 2010 13.2%, 2011 0.7%, 2012 13.9%, 2013 9.5%, 2014 -3.0%, 2015 -1.3%, 2016 2.1%, 2017 11.5%, 2018 -4.2%, 2019 5.9%, 2020 30.2%, 2021 19.3%, 2022 -23.1%, 2023 3.4%, 2024 14.7%
* V4_prodotto_M100: 2008 -6.8%, 2009 26.5%, 2010 9.6%, 2011 10.4%, 2012 7.1%, 2013 19.0%, 2014 -5.0%, 2015 -1.1%, 2016 4.8%, 2017 12.7%, 2018 -2.4%, 2019 6.6%, 2020 17.2%, 2021 15.3%, 2022 -22.3%, 2023 4.9%, 2024 17.7%
* 36_V1_sola: 2008 -8.1%, 2009 14.2%, 2010 21.1%, 2011 0.7%, 2012 15.4%, 2013 19.1%, 2014 6.2%, 2015 4.8%, 2016 8.2%, 2017 21.5%, 2018 -1.1%, 2019 18.8%, 2020 17.6%, 2021 28.1%, 2022 -10.3%, 2023 21.4%, 2024 20.9%
* voto_C_da_solo_M50: 2008 0.4%, 2009 -3.6%, 2010 14.1%, 2011 -1.1%, 2012 14.1%, 2013 20.5%, 2014 -1.4%, 2015 -0.4%, 2016 3.9%, 2017 11.8%, 2018 -6.5%, 2019 6.8%, 2020 30.6%, 2021 21.1%, 2022 -34.8%, 2023 7.7%, 2024 13.6%
* voto_C_da_solo_M100: 2008 -7.5%, 2009 21.5%, 2010 8.6%, 2011 5.4%, 2012 8.0%, 2013 32.5%, 2014 -1.9%, 2015 -0.7%, 2016 8.5%, 2017 12.9%, 2018 -1.3%, 2019 6.5%, 2020 17.3%, 2021 15.6%, 2022 -33.7%, 2023 9.3%, 2024 16.7%
