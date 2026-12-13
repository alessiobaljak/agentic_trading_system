# Controllo dei dati della prova 31 (prima di ogni rendimento di variante)


## Prime 20 per valore di borsa, 2016-02 (primo giorno 2016-02-01); in classifica 40

rango | simbolo | valore (miliardi $)
--- | --- | ---
1 | AAPL | 540
2 | MSFT | 436
3 | AMZN | 276
4 | PG | 221
5 | SLB | 91
6 | SBUX | 90
7 | QCOM | 68
8 | ADBE | 44
9 | NFLX | 39
10 | MCK | 37
11 | CCL | 28
12 | APD | 27
13 | TEL | 21
14 | CAG | 18
15 | JCI | 15
16 | MU | 11
17 | KLAC | 10
18 | DHI | 10
19 | CTAS | 9
20 | AYI | 9

## Prime 20 per valore di borsa, 2020-01 (primo giorno 2020-01-02); in classifica 500

rango | simbolo | valore (miliardi $)
--- | --- | ---
1 | TXNM | 4039
2 | AAPL | 1305
3 | MSFT | 1203
4 | AMZN | 916
5 | JPM | 437
6 | JNJ | 384
7 | WMT | 337
8 | BAC | 317
9 | PG | 311
10 | T | 285
11 | UNH | 279
12 | DIS | 261
13 | INTC | 260
14 | VZ | 254
15 | HD | 238
16 | KO | 237
17 | MRK | 232
18 | CVX | 228
19 | WFC | 228
20 | PFE | 217

## Prime 20 per valore di borsa, 2024-01 (primo giorno 2024-01-02); in classifica 500

rango | simbolo | valore (miliardi $)
--- | --- | ---
1 | AAPL | 2994
2 | MSFT | 2795
3 | AMZN | 1570
4 | NVDA | 1223
5 | TSLA | 790
6 | LLY | 553
7 | AVGO | 523
8 | JPM | 492
9 | UNH | 487
10 | WMT | 424
11 | JNJ | 377
12 | PG | 345
13 | HD | 345
14 | COST | 293
15 | ORCL | 290
16 | CVX | 282
17 | MRK | 276
18 | ABBV | 274
19 | ADBE | 272
20 | BAC | 266

Nota: 2016-01 non si calcola (nessun prezzo prima del 4 gennaio 2016), si guarda 2016-02. Mancano per costruzione i titoli senza il fatto delle azioni (per esempio GOOGL e META, con più classi) e quelli senza CIK.

## Esclusioni per motivo (media mensile per anno, su 1.472 simboli del bacino; il motivo è il primo che scatta nell'ordine della tabella)

```
      senza_prezzo  prezzo_sotto_5  senza_cik  senza_fatto  fatto_vecchio  senza_fattore_frazionamento  con_valore  in_classifica
anno                                                                                                                             
2016           450              56        119          181             18                           68         580            420
2017           305              64        143          208             22                            2         729            500
2018           252              76        153          221             23                            1         746            500
2019           226              90        130          229             23                            0         773            500
2020           211             102         92          243             24                            1         799            500
2021           176              45         59          285             27                            1         879            500
2022           177             126         18          262             29                            0         860            500
2023           182             157          6          249             31                            0         847            500
2024           175             154          6          242             34                            0         860            500
```

Mesi con meno di 500 in classifica: 2 su 108 (2016-01:0, 2016-02:40); con meno di 400: 2 su 108 (1.9%; soglia di arresto 20%).

## Società del bacino senza CIK, per anno

anno | simboli senza CIK (su 1.472) | quota degli scambi in dollari del bacino | quota degli scambi dei titoli ammessi nel vecchio universo
--- | --- | --- | ---
2016 | 172 | 7.5% | 6.2%
2017 | 172 | 7.4% | 5.8%
2018 | 172 | 6.7% | 5.2%
2019 | 172 | 5.7% | 4.5%
2020 | 172 | 2.8% | 1.9%
2021 | 172 | 1.7% | 1.1%
2022 | 172 | 0.5% | 0.3%
2023 | 172 | 0.1% | 0.0%
2024 | 172 | 0.1% | 0.0%

## Limite del bacino: delle 500 per valore, quante non sono fra le 500 per scambi del vecchio universo (pannello vecchio, con 63 giorni di storia)

media 31.4%, minimo 24.2%, massimo 100.0% (mesi dal 2016-03). Per anno: 2016: 49%, 2017: 30%, 2018: 30%, 2019: 29%, 2020: 30%, 2021: 34%, 2022: 27%, 2023: 27%, 2024: 28%

## Media a pesi uguali (rendimenti aggiustati del pannello), per anno: rendimento composto e correlazione giornaliera

anno | nuovo | vecchio | RSP | corr nuovo-RSP | corr vecchio-RSP | corr nuovo-vecchio
--- | --- | --- | --- | --- | --- | ---
2016 | 12.2% | 10.9% | 11.9% | 0.99 | 0.99 | 0.99
2017 | 24.6% | 21.9% | 18.5% | 0.98 | 0.96 | 0.97
2018 | -6.5% | -7.9% | -7.8% | 1.00 | 0.98 | 0.99
2019 | 31.6% | 28.8% | 28.9% | 0.99 | 0.98 | 0.99
2020 | 18.4% | 29.7% | 12.6% | 0.99 | 0.97 | 0.99
2021 | 26.2% | 14.2% | 29.4% | 0.97 | 0.79 | 0.89
2022 | -12.2% | -19.2% | -11.6% | 0.99 | 0.96 | 0.98
2023 | 16.1% | 22.5% | 13.7% | 0.99 | 0.97 | 0.98
2024 | 15.5% | 17.1% | 12.8% | 0.99 | 0.94 | 0.97
