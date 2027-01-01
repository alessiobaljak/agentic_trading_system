# Prova 014: giornata stretta e poi rottura, risultati (1° gennaio 2027, solo 2016-2024)

## Riepilogo
**Esame intero: no**, in tutte le letture. Il guadagno prima delle spese è quasi nullo (0,0029% per operazione, 28 coppie, versione A) e la spesa media è 0,045%.

| Lettura | Netto positivo | Anni in perdita | t robusto (da 3) | Probabilità (da 0,80) | Esito |
|---|---|---|---|---|---|
| 1. Le 28, A (decide) | no, -13,0% l'anno | tutti i 9 (2016-2024) | -6,78 | 0,00 | esame intero: no |
| 1. Le 28, B (decide) | no, -13,8% l'anno | tutti i 9 | -8,01 | 0,00 | esame intero: no |
| 1. Le 28, C (decide) | no, -20,9% l'anno | tutti i 9 | -7,83 | 0,00 | esame intero: no |
| 2. Le altre 20, A | no, -22,5% l'anno | tutti i 9 | -10,08 | 0,00 (anche con una versione sola) | esame intero: no |
| 3. Ognuna delle 48 da sola, A | 1 su 48 (EURJPY, +0,23% l'anno) | nessuna coppia senza anni in perdita | il più alto 0,41 | tutte 0,00 | nessuna passa |
| Tutte le 48 insieme (solo riportata) | no, -30,8% l'anno | tutti i 9 | -11,28 | 0,00 | solo riportata |

## La prova come è scritta
`REGOLE.md` (salvata in git prima del calcolo). Letture scelte, chiuse prima di ogni rendimento: `AMBIGUITA.md`.

## Implementazione
`motore.py` (segnale, ordini, spese, interessi), `conti.py` (quote, tetto, letture, esami, registro), `controllo.py` (controllo a mano). Non salvati in git (nessun commit fatto dal ricercatore). Nessun numero a caso nel calcolo; il controllo a mano usa il seme 14.

## Versioni provate
Tre (A, B, C), nessun'altra. Registro `varianti.csv`: 5 righe di gruppo e 48 righe di coppie singole (versione A).

## Risultati per versione
| | A | B | C | altre 20 | tutte 48 |
|---|---|---|---|---|---|
| Operazioni | 5.837 | 5.934 | 9.444 | 5.166 | 9.908 |
| Saltate dal tetto di 4 volte | 230 | 133 | 812 | 46 | 1.371 |
| Rendimento l'anno | -13,0% | -13,8% | -20,9% | -22,5% | -30,8% |
| Discesa più grande | -71,6% | -73,7% | -88,1% | -89,9% | -96,4% |
| Sharpe (260 giorni) | -2,27 | -2,72 | -2,77 | -3,36 | -3,84 |
| Conto finale da 10.000 $ | 2.856 | 2.638 | 1.211 | 1.015 | 364 |
| Media per operazione prima delle spese | +0,0029% | +0,0025% | +0,0011% | +0,0226% | +0,0101% |
| Media per operazione dopo le spese | -0,0424% | -0,0446% | -0,0440% | -0,0875% | -0,0661% |
| di cui differenza fra i prezzi | 0,0293% | 0,0282% | 0,0293% | 0,0694% | 0,0483% |
| di cui scarto | 0,0040% | 0,0040% | 0,0040% | 0,0167% | 0,0100% |
| di cui spesa in più per le notizie | 0,0119% | 0,0147% | 0,0117% | 0,0227% | 0,0172% |
| Interessi pagati / incassati per operazione | 0,0001% / 0,0001% | 0,0001% / 0,0000% | 0,0001% / 0,0001% | 0,0007% / 0,0003% | 0,0004% / 0,0002% |
| Uscite per protezione | 19% | 46% | 16% | 19% | 19% |
| Operazioni in guadagno | 44% | 38% | 44% | 35% | 40% |
| Rendimento l'anno con differenza doppia | -23,7% | -24,9% | -35,9% | -40,0% | -51,3% |
| 7 ottobre 2016 | +0,33% | -0,76% | +0,33% | -0,19% | +0,15% |
| 3 gennaio 2019 e 5 agosto 2024 | 0 | 0 | 0 | 0 | 0 |

Il 15 gennaio 2015 è fuori dal periodo. Lira turca, altre 20 con 20 punti in più di interessi: resta «no» (-22,5% l'anno; la differenza è 0,7% del conto in 9 anni); nelle 28 non ci sono lire.

**Quota per valuta.** Il totale è negativo: nessuna valuta «porta» il guadagno. Nelle 28 tutte le otto valute sono in perdita. Nelle 28 (versione A) solo tre coppie contribuiscono in guadagno: EURJPY +1,4%, GBPJPY +0,6%, GBPCHF +0,2% del conto in 9 anni.

## Risultati per anno
| Anno | A | B | C | altre 20 | tutte 48 |
|---|---|---|---|---|---|
| 2016 | -22.3% | -25.1% | -23.1% | -20.2% | -34.7% |
| 2017 | -12.2% | -14.2% | -24.4% | -14.1% | -25.1% |
| 2018 | -5.4% | -7.1% | -16.6% | -18.8% | -22.3% |
| 2019 | -9.9% | -10.1% | -20.1% | -19.5% | -29.7% |
| 2020 | -3.1% | -1.2% | -12.4% | -35.4% | -35.3% |
| 2021 | -13.9% | -15.3% | -17.7% | -19.7% | -27.2% |
| 2022 | -19.3% | -17.3% | -26.3% | -22.2% | -36.1% |
| 2023 | -22.1% | -20.0% | -30.6% | -27.2% | -38.8% |
| 2024 | -6.3% | -11.1% | -15.3% | -23.0% | -26.1% |

| Anno (A, 28 coppie) | operazioni | media prima delle spese | media dopo | differenze | scarto | notizie | interessi pagati | incassati |
|---|---|---|---|---|---|---|---|---|
| 2016 | 635 | -0.035% | -0.079% | 8.4% | 1.3% | 4.0% | 0.00% | 0.00% |
| 2017 | 684 | +0.004% | -0.037% | 9.1% | 1.4% | 3.8% | 0.00% | 0.00% |
| 2018 | 608 | +0.023% | -0.018% | 8.0% | 1.2% | 3.3% | 0.00% | 0.00% |
| 2019 | 690 | +0.012% | -0.029% | 9.1% | 1.4% | 3.6% | 0.03% | 0.01% |
| 2020 | 619 | +0.046% | -0.009% | 12.3% | 1.2% | 3.6% | 0.00% | 0.00% |
| 2021 | 664 | -0.004% | -0.045% | 8.8% | 1.3% | 3.5% | 0.00% | 0.00% |
| 2022 | 658 | -0.015% | -0.065% | 10.7% | 1.3% | 4.3% | 0.00% | 0.00% |
| 2023 | 653 | -0.027% | -0.076% | 10.5% | 1.3% | 4.2% | 0.26% | 0.16% |
| 2024 | 626 | +0.024% | -0.021% | 8.5% | 1.2% | 4.3% | 0.05% | 0.01% |

**A**, netto per coppia (frazione del conto, somma 2016-2024): EURJPY +1.4%, GBPJPY +0.6%, GBPCHF +0.2%, AUDJPY -0.4%, USDJPY -1.9%, EURGBP -2.1%, NZDJPY -2.1%, AUDCAD -2.3%, GBPAUD -2.6%, EURUSD -2.8%, GBPUSD -3.7%, EURAUD -4.0%, NZDUSD -4.6%, USDCHF -4.6%, EURCHF -4.8%, AUDNZD -5.5%, CADJPY -5.5%, EURNZD -5.6%, EURCAD -5.8%, USDCAD -6.0%, NZDCHF -6.0%, AUDUSD -6.8%, GBPNZD -6.9%, CADCHF -7.1%, GBPCAD -7.7%, AUDCHF -7.8%, CHFJPY -9.6%, NZDCAD -9.8%
Per valuta: AUD -29.3%, CAD -44.2%, CHF -39.7%, EUR -23.8%, GBP -22.0%, JPY -17.6%, NZD -40.4%, USD -30.3%
Esposizione massima netta per valuta (volte il conto, lunga/corta): AUD 2.0/-2.5, CAD 2.5/-2.0, CHF 2.0/-2.0, EUR 2.0/-2.0, GBP 2.5/-3.0, JPY 2.5/-2.5, NZD 2.5/-2.5, USD 2.5/-2.0

**B**, netto per coppia (frazione del conto, somma 2016-2024): GBPJPY +0.5%, EURJPY -0.3%, AUDJPY -0.6%, USDJPY -0.8%, GBPCHF -0.8%, EURUSD -1.6%, GBPUSD -1.8%, NZDJPY -1.9%, AUDUSD -3.4%, AUDCAD -3.7%, EURGBP -4.3%, EURAUD -4.8%, GBPAUD -5.3%, CADJPY -5.3%, EURCHF -5.5%, NZDUSD -5.7%, USDCHF -5.8%, USDCAD -5.9%, AUDNZD -6.5%, EURNZD -6.6%, AUDCHF -6.9%, GBPNZD -7.3%, NZDCHF -7.3%, CADCHF -7.4%, NZDCAD -7.6%, EURCAD -7.6%, GBPCAD -8.8%, CHFJPY -8.9%
Per valuta: AUD -31.2%, CAD -46.3%, CHF -42.7%, EUR -30.7%, GBP -27.9%, JPY -17.3%, NZD -42.9%, USD -25.0%
Esposizione massima netta per valuta (volte il conto, lunga/corta): AUD 2.0/-2.5, CAD 2.5/-2.0, CHF 2.0/-2.0, EUR 2.0/-2.0, GBP 2.5/-2.5, JPY 2.5/-2.5, NZD 2.5/-2.5, USD 2.5/-2.0

**C**, netto per coppia (frazione del conto, somma 2016-2024): AUDJPY +0.4%, EURJPY -0.5%, GBPJPY -0.6%, USDJPY -1.5%, GBPAUD -1.8%, EURUSD -3.8%, EURAUD -5.5%, EURNZD -5.6%, CADJPY -5.7%, GBPCHF -6.1%, NZDJPY -6.3%, NZDCHF -6.6%, AUDUSD -7.4%, EURCHF -7.6%, NZDUSD -7.8%, GBPUSD -8.1%, USDCHF -8.1%, USDCAD -8.8%, AUDCAD -8.9%, EURCAD -9.2%, EURGBP -9.7%, AUDCHF -9.7%, AUDNZD -10.2%, CADCHF -12.0%, GBPNZD -12.3%, CHFJPY -12.5%, NZDCAD -14.8%, GBPCAD -17.4%
Per valuta: AUD -43.0%, CAD -76.6%, CHF -62.6%, EUR -41.9%, GBP -56.0%, JPY -26.6%, NZD -63.6%, USD -45.5%
Esposizione massima netta per valuta (volte il conto, lunga/corta): AUD 2.5/-2.5, CAD 2.5/-2.5, CHF 2.5/-2.5, EUR 2.5/-2.5, GBP 2.5/-3.0, JPY 2.5/-2.5, NZD 2.5/-2.5, USD 3.0/-2.5

**A20**, netto per coppia (frazione del conto, somma 2016-2024): USDMXN -0.6%, USDSGD -3.3%, USDDKK -3.9%, USDHKD -4.6%, SGDJPY -5.6%, EURDKK -6.0%, USDZAR -6.0%, USDSEK -8.8%, USDPLN -9.0%, USDTRY -10.2%, EURNOK -10.4%, USDCZK -11.7%, USDNOK -12.8%, EURCZK -13.3%, EURSEK -15.8%, ZARJPY -18.2%, USDHUF -18.6%, EURHUF -19.5%, EURPLN -20.2%, EURTRY -27.6%
Per valuta: CZK -25.0%, DKK -9.9%, EUR -112.9%, HKD -4.6%, HUF -38.1%, JPY -23.8%, MXN -0.6%, NOK -23.2%, PLN -29.3%, SEK -24.6%, SGD -8.9%, TRY -37.8%, USD -89.5%, ZAR -24.2%
Esposizione massima netta per valuta (volte il conto, lunga/corta): CZK 1.0/-1.0, DKK 1.0/-1.0, EUR 2.0/-2.0, HKD 0.5/-0.5, HUF 1.0/-1.0, JPY 1.0/-1.0, MXN 0.5/-0.5, NOK 1.0/-1.0, PLN 1.0/-1.0, SEK 1.0/-1.0, SGD 1.0/-1.0, TRY 1.0/-1.0, USD 3.0/-4.0, ZAR 1.0/-1.0

**A48**, netto per coppia (frazione del conto, somma 2016-2024): AUDJPY +0.6%, EURJPY +0.5%, GBPJPY +0.3%, GBPCHF -0.7%, USDMXN -1.5%, NZDJPY -1.7%, EURGBP -2.0%, USDJPY -2.3%, EURUSD -2.5%, AUDCAD -2.5%, USDSGD -2.7%, GBPAUD -3.0%, USDDKK -3.3%, USDZAR -3.5%, EURAUD -3.9%, GBPUSD -3.9%, USDHKD -4.2%, USDCHF -4.5%, NZDUSD -4.6%, EURCAD -4.7%, AUDNZD -4.8%, SGDJPY -4.9%, EURNZD -5.0%, EURCHF -5.2%, AUDUSD -5.2%, EURDKK -5.3%, NZDCHF -5.5%, CADCHF -5.6%, USDCAD -5.9%, CADJPY -6.1%, USDSEK -6.4%, GBPNZD -6.4%, USDCZK -7.4%, GBPCAD -7.5%, USDPLN -8.1%, AUDCHF -8.1%, NZDCAD -8.4%, CHFJPY -9.6%, EURNOK -9.9%, USDTRY -10.8%, EURCZK -11.1%, EURSEK -15.2%, USDNOK -15.7%, USDHUF -16.9%, EURHUF -18.3%, EURPLN -19.3%, ZARJPY -19.5%, EURTRY -25.0%
Per valuta: AUD -26.9%, CAD -40.6%, CHF -39.2%, CZK -18.5%, DKK -8.6%, EUR -126.9%, GBP -23.1%, HKD -4.2%, HUF -35.2%, JPY -42.6%, MXN -1.5%, NOK -25.6%, NZD -36.4%, PLN -27.4%, SEK -21.6%, SGD -7.6%, TRY -35.7%, USD -109.4%, ZAR -23.0%
Esposizione massima netta per valuta (volte il conto, lunga/corta): AUD 2.0/-2.5, CAD 2.5/-2.0, CHF 2.0/-2.0, CZK 1.0/-1.0, DKK 1.0/-1.0, EUR 2.5/-3.0, GBP 2.5/-2.5, HKD 0.5/-0.5, HUF 1.0/-1.0, JPY 3.0/-3.0, MXN 0.5/-0.5, NOK 1.0/-1.0, NZD 2.5/-2.5, PLN 1.0/-1.0, SEK 1.0/-1.0, SGD 1.0/-1.0, TRY 1.0/-1.0, USD 4.0/-3.0, ZAR 1.0/-1.0

## Le 48 coppie da sole (versione A, 1 volta il conto)
Tabella intera in `per_coppia.csv`. In guadagno: 1 su 48 come conto composto (EURJPY); 4 su 48 come media per operazione (EURJPY, AUDJPY, USDMXN, GBPJPY). Prima delle spese 29 su 48 hanno media positiva. Passano: nessuna.

| | Coppia | Rendimento l'anno | Media prima / dopo | Anni in perdita |
|---|---|---|---|---|
| 1 | EURJPY | +0,23% | +0,043% / +0,011% | 2016, 2020, 2024 |
| 2 | AUDJPY | -0,01% | +0,040% / +0,000% | 2017, 2018, 2019, 2022 |
| 3 | USDMXN | -0,01% | +0,086% / +0,001% | 2016, 2019, 2023, 2024 |
| 4 | GBPJPY | -0,02% | +0,040% / +0,000% | 2018, 2019, 2022, 2023 |
| 5 | GBPCHF | -0,06% | +0,043% / -0,001% | 7 anni |
| 44 | USDHUF | -3,96% | +0,042% / -0,128% | tutti |
| 45 | ZARJPY | -4,09% | +0,047% / -0,148% | 7 anni |
| 46 | EURHUF | -4,31% | +0,005% / -0,127% | tutti |
| 47 | EURPLN | -4,37% | -0,026% / -0,132% | tutti |
| 48 | EURTRY | -6,10% | -0,011% / -0,218% | 8 anni |

## Segnali e giorni saltati (48 coppie)
| | A e B | C |
|---|---|---|
| Segnali | 17.320 | 29.510 |
| di cui con un ieri di meno di 1.000 minuti | 1.554 | 2.423 |
| Saltati: manca il prezzo delle 7:00 | 119 | 221 |
| Saltati: già fuori alle 7:00 | 4.491 | 7.175 |
| Nessun bordo toccato | 1.431 | 3.225 |
| Ordini riempiti | 11.279 | 18.889 |

Per coppia in `segnali.csv`.

## Controllo a mano (prima del calcolo intero)
Tre operazioni di A di coppie diverse, scelte con il seme 14 e rifatte minuto per minuto (`controllo.py`). Ore di Greenwich.

```
== EURUSD 2020-04-28 lato -1 motivo protezione
 ampiezze dei 7 giorni: [0.00807, 0.00556, 0.00637, 0.0082, 0.00906, 0.01023, 0.0049] | ieri il più stretto: True
 lordo -0.004532 differenza 0.000137 scarto 0.000040 notizie 0.000000 notti 0 interessi -0.000000/0.000000
 netto motore -0.004722 | a mano da prezzi meno notizie -0.004722 | lordo-differenza-scarto-notizie -0.004710
== EURGBP 2019-12-06 lato +1 motivo protezione
 ampiezze dei 7 giorni: [0.0075, 0.00324, 0.00327, 0.00604, 0.00524, 0.00782, 0.00254] | ieri il più stretto: True
 lordo -0.003004 differenza 0.000192 scarto 0.000040 notizie 0.000000 notti 0 interessi -0.000000/0.000000
 netto motore -0.003235 | a mano da prezzi meno notizie -0.003235 | lordo-differenza-scarto-notizie -0.003236
== GBPJPY 2019-04-23 lato -1 motivo protezione
 ampiezze dei 7 giorni: [1.31999, 0.649, 0.74101, 0.465, 0.826, 0.313, 0.29799] | ieri il più stretto: True
 lordo -0.002052 differenza 0.000201 scarto 0.000040 notizie 0.000000 notti 0 interessi -0.000000/0.000000
 netto motore -0.002297 | a mano da prezzi meno notizie -0.002297 | lordo-differenza-scarto-notizie -0.002293
```

In tutte e tre: giorno stretto confermato sui 7 giorni, stessa ora e stesso prezzo di entrata e uscita, netto uguale; nessuna notizia e nessuna notte (chiuse prima delle 17:00 di New York).

Due controlli in più, fatti dopo il calcolo, su una spesa per notizie e su una notte:
```
GBPUSD 1 2016-02-26 08:07:00 2016-02-26 15:00:00 protezione lordo -0.006923 diff 0.000168 sc 0.000040 notizie 0.000365 int -0.0000000/0.0000000 netto -0.007495
USDTRY -1 2019-12-25 07:37:00 2019-12-25 22:00:00 orario lordo -0.000089 diff 0.001404 sc 0.000200 notizie 0.000000 int -0.0000000/0.0001771 netto -0.001519
   notti [] None None
```

GBPUSD: uscita alle 10:00 di New York, spesa in più 2 x 0,000163 + 2 x 0,00002 = 0,000366, torna. USDTRY: giorno di Natale, uscita alle 17:00 di New York, una notte incassata (tassi circa 12% e 1,75%, margine 4%, 1/360: 0,00018), torna; la riga «notti []» è un difetto dello script di controllo (usa la data di Greenwich), non del motore.

## Sensibilità alle versioni vicine
Protezione a metà (B) o condizione più larga (C) non cambiano il segno: prima delle spese tutte e tre sono vicine a zero.

## Anomalie e possibili errori
* Il conto a mente delle regole ipotizzava 0,05% lordo e circa 1.020 ordini l'anno: nelle 28, versione A, si misurano 0,0029% e circa 670 (i giorni già fuori alle 7:00 sono circa un quarto dei segnali).
* La spesa per le notizie si applica ogni giorno a tutti gli orari elencati, anche senza un dato vero (lettura prudente): pesa 0,012% per operazione nelle 28. Anche togliendola dal conto, differenza e scarto (0,033%) restano molto sopra il guadagno lordo (0,0029%).
* 9% dei segnali viene da un «ieri» con meno di 1.000 minuti (feste, buchi del 2023): il giorno risulta stretto perché incompleto.
* Candele nelle feste: 13 operazioni di A (14 sulle 48) il 25 dicembre o 1° gennaio, con prezzi quasi fermi; netto totale -1,0% del conto in 9 anni. Non cambia l'esito.
* `spese.notte` viene chiamata solo sui giorni presenti in `dati.giorni`: una notte attraversata in un giorno con meno di 60 minuti non paga interessi. Effetto trascurabile qui (110 operazioni notturne su 5.837 in A). Non è un errore degli strumenti comuni ma di come li usa `motore.py`.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
Il codice non è stato rivisto da altri; i prezzi HistData non sono confrontati con una seconda fonte; le differenze fra i prezzi vengono dalla tabella misurata a campione; lo scarto è una stima; nessun calendario vero delle notizie; il 2025-2026 non è stato guardato.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (17 letture e dove sta ogni spesa).


I prezzi delle operazioni controllate a mano sono stati tolti dalla sessione principale (il repository è pubblico): si rifanno con `controllo.py`.