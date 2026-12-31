# Prova 317: vendere lo SPY nei giorni in cui il Tesoro incassa molto contante (31 dicembre 2026)

## Riepilogo
**Esame intero: no.** La versione fissata (A) rende lo 0,38% l'anno contro il 14,61% dello SPY, meno dei contanti. Anni in perdita oltre gli interessi: 2017, 2019, 2021, 2022, 2023, 2024.
Nei 178 giorni del segnale lo SPY ha reso in media +0,056%, negli altri +0,061%: il calo cercato non si vede. Il periodo chiuso non va aperto.

## La prova come è scritta
`REGOLE.md`. Segnale: incasso netto del Tesoro (emissioni meno scadenze) sopra il 75° percentile dei netti positivi delle 252 sedute prima. Si vende alla chiusura della seduta prima e si ricompra alla chiusura del giorno.

## Implementazione
`scarica.py`, `prova.py`, `AMBIGUITA.md`, `varianti.csv`, `risultati.json`, `segnale.csv`, `rendimenti_giornalieri.csv`. Dati in `../dati/p317/` (meno di 1 MB). Il commit segnato in `varianti.csv` è quello presente al momento del calcolo; il codice della prova non è salvato in git.
Seme 317. Per rifare: `python3 -m stock.ricerca.prova_317.scarica` poi `python3 -m stock.ricerca.prova_317.prova`.
Dati: 10.361 emissioni (1979-2024, tutte quelle dichiarate dal sito); 2.264 aste di chiusura per SPY e QQQ (2016-2024), scarto massimo dalla chiusura di Yahoo 0,11%.

## Versioni provate
Tre, quelle scritte: A (fissata, SPY venduto), B (QQQ venduto), C (SPY comprato tranne i giorni del segnale). Registro `varianti.csv`.

## Risultati per versione (5 gennaio 2016 - 31 dicembre 2024, 2.263 sedute)
| | Operazioni | Giorni dentro | L'anno | Discesa più grande | Sharpe (252) | Spese in $ |
|---|---|---|---|---|---|---|
| A | 157 | 178 | 0,38% | -18,6% | 0,09 | 318 (di cui 242 di prestito) |
| B | 157 | 178 | -0,55% | -25,6% | -0,04 | 338 (di cui 242 di prestito) |
| C | 158 | 2.085 | 13,56% | -29,3% | 0,86 | 138 |
| SPY | - | 2.263 | 14,61% | -33,7% | 0,85 | 0 |

Posizione media aperta: A 98,3% del conto (minimo 94,9%), B 98,6%, C 99,2%. Margine dei corti mai vicino al minimo.

## La lettura scritta prima
| Condizione | A | B | C |
|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | no (0,38% contro 14,61%) | no | no (13,56% contro 14,61%, discesa migliore) |
| 2a. Probabilità dello Sharpe sopra lo SPY (soglia 0,80) | 0,001 (0,004 coi giorni veri) | 0,000 (0,002) | 0,489 (0,490) |
| 2b. Probabilità della serie differenza, 3 versioni | 0,003 | 0,003 | 0,106 |
| 3. Rimescolato: giri che passano il criterio, su 1.000 (massimo 50) | 0; il guadagno di A è superato in 526 | - | - |
| 4. Probabilità dell'esame intero (soglia 0,80) | 0,023 | 0,013 | 0,766 |
| 4. t robusto (soglia 3); coi giorni efficaci mai sopra i veri | -0,77 (-0,65) | -1,02 (-0,91) | 2,42 (2,20) |
| 4. Anni in perdita (somma) | 6 | 6 | 2 (2018, 2022) |
| 4. Anni in perdita (composto) | 6, gli stessi | 7 (in più il 2020) | 2, gli stessi |

La condizione 3 è formalmente superata (0 giri su 1.000) solo perché nessuna scelta di giorni a caso batte lo SPY; A non è meglio di giorni presi a caso.
Esame intero: A no, B no, C no.

## Per anno (rendimento del conto, %)
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 1,0 | -0,7 | 5,3 | 1,1 | 0,4 | -4,0 | -1,1 | -1,3 | 2,9 |
| B | 3,8 | -0,2 | 6,7 | -1,2 | -1,0 | -6,2 | -3,5 | -4,5 | 1,9 |
| C | 14,5 | 19,8 | -0,6 | 30,3 | 21,7 | 23,4 | -20,0 | 19,4 | 23,0 |
| SPY | 13,6 | 21,7 | -4,6 | 31,2 | 18,4 | 28,7 | -18,2 | 26,2 | 24,9 |
| A oltre i contanti (composto) | 0,7 | -1,6 | 3,4 | -0,9 | 0,0 | -4,1 | -3,1 | -6,4 | -2,2 |
| Giorni del segnale | 12 | 12 | 23 | 15 | 42 | 16 | 12 | 26 | 20 |

## Sensibilità (informazione, fuori dall'esame)
| | L'anno | Discesa | Esito |
|---|---|---|---|
| A, prestito zero | 0,65% | -18,1% | no |
| A, prestito 15% | -0,68% | -21,0% | no (7 anni) |
| B, prestito zero | -0,31% | -24,8% | no |
| B, prestito 15% | -1,60% | -29,4% | no (7 anni) |
Nessuna di queste cambia l'esito. Il conto senza titoli difficili non si applica.

## Anomalie e possibili errori
* `../dati/QQQ.csv` non ha il dividendo del 21 settembre 2020 (0,388 $, presente in Alpaca). Aggiunto solo nel codice di questa prova; il file comune non è toccato (da segnalare a chi lo cura).
* Le aste di Alpaca hanno una riga il 20 luglio 2024, un sabato, senza prezzo: scartata.
* `esame` conta 3.146 giorni efficaci per A su 2.263 veri (difetto noto): riportati tutti e due, l'esito è lo stesso.
* I giorni del segnale si addensano a metà e fine mese (107 su 178 nei giorni 14-18 o 27-31): in gran parte è calendario.
* Limiti: quote della Fed non distinte; adeguamento dei titoli indicizzati non contato.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
Nessun controllo indipendente del segnale contro i flussi di cassa giornalieri del Tesoro; esecuzione in asta non provata sul conto demo; nessuna revisione.

## Letture delle regole
Tutte in `AMBIGUITA.md` (15 punti), scritte prima di ogni rendimento.
