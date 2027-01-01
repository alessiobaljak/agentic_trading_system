# Prova 005: tabelle

## Versione A

esame intero: no (netto non positivo; anni in perdita 2017, 2018, 2019, 2020, 2022, 2023, 2024; t robusto -4.03 sotto 3; probabilità 0.00 sotto 0,80)
operazioni 6213 (candidate 7331, rifiutate per tetto totale 290, per valuta 828); l'anno 690; giorni con operazioni 1483
rendimento l'anno -17.25%, discesa massima -84.9%, Sharpe -1.51, t robusto -4.03, probabilità 0.0001, giorni efficaci 1847 su 2336; conto finale 1825 $
per operazione, sul valore della posizione: lordo -0.0166% (errore raggruppato per giorno 0.0116%, t -1.43); netto -0.0527%; differenza 0.0319% (mediana 0.0276%); scarto 0.0041%; spese totali medie 0.0361%
sul conto, sommati 9 anni: lordo -51.5%, differenza -99.1%, scarto -12.9%, interessi pagati -0.414%, incassati 0.150%, netto -163.7%
finite allo stop 352 (5.7%), netto medio stop -0.967%, altre 0.002%; in guadagno 41.8%
entrate con salto (apertura oltre il livello) 97; entrate in finestra per 3: 226; uscite in finestra 6; passate oltre le 17:00 138; uscite dopo le 16:00 esatte 139; con P presa prima delle 16:00 156 (netto sul conto -6.52%)
massimo posizioni insieme 10 (leva 5.0 sul conto di inizio giornata); giorni-coppia senza P o rendimenti 2, senza minuti 19-15 6; lati non messi 76; due livelli nello stesso minuto 1

```
      operazioni lordo_medio netto_medio   stop   conto  sharpe discesa
anno                                                                   
2016         465      0.045%      0.012%   4.9%    1.2%    0.15  -15.2%
2017         615      0.012%     -0.022%   2.3%   -6.9%   -0.91   -9.2%
2018         777     -0.034%     -0.067%   3.5%  -23.2%   -3.34  -23.2%
2019         685     -0.024%     -0.057%   6.1%  -17.9%   -2.35  -21.2%
2020         812     -0.077%     -0.120%  11.6%  -39.3%   -3.03  -39.4%
2021         672      0.041%      0.008%   3.4%    2.3%    0.27   -7.2%
2022         856     -0.032%     -0.071%   6.9%  -27.2%   -1.99  -31.9%
2023         637     -0.019%     -0.060%   3.6%  -17.7%   -2.05  -18.7%
2024         694     -0.019%     -0.054%   6.8%  -17.5%   -2.20  -18.5%
```

### Conti accanto (spese diverse; non decidono)

```
                              netto_medio   l_anno sharpe anni_in_perdita
come deciso                      -0.0527%  -17.25%  -1.51               7
differenza metà e metà           -0.0520%  -17.06%  -1.49               7
differenza più cara delle due    -0.0576%  -18.65%  -1.65               7
differenza doppia                -0.0846%  -25.90%  -2.41               9
tutte le entrate per 3           -0.1139%  -33.06%  -3.21               9
senza spese (solo lordo)         -0.0166%   -6.22%  -0.48               6
```

Giorni peggiori (15/01/2015 è fuori dai dati): 2016-10-07: conto 0.05%, 5 operazioni; 2019-01-03: conto -1.08%, 3 operazioni; 2024-08-05: conto 0.56%, 10 operazioni
somma dei giorni: tutto -163.7%; solo 7/10/2016 e marzo 2020 -31.5%; senza quelli -132.2%; i 10 giorni migliori 57.2%

### Per valuta

```
    operazioni netto_con_la_valuta metà_per_valuta quota_del_netto lordo_metà
AUD       1629              -58.2%          -29.1%           17.8%     -13.2%
CAD       1564              -44.2%          -22.1%           13.5%      -6.7%
CHF       1627              -50.5%          -25.2%           15.4%      -9.5%
EUR       1648              -46.5%          -23.3%           14.2%     -11.1%
GBP       1494              -24.6%          -12.3%            7.5%       1.0%
JPY       1477              -19.6%           -9.8%            6.0%       1.5%
NZD       1551              -64.1%          -32.0%           19.6%     -14.2%
USD       1436              -19.6%           -9.8%            6.0%       0.6%
```

### Per coppia

```
        operazioni  lordo   netto differenza lordo_medio
coppia                                                  
AUDCAD         250  -6.6%  -12.3%     0.042%     -0.052%
AUDCHF         240  -9.2%  -14.9%     0.043%     -0.077%
AUDJPY         216  -1.0%   -4.4%     0.028%     -0.009%
AUDNZD         272  -8.1%  -13.6%     0.036%     -0.060%
AUDUSD         197   0.4%   -3.1%     0.031%      0.004%
CADCHF         230  -0.8%   -5.8%     0.040%     -0.007%
CADJPY         204   3.3%   -0.1%     0.029%      0.032%
CHFJPY         220   0.0%   -3.5%     0.028%      0.000%
EURAUD         239  -3.4%   -7.2%     0.028%     -0.028%
EURCAD         240  -5.5%   -9.3%     0.028%     -0.046%
EURCHF         291  -7.4%  -11.6%     0.025%     -0.051%
EURGBP         220   3.9%    0.9%     0.024%      0.036%
EURJPY         216  -2.6%   -5.2%     0.020%     -0.024%
EURNZD         223  -3.7%   -8.3%     0.037%     -0.033%
EURUSD         219  -3.6%   -5.8%     0.016%     -0.032%
GBPAUD         215   1.5%   -2.8%     0.035%      0.014%
GBPCAD         199   2.5%   -1.3%     0.034%      0.025%
GBPCHF         223   1.6%   -2.4%     0.032%      0.014%
GBPJPY         215  -1.3%   -4.7%     0.027%     -0.012%
GBPNZD         216  -6.4%  -11.8%     0.046%     -0.059%
GBPUSD         206   0.4%   -2.4%     0.023%      0.003%
NZDCAD         242  -4.1%  -10.5%     0.049%     -0.034%
NZDCHF         207  -7.6%  -13.5%     0.053%     -0.073%
NZDJPY         199   2.3%   -1.6%     0.035%      0.023%
NZDUSD         192  -0.7%   -4.8%     0.038%     -0.008%
USDCAD         199  -2.2%   -4.8%     0.022%     -0.022%
USDCHF         216   4.5%    1.2%     0.025%      0.041%
USDJPY         207   2.4%    0.0%     0.019%      0.023%
```

Per verso: vendute 2809, lordo -0.0152%, netto -0.0556%; comprate 3404, lordo -0.0177%, netto -0.0503%

## Versione B

esame intero: no (netto non positivo; anni in perdita 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024; t robusto -5.96 sotto 3; probabilità 0.00 sotto 0,80)
operazioni 13145 (candidate 16706, rifiutate per tetto totale 1439, per valuta 2122); l'anno 1461; giorni con operazioni 2049
rendimento l'anno -29.19%, discesa massima -96.3%, Sharpe -2.09, t robusto -5.96, probabilità 0.0000, giorni efficaci 2105 su 2336; conto finale 450 $
per operazione, sul valore della posizione: lordo -0.0089% (errore raggruppato per giorno 0.0072%, t -1.24); netto -0.0455%; differenza 0.0322% (mediana 0.0275%); scarto 0.0042%; spese totali medie 0.0365%
sul conto, sommati 9 anni: lordo -58.8%, differenza -211.9%, scarto -27.5%, interessi pagati -0.913%, incassati 0.221%, netto -298.8%
finite allo stop 1244 (9.5%), netto medio stop -0.725%, altre 0.026%; in guadagno 42.9%
entrate con salto (apertura oltre il livello) 188; entrate in finestra per 3: 570; uscite in finestra 40; passate oltre le 17:00 285; uscite dopo le 16:00 esatte 293; con P presa prima delle 16:00 381 (netto sul conto -12.58%)
massimo posizioni insieme 10 (leva 5.0 sul conto di inizio giornata); giorni-coppia senza P o rendimenti 2, senza minuti 19-15 6; lati non messi 196; due livelli nello stesso minuto 0

```
      operazioni lordo_medio netto_medio   stop   conto  sharpe discesa
anno                                                                   
2016        1049     -0.010%     -0.042%   9.6%  -21.9%   -0.94  -34.2%
2017        1416      0.007%     -0.027%   6.4%  -18.0%   -1.53  -19.9%
2018        1618     -0.005%     -0.038%   8.4%  -26.9%   -2.53  -29.7%
2019        1446     -0.020%     -0.052%  10.2%  -31.9%   -3.18  -36.0%
2020        1563     -0.028%     -0.072%  12.8%  -44.1%   -3.00  -45.1%
2021        1433      0.033%      0.001%   7.0%   -0.1%    0.06  -10.1%
2022        1729     -0.023%     -0.064%  11.0%  -43.7%   -2.74  -46.4%
2023        1421     -0.017%     -0.060%   8.5%  -35.2%   -3.09  -35.9%
2024        1470     -0.013%     -0.049%  10.7%  -30.8%   -3.11  -31.9%
```

### Conti accanto (spese diverse; non decidono)

```
                              netto_medio   l_anno sharpe anni_in_perdita
come deciso                      -0.0455%  -29.19%  -2.09               9
differenza metà e metà           -0.0445%  -28.69%  -2.05               8
differenza più cara delle due    -0.0501%  -31.56%  -2.31               9
differenza doppia                -0.0777%  -44.09%  -3.55               9
tutte le entrate per 3           -0.1061%  -54.63%  -4.81               9
senza spese (solo lordo)         -0.0089%   -7.45%  -0.42               7
```

Giorni peggiori (15/01/2015 è fuori dai dati): 2016-10-07: conto 0.77%, 10 operazioni; 2019-01-03: conto -1.91%, 7 operazioni; 2024-08-05: conto 1.24%, 10 operazioni
somma dei giorni: tutto -298.8%; solo 7/10/2016 e marzo 2020 -26.1%; senza quelli -272.7%; i 10 giorni migliori 68.1%

### Per valuta

```
    operazioni netto_con_la_valuta metà_per_valuta quota_del_netto lordo_metà
AUD       3461              -85.9%          -43.0%           14.4%      -9.2%
CAD       3306              -74.4%          -37.2%           12.4%      -2.9%
CHF       3414              -83.9%          -42.0%           14.0%      -8.0%
EUR       3491              -79.6%          -39.8%           13.3%     -13.7%
GBP       3134              -57.1%          -28.6%            9.6%      -0.5%
JPY       3013              -58.2%          -29.1%            9.7%      -6.1%
NZD       3344             -112.9%          -56.5%           18.9%     -18.5%
USD       3127              -45.5%          -22.8%            7.6%       0.0%
```

### Per coppia

```
        operazioni   lordo   netto differenza lordo_medio
coppia                                                   
AUDCAD         549   -6.8%  -20.3%     0.045%     -0.025%
AUDCHF         505   -3.6%  -15.5%     0.043%     -0.014%
AUDJPY         449   -1.2%   -8.3%     0.027%     -0.005%
AUDNZD         558   -9.4%  -20.2%     0.035%     -0.034%
AUDUSD         455    5.2%   -2.9%     0.031%      0.023%
CADCHF         484    0.5%  -11.0%     0.043%      0.002%
CADJPY         410    4.7%   -2.0%     0.028%      0.023%
CHFJPY         481    0.4%   -7.6%     0.029%      0.002%
EURAUD         494   -0.5%   -8.2%     0.027%     -0.002%
EURCAD         470   -2.5%  -10.7%     0.030%     -0.011%
EURCHF         556   -7.2%  -15.3%     0.025%     -0.026%
EURGBP         503    2.1%   -4.8%     0.023%      0.008%
EURJPY         478   -9.6%  -15.5%     0.020%     -0.040%
EURNZD         511   -5.1%  -15.5%     0.037%     -0.020%
EURUSD         479   -4.6%   -9.7%     0.017%     -0.019%
GBPAUD         451   -2.0%  -10.6%     0.034%     -0.009%
GBPCAD         447    4.2%   -4.7%     0.036%      0.019%
GBPCHF         465    4.2%   -4.5%     0.033%      0.018%
GBPJPY         377   -6.3%  -12.1%     0.026%     -0.033%
GBPNZD         453   -4.7%  -16.2%     0.047%     -0.021%
GBPUSD         438    1.4%   -4.2%     0.021%      0.006%
NZDCAD         499   -3.4%  -17.1%     0.051%     -0.014%
NZDCHF         462  -10.9%  -23.5%     0.050%     -0.047%
NZDJPY         416   -1.8%   -9.8%     0.034%     -0.008%
NZDUSD         445   -1.7%  -10.6%     0.036%     -0.008%
USDCAD         447   -2.4%   -8.6%     0.023%     -0.011%
USDCHF         461    0.7%   -6.5%     0.027%      0.003%
USDJPY         402    1.6%   -3.0%     0.018%      0.008%
```

Per verso: vendute 5789, lordo -0.0094%, netto -0.0503%; comprate 7356, lordo -0.0086%, netto -0.0416%

## Versione C

esame intero: no (netto non positivo; anni in perdita 2017, 2018, 2019, 2020, 2022, 2023, 2024; t robusto -3.71 sotto 3; probabilità 0.00 sotto 0,80)
operazioni 6119 (candidate 7331, rifiutate per tetto totale 379, per valuta 833); l'anno 680; giorni con operazioni 1483
rendimento l'anno -14.68%, discesa massima -80.9%, Sharpe -1.27, t robusto -3.71, probabilità 0.0001, giorni efficaci 2222 su 2336; conto finale 2402 $
per operazione, sul valore della posizione: lordo -0.0083% (errore raggruppato per giorno 0.0117%, t -0.71); netto -0.0445%; differenza 0.0320% (mediana 0.0277%); scarto 0.0041%; spese totali medie 0.0362%
sul conto, sommati 9 anni: lordo -25.4%, differenza -97.9%, scarto -12.7%, interessi pagati -0.422%, incassati 0.165%, netto -136.3%
finite allo stop 0 (0.0%), netto medio stop -, altre -0.045%; in guadagno 42.2%
entrate con salto (apertura oltre il livello) 95; entrate in finestra per 3: 225; uscite in finestra 0; passate oltre le 17:00 141; uscite dopo le 16:00 esatte 142; con P presa prima delle 16:00 155 (netto sul conto -4.52%)
massimo posizioni insieme 10 (leva 5.0 sul conto di inizio giornata); giorni-coppia senza P o rendimenti 2, senza minuti 19-15 6; lati non messi 76; due livelli nello stesso minuto 1

```
      operazioni lordo_medio netto_medio  stop   conto  sharpe discesa
anno                                                                  
2016         462      0.055%      0.022%  0.0%    3.5%    0.27  -16.5%
2017         611      0.018%     -0.016%  0.0%   -5.0%   -0.64   -8.6%
2018         775     -0.036%     -0.069%  0.0%  -23.6%   -3.34  -23.6%
2019         677     -0.010%     -0.043%  0.0%  -13.7%   -1.93  -17.4%
2020         766     -0.052%     -0.095%  0.0%  -31.4%   -2.44  -31.5%
2021         668      0.042%      0.010%  0.0%    2.7%    0.31   -7.3%
2022         845     -0.028%     -0.068%  0.0%  -25.8%   -1.85  -30.7%
2023         635     -0.014%     -0.055%  0.0%  -16.3%   -1.97  -17.2%
2024         680     -0.012%     -0.048%  0.0%  -15.4%   -1.70  -16.5%
```

### Conti accanto (spese diverse; non decidono)

```
                              netto_medio   l_anno sharpe anni_in_perdita
come deciso                      -0.0445%  -14.68%  -1.27               7
differenza metà e metà           -0.0439%  -14.49%  -1.25               7
differenza più cara delle due    -0.0497%  -16.16%  -1.41               7
differenza doppia                -0.0765%  -23.50%  -2.17               9
tutte le entrate per 3           -0.1060%  -30.81%  -2.99               9
senza spese (solo lordo)         -0.0083%   -3.45%  -0.24               6
```

Giorni peggiori (15/01/2015 è fuori dai dati): 2016-10-07: conto 0.05%, 5 operazioni; 2019-01-03: conto -0.99%, 3 operazioni; 2024-08-05: conto 0.77%, 10 operazioni
somma dei giorni: tutto -136.3%; solo 7/10/2016 e marzo 2020 -19.0%; senza quelli -117.3%; i 10 giorni migliori 56.7%

### Per valuta

```
    operazioni netto_con_la_valuta metà_per_valuta quota_del_netto lordo_metà
AUD       1612              -54.8%          -27.4%           20.1%     -11.6%
CAD       1535              -38.1%          -19.1%           14.0%      -3.9%
CHF       1606              -40.3%          -20.2%           14.8%      -4.5%
EUR       1625              -43.8%          -21.9%           16.1%      -9.9%
GBP       1461              -14.7%           -7.4%            5.4%       5.7%
JPY       1459              -15.6%           -7.8%            5.7%       3.5%
NZD       1531              -50.5%          -25.3%           18.5%      -7.6%
USD       1409              -14.7%           -7.4%            5.4%       2.9%
```

### Per coppia

```
        operazioni  lordo   netto differenza lordo_medio
coppia                                                  
AUDCAD         248  -6.4%  -12.1%     0.042%     -0.051%
AUDCHF         239  -9.2%  -14.8%     0.043%     -0.077%
AUDJPY         215  -0.8%   -4.3%     0.028%     -0.007%
AUDNZD         269  -5.5%  -10.8%     0.036%     -0.041%
AUDUSD         192  -0.1%   -3.5%     0.031%     -0.001%
CADCHF         222   0.3%   -4.6%     0.040%      0.003%
CADJPY         201   2.9%   -0.5%     0.029%      0.029%
CHFJPY         219   1.7%   -1.8%     0.028%      0.016%
EURAUD         236  -4.5%   -8.2%     0.028%     -0.038%
EURCAD         235  -5.8%   -9.6%     0.028%     -0.049%
EURCHF         289  -6.1%  -10.3%     0.025%     -0.042%
EURGBP         214   5.0%    2.0%     0.024%      0.047%
EURJPY         215  -2.7%   -5.3%     0.020%     -0.025%
EURNZD         221  -2.1%   -6.7%     0.037%     -0.019%
EURUSD         215  -3.6%   -5.8%     0.016%     -0.034%
GBPAUD         213   3.2%   -1.0%     0.035%      0.030%
GBPCAD         194   4.1%    0.4%     0.034%      0.043%
GBPCHF         217   4.3%    0.5%     0.032%      0.040%
GBPJPY         210  -2.0%   -5.4%     0.028%     -0.019%
GBPNZD         213  -4.3%   -9.6%     0.046%     -0.040%
GBPUSD         200   1.0%   -1.7%     0.023%      0.010%
NZDCAD         238  -1.1%   -7.4%     0.049%     -0.010%
NZDCHF         206  -4.1%  -10.0%     0.053%     -0.040%
NZDJPY         196   1.8%   -2.0%     0.035%      0.019%
NZDUSD         188   0.1%   -3.9%     0.038%      0.001%
USDCAD         197  -1.8%   -4.3%     0.022%     -0.018%
USDCHF         214   4.0%    0.8%     0.026%      0.037%
USDJPY         203   6.1%    3.8%     0.019%      0.060%
```

Per verso: vendute 2765, lordo -0.0088%, netto -0.0496%; comprate 3354, lordo -0.0079%, netto -0.0404%
