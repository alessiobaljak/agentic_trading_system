# Prova 028: contro il dollaro nel giorno della decisione della banca centrale americana

Calcolata il 1° gennaio 2027, periodo 2016-2024. Nessun dato dal 2025 in poi.

## Riepilogo
**Versione A (fissata): esame intero: no** (anni in perdita 2018, 2021; t robusto 2,09 sotto 3).

| Condizione (versione A) | Soglia | Numero | Esito |
|---|---|---|---|
| Guadagno netto dopo tutte le spese | positivo | +3,34% l'anno (somma sui nove anni +30,6% del conto) | sì |
| Nessun anno in perdita | 0 | 2018 −0,72%, 2021 −0,76% | no |
| t robusto | almeno 3 | 2,09 | no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,96 | sì |

## La prova come è scritta
Regole in `REGOLE.md` (salvate, invariate). Si vendono dollari alle 16:00 di New York del giorno di scambio prima di una decisione programmata, si esce alle 16:00 del giorno della decisione. Nove coppie, 3 volte il conto in parti uguali. B: solo le valute con tasso sopra quello americano (al massimo 1 volta il conto per coppia). C: uscita alle 13:55. Letture in `AMBIGUITA.md`.

## Implementazione
`motore.py` (operazioni e spese), `calcolo.py` (versioni, coppie da sole, altri giorni, 2013-2015), `controllo_a_mano.py`, `controlli_dati.py`, `tassi_prima.py`. Testa del ramo al momento del calcolo: 3d9c3494; i file di questa prova non sono salvati in git.
Uscite: `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_A_2013_2015.csv`, `per_coppia.csv`, `per_evento.csv`, `operazioni_*.csv.gz`, `numeri.json`, `varianti.csv`. Nessun seme: non c'è niente a caso.

## Controllo a mano, prima del calcolo intero
Conto rifatto senza il motore (`controllo_a_mano.py`); coincide con il motore in ogni cifra stampata.

| | Dollaro davanti: USDJPY | Dollaro dietro: GBPUSD |
|---|---|---|
| Entrata e uscita (ora di Greenwich) | 4 e 5 novembre 2020, 21:00 | 15 e 16 marzo 2022, 20:00 |
| Verso | si vende la coppia, si ricompra all'uscita | si compra la coppia, si rivende all'uscita |
| Differenza fra i prezzi (ora in cui si compra) | 0,0154% all'uscita | 0,0217% all'entrata |
| Scarto | 0,002% per ordine | 0,002% per ordine |
| Notti | 3 (mercoledì), tasso americano pagato, giapponese incassato, margine 0,75% | 1, sterlina incassata, dollaro pagato, margine 0,75% |
| Interessi | −0,0081% | −0,0010% |
| Lordo, poi netto | +0,928%, +0,901% | +0,811%, +0,784% |

## Versioni provate
Tre versioni di gruppo (A, B, C). Per le coppie da sole: 18 coppie con il dollaro nelle tre versioni (54 righe). Due confronti che non decidono (altri giorni, 2013-2015). Registro: `varianti.csv`, 59 righe. Nessuna esecuzione fallita del calcolo delle versioni.

## Risultati per versione (2016-2024)
Le somme sono in per cento del conto, sui nove anni.

| | A | B | C |
|---|---|---|---|
| Decisioni con operazioni | 71 | 57 | 71 |
| Operazioni | 625 | 133 | 625 |
| Rendimento l'anno | +3,34% | +3,32% | +1,18% |
| Discesa più grande (chiusure) | −4,1% | −5,1% | −3,8% |
| Perdita peggiore dentro il giorno | −4,2% (14 dicembre 2016) | −4,6% (stesso giorno) | −3,0% (27 gennaio 2021) |
| Sharpe (260 giorni) | 0,70 | 0,80 | 0,48 |
| t robusto | 2,09 | 2,40 | 1,43 |
| Probabilità | 0,96 | 0,99 | 0,87 |
| Anni in perdita | 2018, 2021 | nessuno | 2016, 2019, 2021 |
| Mesi in guadagno su 100 (tutti i mesi) | 41 | 36 | 34 |
| Mesi con operazioni in guadagno, su 100 | 61 | 68 | 51 |
| Lordo | +38,7% | +34,2% | +24,8% |
| Differenza fra i prezzi | −6,18% | −3,54% | −11,30% |
| Scarto | −0,83% | −0,47% | −1,67% |
| Interessi pagati / incassati | −1,11% / +0,02% | −0,16% / +0,03% | −1,04% / +0,02% |
| Netto | +30,6% | +30,2% | +10,8% |
| Esame | no | no (solo il t) | no |

Con la differenza fra i prezzi doppia: A +2,64% l'anno (2018 e 2021 in perdita, t 1,68); B +2,92% (nessun anno in perdita, t 2,13); C −0,08% (t −0,06).

## Per anno (conto composto)
| Anno | A | B | C | Decisioni A |
|---|---|---|---|---|
| 2016 | +2,77% | +1,34% | −0,24% | 8 |
| 2017 | +3,56% | +6,92% | +1,54% | 8 |
| 2018 | −0,72% | +2,14% | +0,38% | 8 |
| 2019 | +2,08% | +0,38% | −0,43% | 8 |
| 2020 | +6,53% | +6,86% | +4,41% | 7 |
| 2021 | −0,76% | +1,91% | −3,34% | 8 |
| 2022 | +6,61% | +7,07% | +1,01% | 8 |
| 2023 | +7,71% | +2,22% | +1,73% | 8 |
| 2024 | +2,63% | +1,32% | +5,86% | 8 |

B ha poche decisioni in certi anni (2019: una sola; 2018: quattro).

## Guadagno medio per evento, e gli altri giorni
Gruppo a 3 volte il conto; fra parentesi per 1 volta il conto.

| | Prima delle spese | Dopo le spese |
|---|---|---|
| Giorni di decisione (A, 71; 61 su 100 in guadagno) | +0,545% (+0,18%) | +0,431% (+0,14%) |
| Tutti gli altri giorni (2.260; 45 su 100 in guadagno) | −0,035% (−0,012%) | −0,158% (−0,053%) |
| Differenza | +0,580% (t 2,88) | +0,589% (t 2,93) |
| B, giorni di decisione (57) | +0,601% | +0,528% |
| C, giorni di decisione (71) | +0,350% | +0,153% |

Il t della differenza è semplice (medie di due gruppi indipendenti) e non corretto. Negli altri giorni il netto è negativo in tutti i nove anni; il lordo è positivo solo nel 2017 e nel 2020. Negli altri giorni mancano 525 entrate su 20.340.

## Secondo controllo 2013-2015 (informa e non decide)
Versione A, 24 decisioni, 216 operazioni, differenze medie del 2016-2024, nessuna entrata mancante.
Rendimento l'anno −2,49%; 2013 −1,52%, 2014 −10,14%, 2015 +4,80%. Per evento −0,19% prima e −0,29% dopo le spese. Sharpe −0,38, discesa −14,4%, perdita peggiore dentro il giorno −3,5% (17 dicembre 2014), mesi in guadagno su 100: 25.

## Per valuta (netto, somma sui nove anni, per cento del conto)
| | AUD | CAD | CHF | EUR | GBP | JPY | NOK | NZD | SEK | Quota della valuta più grande |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 4,98 | 1,81 | 2,23 | 2,80 | 3,63 | 3,52 | 4,46 | 4,81 | 2,36 | 16% (AUD) |
| B | 6,10 | 2,35 | – | – | 2,84 | – | 3,78 | 15,05 | – | 50% (NZD) |
| C | 3,55 | −0,28 | −0,39 | 1,44 | 2,31 | 1,18 | 0,48 | 3,49 | −0,93 | 33% (AUD) |

## Coppie da sole (versione A, 1 volta il conto, rendimento all'anno)
16 su 18 in guadagno. **Nessuna passa l'esame** (probabilità contata su 54 prove). Tutto in `per_coppia.csv`.

| Prime cinque | | t | probabilità | anni in perdita | Ultime cinque | | t | anni in perdita |
|---|---|---|---|---|---|---|---|---|
| USDZAR | +3,30% | 3,04 | 0,57 | 0 | USDSGD | +0,62% | 1,72 | 2 |
| USDMXN | +1,85% | 2,35 | 0,29 | 2 | USDCAD | +0,59% | 1,22 | 0 |
| AUDUSD | +1,64% | 1,96 | 0,17 | 2 | USDHUF | +0,09% | 0,29 | 6 |
| NZDUSD | +1,60% | 2,10 | 0,20 | 2 | USDHKD | −0,24% | −4,75 | 9 |
| USDNOK | +1,48% | 1,96 | 0,19 | 1 | USDTRY | −0,48% | −0,60 | 5 |

## Giorni difficili
7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 e 15 gennaio 2015: nessuna posizione aperta, guadagno 0.

## Sensibilità alle versioni vicine
Uscire alle 13:55 (C) dà meno della metà del rendimento di A: il lordo è più piccolo (+24,8% contro +38,7%) e l'uscita, a cinque minuti dall'annuncio, paga differenza e scarto per 3. Scegliere solo i tassi più alti (B) dà quasi lo stesso rendimento di A con circa un quinto delle operazioni e nessun anno in perdita, ma il t resta sotto 3. B non è la versione fissata.

## Anomalie e possibili errori
1. `forex/ricerca/banche_centrali.csv` riporta la riunione americana del 18 marzo 2020, segnata «cancelled» sul sito della banca. Qui è esclusa per regola; la tabella comune non è stata toccata.
2. USDHUF non ha quasi più prezzi fra le 16:00 e le 17:00 di New York dal 2019 (2019: 15 giorni; 2020-2024: nessuno; alle 15 ci sono). Riguarda solo la coppia da sola: 24 operazioni invece di 71, quindi la sua riga vale poco.
3. Gruppo: 14 entrate mancanti su 639 (13 nel 2023, 1 nel 2024); 13 uscite in ritardo di circa 60 minuti (12 nel 2023, 1 nel 2024), che pagano una notte in più.
4. Il blocco sulle prove indipendenti ha fermato un mio comando che scriveva `AMBIGUITA.md` con il percorso breve `prova_028/...`: riconosce la cartella propria solo con il percorso intero `forex/ricerca/prova_028/`. Ho scritto il file con il percorso intero, dopo aver letto il codice del blocco; nessun file di altre prove aperto.

## Versioni non previste che proporrei
Nessuna: un ritocco scelto dopo aver visto questi anni sarebbe un adattamento.

## Domande aperte
Nessuna che cambi l'esito di A.

## Cosa non è verificato
* Scarto di 0,002% e 0,01% e la spesa per 3 vicino agli annunci sono stime; la differenza è misurata su mesi a campione; nel 2013-2015 non è misurata.
* Le date delle decisioni 2016-2024 non sono state ricontrollate una per una (solo il 2020 sul sito).
* La perdita dentro il giorno usa le chiusure di ogni minuto, non massimi e minimi.
* I tassi 2012-2015 scaricati coincidono con la tabella comune il 28 dicembre 2015; per lo yen i giorni senza dato valgono 0,05%.
* Nessuna revisione indipendente.

## Fatti per la scheda
1. La banca centrale americana ha cancellato la riunione del 17-18 marzo 2020, che `banche_centrali.csv` elenca ancora.
2. Dal 2020 USDHUF non ha prezzi fra le 16:00 e le 17:00 di New York.

## Letture delle regole che ho scelto
Vedi `AMBIGUITA.md` (11 punti). Le più pesanti: riunione del 18 marzo 2020 esclusa; per le coppie da sole 54 prove nella probabilità; quota non redistribuita se manca una coppia.
