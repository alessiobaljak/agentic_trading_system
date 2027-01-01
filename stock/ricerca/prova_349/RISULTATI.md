# Prova 349: privilegiati e obbligazioni da 25 $ appena quotati, risultati 2016-2024

Calcolati il 1° gennaio 2027. Nessun dato dopo il 31 dicembre 2024.

## Riepilogo
* **Esame intero: no.** La versione A (fissata) ha 5 anni in perdita (2016, 2018, 2020, 2021, 2023), contati oltre gli interessi, anche col guadagno composto.
* **Non leggibile per pochi casi**, secondo le regole: 605 operazioni in tutto (almeno 400), ma 24 nel 2022 e 20 nel 2023 (almeno 25).
* Anche così, A rende 0,16% l'anno contro 14,41% dello SPY degli stessi giorni.
* **Cosa regge**: prima delle spese le serie nuove rendono 0,70% a operazione in 18 giorni contro 0,26% di PFF; il segnale vero fa meglio di 98 estrazioni a caso su 100 di serie vecchie.
* **Cosa no**: la differenza (0,44%) è più piccola delle spese (serie 0,30%, PFF 0,10%, più il prestito): netto coperto -0,10% a operazione.

## La prova come è scritta
Vedi `REGOLE.md`. Letture e costi in `AMBIGUITA.md`.

Condizioni della versione A:
| Condizione | Numero | Esito |
|---|---|---|
| Più dello SPY con discesa non peggiore | 0,16% contro 14,41% l'anno; discesa -15,9% contro -33,7% | no |
| Probabilità che lo Sharpe superi quello dello SPY (almeno 0,80) | 0,00 (Sharpe oltre i contanti -0,48 contro 0,73) | no |
| Probabilità sulla serie differenza, 3 versioni (almeno 0,80) | 0,00 | no |
| Segnale rimescolato (al massimo 5 su 100) | 0 su 500 | sì |
| Nessun anno in perdita | 5 anni | no |
| t robusto almeno 3 | -1,41 | no |
| Probabilità dell'esame almeno 0,80 | 0,00 | no |

## Implementazione
File in `stock/ricerca/prova_349/` (non salvati in git da me):
* `indici.py` (indici SEC 2014-2024), `casi.py` (2.867 moduli 8-A12B letti), `simboli.py` (1.258 casi cercati), `alpaca.py`, `dati.py`, `conto.py`, `prova.py`.
* Uscite: `esiti.json`, `operazioni.csv` (versione A), `varianti.csv`.
* Si rifà con `python3 -m stock.ricerca.prova_349.prova`, seme 349. Dati in `stock/ricerca/dati/p349/` (circa 70 MB).

Elenco dei casi:
| Passo | Numero |
|---|---|
| Moduli 8-A12B di società già quotate, 2016-2024 | 2.867 |
| Casi cercati (privilegiati e obbligazioni) | 1.258 |
| Privilegiati con serie trovata | 459 su 523 |
| Moduli con 25 $ scritto in copertina senza simbolo | 9 su 250 |
| Serie distinte trovate | 661 |
| Tolte perché solo cambio di nome | 19 |
| Nell'universo (scambi e prezzo) | 605 |
| Di queste, trovate con forme costruite del simbolo | 102 |

Controllo iniziale sulle 10 serie del 2019 dell'elenco di chi ha scritto le regole: 7 trovate al primo giro (soglia 7), 10 dopo aver aggiunto le forme costruite. Prima, un campione preso per errore da un elenco più largo (con obbligazioni da 1.000 $) ne aveva date 3.

## Versioni provate
Tre (A, B, C), tutte in `varianti.csv`. Nessuna in più.

## Risultati per versione
| | Operazioni | Rendimento l'anno | Discesa più grande | Sharpe | Spese l'anno (senza prestito) | Mesi in guadagno su 100 | Esame |
|---|---|---|---|---|---|---|---|
| A | 605 | 0,16% | -15,9% | 0,06 | 3,5% | 56 | no |
| B | 605 | -4,08% | -37,3% | -0,71 | 3,6% | 47 | no |
| C | 605 (più SPY) | 13,74% | -45,6% | 0,75 | 2,6% | 72 | no |
| SPY stessi giorni | | 14,41% | -33,7% | 0,84 | | 71 | |

| | t robusto | Giorni efficaci (giorni veri 2.264) | Probabilità esame | Probabilità Sharpe sopra SPY | Probabilità differenza |
|---|---|---|---|---|---|
| A | -1,41 | 2.153 | 0,00 | 0,00 | 0,00 |
| B | -2,80 | 1.744 | 0,00 | 0,00 | 0,00 |
| C | 2,02 (1,96 coi giorni veri) | 2.399 | 0,46 | 0,41 (0,41) | 0,12 |

Anni, guadagno composto del conto (fra parentesi oltre gli interessi):
| Anno | A | B | C | SPY |
|---|---|---|---|---|
| 2016 | -0,6 (-0,9) | -3,6 (-3,9) | 19,1 (18,8) | 12,0 |
| 2017 | 1,5 (0,6) | 0,4 (-0,5) | 25,9 (24,9) | 21,7 |
| 2018 | -1,1 (-3,1) | -8,4 (-10,3) | -7,8 (-9,8) | -4,6 |
| 2019 | 2,7 (0,7) | -0,1 (-2,2) | 40,4 (38,3) | 31,2 |
| 2020 | -8,1 (-8,4) | -21,0 (-21,4) | 3,0 (2,6) | 18,3 |
| 2021 | -4,8 (-4,8) | -6,1 (-6,2) | 25,5 (25,4) | 28,7 |
| 2022 | 3,2 (1,2) | 0,1 (-1,9) | -19,7 (-21,7) | -18,2 |
| 2023 | 3,3 (-1,8) | 1,5 (-3,7) | 24,3 (19,1) | 26,2 |
| 2024 | 6,0 (0,9) | 3,0 (-2,1) | 27,1 (22,0) | 24,9 |

Per operazione:
| | Lordo serie | PFF stessi giorni | Netto senza copertura | Netto coperto | Mediana coperta | Vinte | Operazioni 2016...2024 |
|---|---|---|---|---|---|---|---|
| A | 0,70% | 0,26% | 0,40% | -0,10% | -0,04% | 49% | 88, 86, 64, 100, 73, 117, 24, 20, 33 |
| B | 0,22% | 0,26% | -0,08% | -0,60% | -0,30% | 41% | 87, 87, 64, 100, 72, 117, 25, 20, 33 |

A in media: investito 38% del conto, venduto PFF 38%.

## Sensibilità (solo informazione, sulla A)
| Caso | Rendimento l'anno | Discesa |
|---|---|---|
| Spese doppie sulle serie | -2,24% | -28,1% |
| Prestito di PFF zero | 1,28% | -13,5% |
| Prestito cinque volte (15%) | -4,25% | -38,7% |
| Solo privilegiati (426) | 0,62% | -13,9% |
| Solo obbligazioni (179) | 1,39% | -6,1% |
| Senza copertura e senza SPY | 3,82% | -16,5% |

Nessuno cambia l'esito. La versione senza titoli difficili da prestare è la stessa: l'unico venduto è PFF, facile.

Segnale rimescolato: 500 giri, in media 328 candidati a data (minimo 225); rendimento medio -2,62% l'anno, il 95° su cento -0,52%.

Operazioni per simbolo letto nei documenti e costruito: netto coperto medio -0,15% (503) e 0,13% (102).

## Anomalie e possibili errori
Bloccanti: nessuno trovato.
* **Alto**: Alpaca ha l'asta di chiusura solo nel 50% delle entrate di A (74% delle uscite). Altrove il prezzo è l'ultimo scambio del giorno: un ordine «cls» reale potrebbe avere un altro prezzo o non essere eseguito. Fra i prezzi usati e la barra del giorno solo 5 su 1.210 differiscono più dello 0,5%.
* **Alto**: la lettura a mano di 10 casi dell'elenco finale **non è stata fatta**: il blocco delle prove indipendenti ha fermato il comando e non l'ho rifatto per altra via. Nessun controllo a mano che ogni simbolo sia la serie del modulo.
* Medio: 102 serie su 605 vengono da forme costruite del simbolo, non lette nei documenti.
* Medio: comprato più venduto arriva a 201-204% fra un ribilancio e l'altro (copertura e prezzi si muovono); margine minimo sempre rispettato (conto almeno 1,8 volte il richiesto).
* Medio: un secondo comando di sola lettura sui miei esiti è stato fermato dallo stesso blocco: gli importi in dollari di spese e prestito per versione non sono riportati (ci sono in `esiti.json`). È rimasta la cartella `dati/p349/tmp/__pycache__`.
* Basso: nel rimescolato le serie vecchie del 2016 sono solo privilegiati con forma `.PR`.
* Basso: le sezioni 16-20 di `AMBIGUITA.md` sono state trascritte dopo il calcolo (le scelte erano già nel codice).

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (1-20).

## Fatti per la scheda
* Per i privilegiati e le obbligazioni da 25 $ nei primi giorni di borsa circa una volta su due Alpaca non ha l'asta di chiusura (605 serie, 2016-2024).
* Su Alpaca i privilegiati hanno la forma RADICE.PRx (NYSE) o cinque lettere (Nasdaq); con `asof` si trova la serie anche se poi ha cambiato simbolo, e la risposta porta il simbolo chiesto.
* Le cedole di PFF nelle operazioni societarie di Alpaca sono complete: 12 l'anno dal 2016 al 2024.
