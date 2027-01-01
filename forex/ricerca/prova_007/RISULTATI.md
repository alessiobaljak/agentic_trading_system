# Prova 007: risultati (2016-2024)

## Riepilogo
**esame intero: no (netto non positivo; anni in perdita 2017, 2019, 2020, 2021, 2024; t robusto 0,27 sotto 3; probabilità 0,34 sotto 0,80)**. Decide la versione A.
Conto da 10.000 $ a 9.921 $. Nessun dato dopo il 31 dicembre 2024 usato. Il 2025-2026 non è stato aperto.

## La prova come è scritta
Regole in REGOLE.md: ogni settimana si compra la valuta il cui rendimento a due anni è salito più della media (finestre 21, 63, 252 giorni), cinque coppie contro il dollaro, leva 4, ordini alle 10:00 di New York.

## Implementazione
File: scarica_dati.py, controlla.py, calcola.py, controllo_mano.py, analizza.py, AMBIGUITA.md, varianti.csv, serie_[A,B,C].csv, operazioni_[A,B,C].csv. Codice non ancora salvato in git (commit di partenza f3bd520b).
Seme: 7, usato solo per scegliere le tre operazioni del controllo a mano; il calcolo non ha parti a caso.
Rifare: scarica_dati, controlla, calcola, controllo_mano, analizza (python3 -m forex.ricerca.prova_007.NOME).

## Controllo a mano di tre operazioni (prima del calcolo intero)
Prezzi (apertura del minuto, prezzo di vendita), differenza rifatta da differenze.csv, interessi rifatti da tassi.csv, segnale rifatto dai rendimenti. Tutto uguale al motore.

| Operazione | Entrata (New York) | Uscita | Differenza, scarto | Spese ($) | Cambio / interessi ($) | Peso all'entrata |
|---|---|---|---|---|---|---|
| USDJPY comprata | lun 22/02/2021 10:00 a 105,128 | lun 12/04/2021 10:00 a 109,434 | 0,0144%, 0,002% | 1,54 | 81,61 / -1,77 (49 notti) | yen -0,028 |
| USDSEK venduta | lun 20/09/2021 10:00 a 8,71095 | lun 27/09/2021 10:00 a 8,68525 | 0,0294%, 0,002% | 0,52 | 4,57 / -0,26 (7 notti) | corona +0,185 |
| USDJPY comprata | lun 08/04/2024 10:00 a 151,738 | lun 13/05/2024 10:00 a 155,839 | 0,0144%, 0,002% | 6,30 | 81,65 / 64,83 (35 notti) | yen -0,819 |

Nessuna delle tre cade in un giorno con spesa per 3.

## Versioni provate
Tre (A, B, C), più il conto di contorno di A con differenza doppia. Tutte in varianti.csv. Nessuna esecuzione fallita.

## Risultati per versione
| | A (decide) | B (solo 63) | C (solo 252) | A, differenza doppia |
|---|---|---|---|---|
| Capitale finale ($) | 9.921 | 5.484 | 12.784 | 8.831 |
| Rendimento l'anno | -0,09% | -6,47% | 2,77% | -1,37% |
| Discesa più grande | -35,9% | -52,5% | -42,2% | -40,1% |
| Sharpe (260 giorni) | 0,090 | -0,280 | 0,235 | 0,021 |
| t robusto | 0,27 | -0,84 | 0,71 | 0,06 |
| Probabilità che non sia fortuna | 0,34 | 0,06 | 0,51 | 0,27 |
| Esame | no | no | no | no |
| Anni in perdita | 2017, 2019, 2020, 2021, 2024 | 2016, 2017, 2019, 2020, 2021, 2024 | 2017, 2021, 2024 | 2017, 2019, 2020, 2021, 2024 |
| Operazioni (periodi con lo stesso lato) | 354 | 297 | 152 | 354 |
| Quota di operazioni in guadagno | 44% | 42% | 44% | 44% |
| Ordini (di cui con spesa per 3) | 2.280 (310) | 2.280 (310) | 2.280 (310) | 2.280 (310) |
| Scambiato a settimana, in volte il conto | 1,90 | 1,65 | 0,87 | 1,90 |

## Per anno (conto composto)
| Anno | A | B | C |
|---|---|---|---|
| 2016 | 10,60% | -1,23% | 10,23% |
| 2017 | -23,38% | -24,69% | -31,47% |
| 2018 | 15,97% | 8,36% | 9,88% |
| 2019 | -4,87% | -12,12% | 4,34% |
| 2020 | -11,96% | -20,59% | 22,75% |
| 2021 | -4,96% | -4,11% | -11,13% |
| 2022 | 9,09% | 14,30% | 6,14% |
| 2023 | 33,30% | 9,41% | 32,46% |
| 2024 | -12,79% | -18,70% | -3,75% |

## Da dove viene il risultato (somma dei giorni in percento del conto, 2016-2024, non composta)
| | A | B | C |
|---|---|---|---|
| Cambio | +51,85 | -4,44 | +62,09 |
| Differenza fra i prezzi | -11,65 | -10,17 | -5,27 |
| Scarto degli ordini | -2,23 | -1,95 | -1,05 |
| Interessi incassati | +14,04 | +11,22 | +18,89 |
| Interessi pagati | -36,82 | -40,03 | -31,40 |
| Totale | +15,19 | -45,37 | +43,26 |

La somma dei giorni di A è positiva ma il conto composto chiude sotto 10.000 $: l'esame chiede tutte e due le cose. Il guadagno non viene dagli interessi: questi tolgono.

### Versione A, per anno e per voce (percento)
| Anno | Cambio | Differenza | Scarto | Incassati | Pagati |
|---|---|---|---|---|---|
| 2016 | 18,08 | -1,55 | -0,33 | 0,32 | -3,07 |
| 2017 | -22,43 | -1,30 | -0,27 | 1,25 | -2,42 |
| 2018 | 17,55 | -1,47 | -0,30 | 2,97 | -2,13 |
| 2019 | 3,47 | -0,89 | -0,19 | 0,56 | -7,22 |
| 2020 | -3,20 | -1,91 | -0,27 | 0,03 | -4,51 |
| 2021 | -0,03 | -1,25 | -0,26 | 0,00 | -2,91 |
| 2022 | 13,23 | -1,15 | -0,18 | 2,26 | -2,87 |
| 2023 | 31,17 | -0,98 | -0,19 | 4,77 | -4,79 |
| 2024 | -5,99 | -1,15 | -0,25 | 1,87 | -6,90 |

### Per coppia o valuta (netto, somma dei giorni in percento)
| Valuta | A | quota di A | B | C |
|---|---|---|---|---|
| Euro (EURUSD) | +2,81 | 18% | +17,56 | +10,62 |
| Sterlina (GBPUSD) | -15,25 | -100% | -26,88 | -10,59 |
| Yen (USDJPY) | +30,48 | 201% | +26,02 | +16,37 |
| Australia (AUDUSD) | -13,87 | -91% | -43,55 | +4,84 |
| Corona svedese (USDSEK) | +11,01 | 72% | -18,53 | +22,03 |

### Versione A, per valuta e anno (netto, percento)
| Anno | EUR | GBP | JPY | AUD | SEK |
|---|---|---|---|---|---|
| 2016 | -6,67 | 19,43 | -0,22 | 0,53 | 0,38 |
| 2017 | -5,54 | -6,52 | -4,93 | 1,16 | -9,34 |
| 2018 | 4,17 | -3,92 | -5,50 | 2,37 | 19,49 |
| 2019 | -1,14 | -2,57 | 1,48 | 0,56 | -2,61 |
| 2020 | 3,70 | -5,80 | 1,91 | -15,03 | 5,37 |
| 2021 | -0,39 | 1,05 | 1,73 | 2,54 | -9,37 |
| 2022 | 8,30 | -15,02 | 29,42 | -9,07 | -2,33 |
| 2023 | -5,69 | 1,74 | 18,78 | 12,91 | 2,25 |
| 2024 | 6,07 | -3,64 | -12,19 | -9,82 | 7,17 |

Senza il 2022 la versione A ha Sharpe 0,027 e somma +3,89%.

## Giorni di contorno (versione A; netto del giorno e posizioni in volte il conto, positivo = comprata la valuta)
| Giorno | Netto | EUR | GBP | JPY | AUD | SEK |
|---|---|---|---|---|---|---|
| 7/10/2016 | +2,00% | -1,00 | -1,67 | -0,06 | +1,01 | -0,01 |
| 3/01/2019 | +0,71% | -0,71 | +0,61 | +0,78 | -0,49 | +1,39 |
| 5/08/2024 | +2,24% | -0,06 | -0,50 | +2,16 | +0,29 | -1,02 |

Il 15 gennaio 2015 è fuori periodo. Giorno peggiore 19/03/2020 (-8,51%), migliore 24/06/2016 (+10,92%).

## Sensibilità alle versioni vicine
B perde, C guadagna poco: il risultato dipende molto dalla finestra. Nessuna delle tre passa.

## Anomalie e possibili errori
1. **Buchi nei prezzi non scritti in forex/README.md**: il 26/12/2016, il 30/11/2020 e il 31/05/2021 mancano quasi tutte le ore del giorno (per EURUSD da un orario fra le 4 e le 7 fino alle 23-24 di Greenwich); su tutte e cinque le coppie manca il prezzo delle 10:00 di New York. Il 30/11/2020 non è un giorno di festa.
2. Prezzi mancanti alle 10:00: 75 casi coppia-settimana (15 nei tre giorni sopra, 60 nel 2023, il difetto già noto). La coppia resta com'era.
3. Serie svedese: -0,56 punti il 21/12/2023 in un giorno, forse un cambio del titolo di riferimento (non verificato). Entra nel segnale svedese del 2024.
4. Leva: massimo 5,00 all'apertura (posizioni bloccate nel 2023, le altre ridotte), 5,04 alla chiusura; media 4,0; 4 giorni oltre 5.
5. Una sola settimana con una valuta fuori (yen, 5/08/2019, per le feste giapponesi di maggio nella finestra di 63 giorni).
6. Lo scambiato è circa il 48% del libro a settimana, contro il 30% stimato nelle regole.
7. In forex/ricerca/dati/p007/tmp c'erano già, prima del mio primo scaricamento, file non miei (indici di borsa, file «f_xx», conta.py). Non aperti e non toccati.

## Non verificato
Orario vero di pubblicazione di ogni rendimento e correzioni successive delle serie; causa del salto svedese; scarto degli ordini (stima); il resto del motore oltre le tre operazioni rifatte a mano; il testo intero dello studio (già detto nelle regole).

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
1. I tre giorni con i prezzi quasi vuoti (26/12/2016, 30/11/2020, 31/05/2021) vanno controllati e aggiunti ai difetti noti da chi possiede gli strumenti comuni?
2. Di chi sono i file in forex/ricerca/dati/p007/tmp?

## Letture delle regole scelte
Tutte in AMBIGUITA.md (punti 1-13), scritte prima di calcolare i rendimenti.
