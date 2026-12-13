# Prova 36: risultati automatici (2008-01-02 – 2024-12-31, 17 anni; non è un giudizio di credibilità)

Registro: `varianti.csv`; letture: `VERIFICA.md`; codice non committato al calcolo. Fallite: 0.

SPY comprato e tenuto: Sharpe 0.60, annuo composto 10.6%, discesa massima -51.9%. Sconto ufficiale N=20, V = 18 Sharpe della 34 + 2: dispersione 0.265, Sharpe di confronto 0.50.

## Le 2 varianti

| variante | Sharpe | annuo comp. | discesa max | t robusto | giorni eff. (tetto) | p sconto N=20 | p batte SPY | anni non pos. (media / composto) | beta | corr | peso medio | cambi/anno | Sharpe senza costi | costo bp/giorno | promettente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1_media_dei_voti | 0.78 | 11.1% | -29.7% | 3.66 | 5540 (4279) | 0.90 | 0.79 | 2008,2018,2022 / 2008,2018,2022 | 0.63 | 0.84 | 0.85 | 78.4 | 0.80 | 0.11 | no |
| V2_maggioranza_9_su_17 | 0.76 | 11.2% | -38.8% | 3.60 | 5640 (4279) | 0.89 | 0.77 | 2008,2011,2022 / 2008,2011,2022 | 0.61 | 0.78 | 0.86 | 12.7 | 0.78 | 0.11 | no |

## Conti accanto (non ufficiali)
| variante | p N=20 (V 18+2) | p N=20 (V dei 2) | p N=20 (V 17 R + 2) | p N=100 | p N=20 giorni col tetto | p senza sconto | discesa minore dello SPY |
|---|---|---|---|---|---|---|---|
| V1_media_dei_voti | 0.90 | 1.00 | 1.00 | 0.70 | 0.87 | 1.00 | si |
| V2_maggioranza_9_su_17 | 0.89 | 1.00 | 1.00 | 0.66 | 0.85 | 1.00 | si |

* V1_media_dei_voti: manca batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo (motivi di esame.py: anni non positivi 2008,2018,2022)
* V2_maggioranza_9_su_17: manca batte SPY >=0,80 e Sharpe piu' alto; ogni anno positivo (motivi di esame.py: anni non positivi 2008,2011,2022)

## I singoli R da 5 a 21 (premio positivo → SPY, altrimenti fuori; solo per capire)
| R | Sharpe | annuo comp. | discesa max | t robusto | anni non pos. | cambi/anno |
|---|---|---|---|---|---|---|
| 5 | 0.60 | 8.4% | -43.9% | 2.65 | 2008,2015,2018,2022 | 23.8 |
| 6 | 0.69 | 10.1% | -40.8% | 3.21 | 2008,2015,2018 | 21.3 |
| 7 | 0.66 | 9.6% | -37.5% | 3.11 | 2008,2015,2018,2022 | 19.9 |
| 8 | 0.72 | 10.3% | -43.0% | 3.48 | 2008,2022 | 18.1 |
| 9 | 0.74 | 10.8% | -38.4% | 3.44 | 2008,2015,2018,2022 | 16.5 |
| 10 | 0.78 | 11.6% | -35.4% | 3.75 | 2008,2018,2022 | 15.0 |
| 11 | 0.82 | 12.2% | -35.7% | 3.96 | 2008,2022 | 15.5 |
| 12 | 0.72 | 10.5% | -35.5% | 3.42 | 2008,2011,2022 | 15.0 |
| 13 | 0.71 | 10.4% | -34.6% | 3.37 | 2008,2022 | 14.2 |
| 14 | 0.70 | 10.4% | -29.9% | 3.31 | 2008,2018,2022 | 14.3 |
| 15 | 0.70 | 10.6% | -27.1% | 3.34 | 2011,2022 | 14.4 |
| 16 | 0.75 | 11.6% | -27.1% | 3.39 | 2011,2022 | 13.6 |
| 17 | 0.72 | 10.9% | -27.1% | 3.23 | 2011,2022 | 14.5 |
| 18 | 0.81 | 12.5% | -27.5% | 3.58 | 2011,2022 | 14.6 |
| 19 | 0.75 | 11.5% | -27.1% | 3.56 | 2011,2022 | 14.4 |
| 20 | 0.78 | 12.2% | -27.1% | 3.59 | 2022 | 12.8 |
| 21 | 0.76 | 11.8% | -27.1% | 3.47 | 2011,2022 | 12.8 |

Sharpe dei 17 R: minimo 0.60, mediana 0.72, massimo 0.82; R del massimo 11.

## Anni (composto netto) per variante
* V1_media_dei_voti: 2008 -8.1%, 2009 14.2%, 2010 21.1%, 2011 0.7%, 2012 15.4%, 2013 19.1%, 2014 6.2%, 2015 4.8%, 2016 8.2%, 2017 21.5%, 2018 -1.1%, 2019 18.8%, 2020 17.6%, 2021 28.1%, 2022 -10.3%, 2023 21.4%, 2024 20.9%
* V2_maggioranza_9_su_17: 2008 -19.6%, 2009 17.9%, 2010 27.0%, 2011 -2.7%, 2012 14.5%, 2013 19.1%, 2014 6.9%, 2015 5.7%, 2016 12.1%, 2017 21.9%, 2018 2.8%, 2019 15.8%, 2020 26.6%, 2021 26.8%, 2022 -11.4%, 2023 20.3%, 2024 21.0%
