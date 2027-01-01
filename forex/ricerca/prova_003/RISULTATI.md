# Prova 003 del forex: il dollaro attorno ai cambi di riferimento europei. Risultati 2016-2024

Calcolata il 1° gennaio 2027. Solo dati fino al 31/12/2024.

## Riepilogo
**Esame intero: no** (versione A, quella che si giudica).

| Condizione | Numero di A | Passa |
|---|---|---|
| Guadagno netto positivo | -16,68% l'anno; 10.000 $ diventano 1.940 $ | no |
| Nessun anno in perdita | 8 anni in perdita: 2017-2024 | no |
| t robusto almeno 3 | -2,99 | no |
| Probabilità che non sia fortuna almeno 0,80 | 0,000 (3 versioni) | no |

Senza spese (solo informazione) A farebbe +14,00% l'anno con t 2,58 e il 2018 in perdita: il movimento atteso c'è in parte, ma è più piccolo delle spese. In media per operazione, euro: lordo 1,17 punti base contro 1,81 di spese; sterlina: 0,72 contro 2,27.

## La prova come è scritta
`REGOLE.md` (non toccata). Due gambe al giorno su EURUSD e GBPUSD, 1,5 volte il conto per coppia. Letture in `AMBIGUITA.md`.

## Implementazione
`calcolo.py` (gambe e spese), `esegui.py` (versioni, esame, tabelle), `mano.py` (controllo a mano). Serie: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`; operazioni: `operazioni_*.csv` (senza prezzi). Commit di partenza 7fde81b6 (i file della prova non sono ancora salvati in git). Nessuna estrazione a caso nel calcolo; il controllo a mano usa il seme 3.
Rifare: `python3 -m forex.ricerca.prova_003.esegui`.

## Controlli prima del calcolo
* Giorni con entrata e uscita entro 5 minuti: circa 258-260 l'anno per gamba; 2023 fra 188 e 204.
* Orologio dei dati: nei primi venerdì del mese il minuto più mosso è le 8:30 di New York, sia nel 2016-2018 sia nel 2019-2024, per tutte e due le coppie.
* Date della Banca centrale europea lette sul sito ufficiale.

### Controllo a mano di tre operazioni (file grezzi)
```
2023-04-20 EURUSD mattina lato -1 | entrata 2023-04-20 06:00:00 UTC (08:00 CEST) p 1.09618 | uscita 2023-04-20 12:15:00 UTC (08:15 NY) p 1.09421
   lordo +17.971 diff 1.359/1.329 x1 scarto 0.20 netto +16.227 punti base; interessi 0 | programma +16.227
2016-11-02 GBPUSD pomeriggio lato +1 | entrata 2016-11-02 16:00:00 UTC (16:00 GMT) p 1.23148 | uscita 2016-11-02 20:55:00 UTC (16:55 NY) p 1.22984
   lordo -13.317 diff 1.609/1.822 x1 scarto 0.20 netto -15.433 punti base; interessi 0 | programma -15.433
2022-12-15 EURUSD mattina lato -1 | entrata 2022-12-15 07:00:00 UTC (08:00 CET) p 1.06545 | uscita 2022-12-15 13:15:00 UTC (08:15 NY) p 1.06199
   lordo +32.474 diff 1.514/1.490 x3 scarto 0.20 netto +28.682 punti base; interessi 0 | programma +28.682
```
Il secondo caso è in una settimana con l'ora legale europea finita e quella di New York ancora in corso.

## Versioni provate
Tre (A, B, C), più un controllo di spesa su A che non è una versione. Registro: `varianti.csv`.

| | A (si giudica) | B (sette principali) | C (A più Tokyo) |
|---|---|---|---|
| Operazioni (l'anno) | 9.216 (1.024) | 32.231 (3.581) | 18.427 (2.047) |
| Netto l'anno | -16,68% | -25,53% | -45,01% |
| Discesa più grande | -85,47% | -94,16% | -99,62% |
| Sharpe | -1,00 | -2,01 | -3,02 |
| t robusto | -2,99 | -6,04 | -8,67 |
| Probabilità | 0,000 | 0,000 | 0,000 |
| Anni in perdita | 2017-2024 | tutti e 9 | tutti e 9 |
| Con differenza doppia, l'anno | -35,24% | -45,90% | -68,67% |
| Senza spese, l'anno | +14,00% | +9,01% | +9,04% |
| Senza il 2023, l'anno | -17,91% | -26,83% | -45,56% |
| Interessi della notte | 0 pagati, 0 incassati | 0 / 0 | 0 / 0 |

### Netto per anno (conto composto)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | +11,28% | -9,96% | -25,51% |
| 2017 | -13,62% | -23,40% | -36,01% |
| 2018 | -26,78% | -32,65% | -59,46% |
| 2019 | -20,67% | -27,96% | -50,02% |
| 2020 | -22,12% | -33,33% | -45,94% |
| 2021 | -25,48% | -27,77% | -46,47% |
| 2022 | -18,47% | -33,27% | -42,53% |
| 2023 | -6,13% | -14,10% | -40,34% |
| 2024 | -21,78% | -23,36% | -51,61% |

Giorni richiesti, A: 7 ottobre 2016 +1,25%, 3 gennaio 2019 +0,53%, 5 agosto 2024 -1,49%; il peggiore è il 26 settembre 2022, -5,53%. Il 15 gennaio 2015 è fuori dai dati. Nessuna valuta porta guadagno: euro -44% e sterlina -107% del conto (somme di 9 anni). Per gamba: mattina -56%, pomeriggio -95%.

## Sensibilità alle versioni vicine
Aggiungere valute (B) o la finestra di Tokyo (C) peggiora. La differenza doppia rende negativi tutti gli anni di A. Controllo di spesa su A (tripla alle 07:00 di Londra dal 2020): -20,82% l'anno, Sharpe -1,30.

## Anomalie e possibili errori
* «Chiuso prima del calcolo» dice che le altre ore fisse di A non hanno dati regolari vicini. A quanto ricordo, alle 07:00 di Londra (08:00 di Francoforte) escono dati britannici forti dal 2020, e alle 8:15 di New York (14:15 di Francoforte) il rapporto privato sull'occupazione. NON verificato sui calendari ufficiali. Può solo peggiorare il risultato; l'esito non cambia.
* Lo studio citato nelle regole dava circa 13-16% lordo l'anno a una volta il conto; qui circa 5% (14-15% a tre volte). Le finestre non sono identiche.
* Buchi del 2023: 114 gambe saltate su 128 in tutto (A). Uscite oltre 5 minuti 115, uscite anticipate (nessun prezzo fino alle 16:59) 78.
* La differenza fra i prezzi è una media per ora misurata su un mese a campione l'anno, non il prezzo del minuto.
* Leva: 3,00 nominale, al massimo circa 3,12 dopo una perdita del mattino.

## Versioni non previste che proporrei (non eseguite)
Nessuna: ogni ritocco di ore o coppie sarebbe scelto dopo aver visto il risultato.

## Domande aperte
* La frase sui dati regolari vicini alle ore fisse va corretta per le prossime regole? (Non cambia questa prova.)

## Che cosa non è verificato
Calendari dei dati britannici e americani; prezzi contro una seconda fonte; spese contro un conto vero; il controllo a mano copre solo A.

## Letture delle regole
Vedi `AMBIGUITA.md`, punti 1-7.

## Tabelle complete (uscita del programma)
```

=== versione A === esame intero: no (netto non positivo; anni in perdita 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024; t robusto -2.99 sotto 3; probabilità 0.00 sotto 0,80)
operazioni 9216 (1024 l'anno) | rendimento/anno -16.68% | discesa -85.47% | Sharpe -1.00 | t robusto -2.99 | probabilita 0.000 | giorni 2336 efficaci 2336 | versioni 3
conto finale 1940 $ | somma giorni -151.18%
      netto_composto  somma  lordo  differenza  scarto  notte_pagata  notte_incassata  operazioni
2016           11.28  12.51  42.77       24.05    6.22           0.0              0.0        1036
2017          -13.62 -13.36  17.09       24.23    6.22           0.0              0.0        1036
2018          -26.78 -29.82   0.87       24.48    6.22           0.0              0.0        1036
2019          -20.67 -22.34   7.98       24.11    6.20           0.0              0.0        1034
2020          -22.12 -23.21  13.36       30.36    6.22           0.0              0.0        1036
2021          -25.48 -28.68   1.43       23.90    6.22           0.0              0.0        1036
2022          -18.47 -17.50  17.28       28.49    6.29           0.0              0.0        1040
2023           -6.13  -5.04  22.76       22.18    5.63           0.0              0.0         922
2024          -21.78 -23.73   6.95       24.35    6.34           0.0              0.0        1040
per coppia (somme in % del conto, 9 anni)
            L       D      S       N  operazioni  lordo_pb_op  spese_pb_op  netto_pb_op
coppia                                                                                 
EURUSD  80.55   97.16  27.77  -44.38        4609         1.17         1.81        -0.64
GBPUSD  49.95  128.99  27.76 -106.80        4607         0.72         2.27        -1.55
per gamba (somme in % del conto, 9 anni)
                L       D      S      N  operazioni  lordo_pb_op  spese_pb_op  netto_pb_op
gamba                                                                                     
mattina     83.81  111.58  28.21 -55.99        4662         1.20         2.00        -0.80
pomeriggio  46.70  114.57  27.32 -95.19        4554         0.68         2.08        -1.39
quota del netto per valuta contro dollaro: {'EUR': '-44.4% del conto', 'GBP': '-106.8% del conto'}
netto per gamba e anno (% conto)
gamba   mattina  pomeriggio
giorno                     
2016      -3.32       15.82
2017      -3.91       -9.44
2018      -1.14      -28.68
2019      -1.21      -21.13
2020     -10.28      -12.93
2021     -14.07      -14.62
2022       1.48      -18.98
2023      -8.81        3.77
2024     -14.74       -8.99
lordo per gamba e anno
gamba   mattina  pomeriggio
giorno                     
2016      11.39       31.38
2017      10.84        6.25
2018      13.77      -12.89
2019      13.42       -5.44
2020       7.68        5.68
2021       0.62        0.81
2022      18.85       -1.58
2023       6.78       15.98
2024       0.45        6.50
giorni peggiori: {'2016-10-07': '+1.25%', '2019-01-03': '+0.53%', '2024-08-05': '-1.49%'} | peggior giorno 2022-09-26 -5.53%
differenza doppia: rendimento/anno -35.24%, Sharpe -2.49, anni in perdita [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
senza spese (solo informazione): rendimento/anno +14.00%, Sharpe 0.86, t 2.58, anni in perdita [2018]
senza il 2023: rendimento/anno -17.91%, Sharpe -1.08, t -3.05
gambe saltate 128 su 9344; per anno: {2016: 4, 2017: 0, 2018: 0, 2019: 2, 2020: 4, 2021: 4, 2022: 0, 2023: 114, 2024: 0}
uscite oltre 5 minuti: 115; uscite prima (niente prezzi fino alle 16:59): 78; ordini con spesa x3: 40 gambe
leva nominale 3.00; massima stimata all'apertura dopo perdite nel giorno 3.115

=== versione B === esame intero: no (netto non positivo; anni in perdita 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024; t robusto -6.04 sotto 3; probabilità 0.00 sotto 0,80)
operazioni 32231 (3581 l'anno) | rendimento/anno -25.53% | discesa -94.16% | Sharpe -2.01 | t robusto -6.04 | probabilita 0.000 | giorni 2336 efficaci 2336 | versioni 3
conto finale 708 $ | somma giorni -255.67%
      netto_composto  somma  lordo  differenza  scarto  notte_pagata  notte_incassata  operazioni
2016           -9.96  -9.25  27.07       30.11    6.22           0.0              0.0        3628
2017          -23.40 -25.73  10.66       30.17    6.22           0.0              0.0        3626
2018          -32.65 -38.80  -2.44       30.14    6.22           0.0              0.0        3626
2019          -27.96 -32.42   3.88       30.10    6.21           0.0              0.0        3620
2020          -33.33 -39.14   6.84       39.76    6.22           0.0              0.0        3626
2021          -27.77 -31.86   4.34       29.98    6.22           0.0              0.0        3626
2022          -33.27 -38.34   5.36       37.42    6.29           0.0              0.0        3640
2023          -14.10 -14.23  19.79       28.42    5.59           0.0              0.0        3205
2024          -23.36 -25.90  10.98       30.56    6.33           0.0              0.0        3634
per coppia (somme in % del conto, 9 anni)
            L      D     S      N  operazioni  lordo_pb_op  spese_pb_op  netto_pb_op
coppia                                                                              
AUDUSD  11.60  50.85  7.93 -47.19        4606         0.59         2.98        -2.39
EURUSD  23.02  27.76  7.94 -12.68        4609         1.17         1.81        -0.64
GBPUSD  14.27  36.85  7.93 -30.52        4607         0.72         2.27        -1.55
NZDUSD   1.50  58.78  7.92 -65.20        4601         0.08         3.38        -3.31
USDCAD  23.52  38.80  7.92 -23.20        4601         1.19         2.37        -1.18
USDCHF  13.57  43.09  7.93 -37.44        4604         0.69         2.59        -1.90
USDJPY  -0.99  30.52  7.93 -39.44        4603        -0.05         1.95        -2.00
per gamba (somme in % del conto, 9 anni)
                L       D      S       N  operazioni  lordo_pb_op  spese_pb_op  netto_pb_op
gamba                                                                                      
mattina     72.26  140.83  28.22  -96.79       16320         1.03         2.42        -1.38
pomeriggio  14.22  145.82  27.28 -158.88       15911         0.21         2.54        -2.33
quota del netto per valuta contro dollaro: {'AUD': '-47.2% del conto', 'CAD': '-23.2% del conto', 'CHF': '-37.4% del conto', 'EUR': '-12.7% del conto', 'GBP': '-30.5% del conto', 'JPY': '-39.4% del conto', 'NZD': '-65.2% del conto'}
netto per gamba e anno (% conto)
gamba   mattina  pomeriggio
giorno                     
2016      -7.91       -1.34
2017      -9.80      -15.93
2018      -8.90      -29.90
2019     -10.61      -21.81
2020     -18.93      -20.21
2021     -14.36      -17.49
2022     -13.07      -25.27
2023      -5.26       -8.96
2024      -7.95      -17.95
lordo per gamba e anno
gamba   mattina  pomeriggio
giorno                     
2016       9.63       17.44
2017       7.84        2.82
2018       8.71      -11.15
2019       6.85       -2.97
2020       3.19        3.65
2021       3.24        1.10
2022       8.61       -3.25
2023      13.90        5.89
2024      10.29        0.69
giorni peggiori: {'2016-10-07': '+0.29%', '2019-01-03': '+0.38%', '2024-08-05': '-1.64%'} | peggior giorno 2016-12-14 -4.33%
differenza doppia: rendimento/anno -45.90%, Sharpe -4.27, anni in perdita [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
senza spese (solo informazione): rendimento/anno +9.01%, Sharpe 0.68, t 2.04, anni in perdita [2018]
senza il 2023: rendimento/anno -26.83%, Sharpe -2.13, t -6.03
gambe saltate 473 su 32704; per anno: {2016: 12, 2017: 0, 2018: 0, 2019: 6, 2020: 14, 2021: 14, 2022: 0, 2023: 421, 2024: 6}
uscite oltre 5 minuti: 378; uscite prima (niente prezzi fino alle 16:59): 254; ordini con spesa x3: 140 gambe
leva nominale 3.00; massima stimata all'apertura dopo perdite nel giorno 3.130

=== versione C === esame intero: no (netto non positivo; anni in perdita 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024; t robusto -8.67 sotto 3; probabilità 0.00 sotto 0,80)
operazioni 18427 (2047 l'anno) | rendimento/anno -45.01% | discesa -99.62% | Sharpe -3.02 | t robusto -8.67 | probabilita 0.000 | giorni 2336 efficaci 2138 | versioni 3
conto finale 46 $ | somma giorni -520.22%
      netto_composto  somma  lordo  differenza  scarto  notte_pagata  notte_incassata  operazioni
2016          -25.51 -26.57  38.57       52.72   12.43           0.0              0.0        2071
2017          -36.01 -43.15  22.50       53.24   12.41           0.0              0.0        2068
2018          -59.46 -88.40 -22.47       53.50   12.43           0.0              0.0        2072
2019          -50.02 -68.20  -3.29       52.52   12.39           0.0              0.0        2065
2020          -45.94 -59.07  27.68       74.31   12.44           0.0              0.0        2073
2021          -46.47 -61.55   3.29       52.40   12.44           0.0              0.0        2073
2022          -42.53 -51.69  24.05       63.21   12.53           0.0              0.0        2080
2023          -40.34 -50.17   9.67       48.67   11.17           0.0              0.0        1846
2024          -51.61 -71.42  -5.75       53.10   12.57           0.0              0.0        2079
per coppia (somme in % del conto, 9 anni)
            L       D      S       N  operazioni  lordo_pb_op  spese_pb_op  netto_pb_op
coppia                                                                                 
EURUSD  72.99  207.56  55.41 -189.98        9215         0.53         1.90        -1.37
GBPUSD  21.27  296.12  55.39 -330.24        9212         0.15         2.54        -2.39
per gamba (somme in % del conto, 9 anni)
                 L       D      S       N  operazioni  lordo_pb_op  spese_pb_op  netto_pb_op
gamba                                                                                       
mattina      83.81  111.58  28.21  -55.99        4662         1.20         2.00        -0.80
pomeriggio   46.70  114.57  27.32  -95.19        4554         0.68         2.08        -1.39
tokyo_dopo   39.10  117.97  28.00 -106.87        4666         0.56         2.09        -1.53
tokyo_prima -75.35  159.55  27.27 -262.18        4545        -1.11         2.74        -3.85
quota del netto per valuta contro dollaro: {'EUR': '-190.0% del conto', 'GBP': '-330.2% del conto'}
netto per gamba e anno (% conto)
gamba   mattina  pomeriggio  tokyo_dopo  tokyo_prima
giorno                                              
2016      -3.32       15.82      -19.84       -19.24
2017      -3.91       -9.44       -3.51       -26.29
2018      -1.14      -28.68      -14.04       -44.54
2019      -1.21      -21.13      -12.09       -33.76
2020     -10.28      -12.93        1.96       -37.82
2021     -14.07      -14.62      -11.60       -21.27
2022       1.48      -18.98      -11.04       -23.15
2023      -8.81        3.77      -15.14       -30.00
2024     -14.74       -8.99      -21.57       -26.12
lordo per gamba e anno
gamba   mattina  pomeriggio  tokyo_dopo  tokyo_prima
giorno                                              
2016      11.39       31.38       -4.40         0.20
2017      10.84        6.25       12.01        -6.61
2018      13.77      -12.89        1.39       -24.73
2019      13.42       -5.44        3.13       -14.40
2020       7.68        5.68       21.90        -7.59
2021       0.62        0.81        3.75        -1.89
2022      18.85       -1.58        7.01        -0.23
2023       6.78       15.98        0.53       -13.63
2024       0.45        6.50       -6.23        -6.47
giorni peggiori: {'2016-10-07': '+4.61%', '2019-01-03': '+1.37%', '2024-08-05': '-1.66%'} | peggior giorno 2016-06-24 -9.37%
differenza doppia: rendimento/anno -68.67%, Sharpe -5.94, anni in perdita [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
senza spese (solo informazione): rendimento/anno +9.04%, Sharpe 0.55, t 1.55, anni in perdita [2018, 2019, 2024]
senza il 2023: rendimento/anno -45.56%, Sharpe -3.03, t -8.02
gambe saltate 261 su 18688; per anno: {2016: 9, 2017: 4, 2018: 0, 2019: 7, 2020: 7, 2021: 7, 2022: 0, 2023: 226, 2024: 1}
uscite oltre 5 minuti: 115; uscite prima (niente prezzi fino alle 16:59): 83; ordini con spesa x3: 40 gambe
leva nominale 3.00; massima stimata all'apertura dopo perdite nel giorno 3.325

controllo di spesa su A (07:00 di Londra x3 dal 2020): rendimento/anno -20.82%, Sharpe -1.30, t -3.89, anni in perdita [2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
```
