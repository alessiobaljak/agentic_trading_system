# Controllo dei dati della prova 31 (prima di ogni rendimento di variante; con le correzioni di REGOLE.md)

Fatti scartati dal filtro del rapporto (oltre 5 volte dalla mediana degli ultimi 3, senza frazionamento): 2412; scartati per valore oltre 3.500 miliardi (conto per mese-simbolo): 27. Simboli con più scarti: KDP 79, CNX 77, FCEL 66, BLIN 65, SLS 64, ALT 61, FABC 61, GRMN 59, OPCH 57, BTU 55, OCGN 55, ERNA 54, GEVO 52, HIND 51, PHUN 50.

## Prime 20 per valore di borsa, 2016-02 (primo giorno 2016-02-01); in classifica 43

rango | simbolo | valore (miliardi $)
--- | --- | ---
1 | AAPL | 540
2 | MSFT | 436
3 | META | 315
4 | AMZN | 276
5 | PG | 221
6 | SLB | 91
7 | SBUX | 90
8 | QCOM | 68
9 | ADBE | 44
10 | NFLX | 39
11 | MCK | 37
12 | CCL | 28
13 | APD | 27
14 | TEL | 21
15 | CAG | 18
16 | JCI | 15
17 | MU | 11
18 | MKC | 11
19 | KLAC | 10
20 | DHI | 10

## Prime 20 per valore di borsa, 2020-01 (primo giorno 2020-01-02); in classifica 500

rango | simbolo | valore (miliardi $)
--- | --- | ---
1 | AAPL | 1305
2 | MSFT | 1203
3 | GOOGL | 925
4 | GOOG | 924
5 | AMZN | 916
6 | META | 586
7 | JPM | 437
8 | JNJ | 384
9 | WMT | 337
10 | BAC | 317
11 | PG | 311
12 | MA | 302
13 | T | 285
14 | UNH | 279
15 | DIS | 261
16 | INTC | 260
17 | VZ | 254
18 | HD | 238
19 | KO | 237
20 | MRK | 232

## Prime 20 per valore di borsa, 2024-01 (primo giorno 2024-01-02); in classifica 500

rango | simbolo | valore (miliardi $)
--- | --- | ---
1 | AAPL | 2994
2 | MSFT | 2795
3 | GOOG | 1767
4 | GOOGL | 1752
5 | AMZN | 1570
6 | NVDA | 1223
7 | META | 912
8 | TSLA | 790
9 | LLY | 553
10 | AVGO | 523
11 | JPM | 492
12 | UNH | 487
13 | WMT | 424
14 | MA | 401
15 | JNJ | 377
16 | PG | 345
17 | HD | 345
18 | COST | 293
19 | ORCL | 290
20 | CVX | 282

Nota: 2016-01 non si calcola (nessun prezzo prima del 4 gennaio 2016), si guarda 2016-02. Mancano per costruzione i titoli senza il fatto delle azioni (per esempio GOOGL e META, con più classi) e quelli senza CIK.

## Esclusioni per motivo (media mensile per anno, su 1.472 simboli del bacino; il motivo è il primo che scatta nell'ordine della tabella)

```
      senza_prezzo  prezzo_sotto_5  senza_cik  senza_fatto  fatto_vecchio  senza_fattore_frazionamento  con_valore  in_classifica
anno                                                                                                                             
2016           450              56        119          146              5                           75         620            420
2017           305              64        143          164             10                            2         785            500
2018           252              76        153          172             11                            1         808            500
2019           226              90        130          174             13                            1         839            500
2020           211             102         92          180             19                            1         866            500
2021           176              45         59          202             23                            1         965            500
2022           177             126         18          165             18                            0         968            500
2023           182             157          6          153             20                            0         954            500
2024           175             154          6          146             22                            0         968            500
```

Mesi con meno di 500 in classifica: 2 su 108 (2016-01:0, 2016-02:43); con meno di 400: 2 su 108 (1.9%; soglia di arresto 20%).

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

media 27.2%, minimo 20.6%, massimo 100.0% (mesi dal 2016-03). Per anno: 2016: 47%, 2017: 27%, 2018: 26%, 2019: 25%, 2020: 26%, 2021: 28%, 2022: 23%, 2023: 22%, 2024: 22%

## Dopo il filtro: valore massimo 3482 miliardi; salti oltre 15 volte mese su mese: 9 (di cui in classifica 5); titoli con CIK che non hanno mai un valore di borsa: 211; senza fatto per mese (media 2017-2024, fra i titoli quotati): 170; senza CIK (media): 76.

## Media a pesi uguali (rendimenti aggiustati del pannello), per anno: rendimento composto e correlazione giornaliera

anno | nuovo | vecchio | RSP | corr nuovo-RSP | corr vecchio-RSP | corr nuovo-vecchio
--- | --- | --- | --- | --- | --- | ---
2016 | 11.3% | 10.9% | 11.9% | 0.99 | 0.99 | 0.98
2017 | 23.3% | 21.9% | 18.5% | 0.98 | 0.96 | 0.97
2018 | -6.1% | -7.9% | -7.8% | 0.99 | 0.98 | 0.99
2019 | 30.8% | 28.8% | 28.9% | 0.99 | 0.98 | 0.99
2020 | 19.9% | 29.7% | 12.6% | 0.98 | 0.97 | 0.99
2021 | 24.7% | 14.2% | 29.4% | 0.95 | 0.79 | 0.91
2022 | -15.6% | -19.2% | -11.6% | 0.99 | 0.96 | 0.99
2023 | 18.0% | 22.5% | 13.7% | 0.99 | 0.97 | 0.99
2024 | 17.3% | 17.1% | 12.8% | 0.98 | 0.94 | 0.98
