# Prova 328: comprare a novembre i perdenti scaricati dai fondi prima del 31 ottobre

Calcolata il 1° gennaio 2027, dati dal 2016 al 31 dicembre 2024. Il periodo chiuso non è stato letto per i prezzi della prova.

## Riepilogo
**La versione fissata (V1) non passa.** Rende il 4,1% l'anno contro il 14,6% dello SPY, con discesa più piccola (-22,9% contro -33,7%). Esame intero: no, con 2016, 2021 e 2023 in perdita.

| Condizione della lettura (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 4,1% contro 14,6%; -22,9% contro -33,7% | no |
| 2a. Probabilità che lo Sharpe batta quello dello SPY, almeno 0,80 | 0,028 (0,047 con i giorni veri) | no |
| 2b. Probabilità della differenza, con lo sconto per 3 versioni, almeno 0,80 | 0,010 | no |
| 3. Segnale rimescolato: il criterio passa al massimo in 50 giri su 1.000 | 0 su 1.000 | sì |
| 4a. Nessun anno in perdita oltre gli interessi | 2016, 2021, 2023 | no |
| 4b. t robusto almeno 3 | 0,77 (0,67 con i giorni veri) | no |
| 4c. Probabilità con lo sconto almeno 0,80 | 0,50 | no |

## La prova come è scritta
`REGOLE.md`. Letture in `AMBIGUITA.md` (punti 1-18 prima di ogni calcolo, 19 dopo il controllo dei dati, 20 dopo il primo calcolo).

## Implementazione
`prepara.py` (universo e scelte), `scarica.py` e `scarica_fondi.py` (aste di chiusura), `conto.py` (il conto), `prova.py` (versioni, esame, rimescolato, informazioni), `comune.py`. Dati in `stock/ricerca/dati/p328/` (28 MB). Nessun salvataggio in git: il commit lo fa la sessione. Seme 328.

## Versioni provate
Tre, quelle scritte: V1, V2, V3. Registro `varianti.csv`: sei righe, perché il calcolo è stato rifatto una volta (punto 20; numeri identici, cambia solo la scritta del criterio della V3).

## Risultati per versione (2016-2024, conto da 10.000 $)
| | V1 (fissata) | V2 | V3 | SPY |
|---|---|---|---|---|
| Rendimento l'anno | 4,1% | 7,0% | 15,55% | 14,60% |
| Discesa più grande | -22,9% | -19,2% | -33,7% | -33,7% |
| Sharpe su 252 giorni | 0,38 | 0,59 | 0,85 | 0,85 |
| Sharpe oltre gli interessi | 0,23 | 0,43 | 0,74 | 0,74 |
| Operazioni (ordini) | 738 | 1.100 | 775 | 1 |
| Commissioni, scarto e tasse | 236 $ | 394 $ | 209 $ | 0 |
| Prestito | 272 $ | 438 $ | 237 $ | 0 |
| Interessi sul debito | 27 $ | 32 $ | 548 $ | 0 |
| Conto finale | 14.357 $ | 18.324 $ | 36.611 $ | |
| Criterio | no | no | sì, di poco | |
| t robusto (giorni veri) | 0,77 (0,67) | 1,47 (1,30) | 2,52 (2,23) | |
| Probabilità 2a / 2b | 0,03 / 0,01 | 0,12 / 0,03 | 0,50 / 0,34 | |
| Probabilità con lo sconto | 0,50 | 0,76 | 0,94 | |
| Anni in perdita | 2016, 2021, 2023 | 2021 | 2018, 2022 | |
| Esame intero | no | no | no | |

Gli anni contati col guadagno composto oltre gli interessi sono gli stessi.

## Per anno (guadagno del conto)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | -4,0% | 0,5% | 10,9% | 13,6% |
| 2017 | 1,5% | 3,9% | 21,8% | 21,7% |
| 2018 | 6,3% | 9,7% | -2,8% | -4,6% |
| 2019 | 4,9% | 6,5% | 32,7% | 31,2% |
| 2020 | 30,6% | 35,2% | 34,2% | 18,3% |
| 2021 | -10,3% | -11,0% | 21,6% | 28,7% |
| 2022 | 3,1% | 8,6% | -17,9% | -18,2% |
| 2023 | 3,6% | 6,1% | 25,3% | 26,2% |
| 2024 | 5,8% | 8,2% | 25,2% | 24,9% |

## I nove novembre della V1
| Anno | 40 titoli (media) | IWM | Conto | SPY |
|---|---|---|---|---|
| 2016 | 7,2% | 11,1% | -4,3% | 3,7% |
| 2017 | 4,0% | 2,9% | 0,7% | 3,1% |
| 2018 | 6,6% | 1,7% | 4,5% | 1,9% |
| 2019 | 7,4% | 4,1% | 2,9% | 3,6% |
| 2020 | 49,0% | 18,2% | 30,1% | 10,9% |
| 2021 | -14,2% | -4,3% | -10,4% | -0,8% |
| 2022 | 4,0% | 2,2% | 1,4% | 5,6% |
| 2023 | 8,6% | 9,2% | -1,1% | 9,1% |
| 2024 | 12,6% | 11,1% | 1,0% | 6,0% |

I titoli battono IWM in 6 novembre su 9. Senza il 2020 la V1 rende l'1,2% l'anno, meno degli interessi.

## Sensibilità (informazioni, non versioni)
| Prova | Rendimento l'anno | Discesa | Criterio | t | Anni in perdita |
|---|---|---|---|---|---|
| Stessa regola a fine maggio | 3,0% | -32,2% | no | 0,50 | 2016, 2017, 2019, 2024 |
| V1 senza i tre falsi perdenti | 4,15% | -22,9% | no | 0,78 | 2016, 2021, 2023 |
| V3 senza i tre falsi perdenti | 15,57% | -33,7% | sì | 2,53 | 2018, 2022 |
| V2 senza i non facili da prestare oggi (75 vendite tolte) | 5,6% | -20,5% | no | 1,15 | 2016, 2021, 2023 |
| V1 prestito zero / cinque volte | 4,4% / 3,1% | -22,5% / -24,2% | no / no | 0,84 / 0,50 | 2016, 2021, 2023 / anche 2017 |
| V2 prestito zero / cinque volte | 7,3% / 5,5% | -18,8% / -21,3% | no / no | 1,55 / 1,12 | 2021 / 2016, 2021, 2023 |
| V3 prestito zero / cinque volte | 15,7% / 15,0% | -33,7% | sì / sì | 2,54 / 2,45 | 2018, 2022 |
| V3 debito compensato dal ricavato | 15,9% | -33,7% | sì | 2,57 | 2018, 2022 |

Segnale rimescolato (40 titoli a caso, 1.000 giri): rendimento mediano 1,1% l'anno, 95 su 100 sotto 2,2%, nessuno raggiunge il 4,1% della V1. La scelta dei perdenti fa quindi più del caso, ma lontanissimo dallo SPY. A maggio, senza motivo fiscale, la stessa regola rende il 3,0%.

## Anomalie e possibili errori
1. **Alto (dati comuni).** `rettifiche_sbagliate.csv` non ha tre scorpori che Alpaca corregge male e che creano falsi perdenti in V1: CYH 2/5/2016 (corretta -79%, grezza -18%), SITC 2/7/2018 (-92% contro -21%), SERV 1/10/2018 (-67% contro -34%). Per le prove di maggio anche GB 14/3/2016 (-70% contro -9%). Non toccato lo strumento comune. Qui non cambia l'esito. Gli scorpori corretti male sotto il 20% o fuori dalle scelte non sono stati cercati.
2. Esposizione fino al 227% del conto durante novembre (119 sedute sopra il 200,5%): il limite si rispetta all'apertura, non si riporta dentro il mese (punto 12). Margine mai sotto il minimo (minimo 1,6 volte il richiesto).
3. Aste: in V1, V2 e V3 per 21 prezzi su 1.115 è stata usata la chiusura della barra (titoli con il simbolo cambiato, o asta lontana oltre il 5%: ISEE, MNDT, SITC, VTLE, HOUS, P, COHR e altri).
4. Giorni efficaci dell'esame più dei giorni veri (2.957 contro 2.263 in V1): riportati accanto i numeri con i giorni veri, nessun esito cambia.
5. V2: 8 vendite saltate per la regola 201; venduto davvero in media il 93% della gamba scritta (minimo 83%). IWM a quote intere copre in media il 99%.
6. Nomi e lista dei facili da prestare sono quelli di oggi: la classificazione «società americana ordinaria» e la riga «senza i non facili» hanno questo limite.
7. **Regola di pietra, da dire.** Per copiare il formato del registro ho stampato le prime righe di `prova_315/varianti.csv`, che contengono i risultati di quella prova. È successo dopo aver letto le regole della 328 e prima di scriverne il codice; nessuna regola, soglia o lettura della 328 è stata scelta in base a quei numeri. Non andava fatto.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Vanno aggiunti CYH, SITC, SERV e GB a `rettifiche_sbagliate.csv` (strumento comune, decide la sessione principale)?
2. La V3 passa il criterio del proprietario (15,55% contro 14,60%, stessa discesa) ma solo grazie al 2020 (senza quell’anno 13,4% contro 14,1%): non è la versione fissata e non passa l'esame. Va bene lasciarla così?

## Cosa non è verificato
Nessun controllo di un revisore; prezzi d'asta mai provati con ordini veri; prestabilità di allora sconosciuta; società sparite presenti solo per quanto lo sono in `barre_tutte.parquet`; in V3 non è provata la chiusura forzata (non è mai servita).
