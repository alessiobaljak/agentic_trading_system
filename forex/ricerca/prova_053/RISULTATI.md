# Prova 053: la tendenza di ogni coppia su più durate insieme, al mese, 48 coppie

Calcolata il 2 gennaio 2027 sul 2016-2024. Il 2025-2026 non è stato toccato.

## Riepilogo
**Versione fissata A, 48 coppie: esame intero: no** (netto non positivo; anni in perdita 2016, 2017, 2018, 2019, 2021, 2022, 2024; t robusto -2,12 sotto 3; probabilità 0,01 sotto 0,80).

| Condizione | Richiesto | A |
|---|---|---|
| Guadagno netto | positivo | -8,38% l'anno; da 10.000 $ a 4.554 $ |
| Anni in perdita | nessuno | 7 su 9 |
| t robusto | almeno 3 | -2,12 |
| Probabilità che non sia fortuna | almeno 0,80 | 0,01 |

Sharpe -0,71; discesa più grande -57,4% (uguale contando i minuti dentro il giorno); mesi in guadagno 37 su 100.
Anche prima di tutte le spese il risultato è negativo: -3,39% l'anno (Sharpe -0,25).

## La prova come è scritta
`forex/ricerca/prova_053/REGOLE.md` (salvata in git prima del calcolo, codice 38b1c584). Letture scelte: `AMBIGUITA.md`.

## Implementazione
Tutto in `forex/ricerca/prova_053/`, non ancora salvato in git (niente commit): `prepara.py`, `motore.py`, `controllo_mano.py`, `calcola.py`, `giorno.py`. Si rifà in quest'ordine: prepara, controllo_mano, calcola, giorno. Non ci sono estrazioni a caso nel calcolo; il seme 53 serve solo a scegliere i tre ordini del controllo. Dati intermedi in `forex/ricerca/dati/p053/` (25 MB). Nessun comando fermato dal blocco.

## Controllo a mano (prima del calcolo intero)
Tre ordini scelti a caso (seme 53), rifatti dai minuti grezzi senza usare `prepara.py`.

| | GBPNZD | AUDCHF | USDCZK |
|---|---|---|---|
| Tipo | acquisto (da venduta a comprata) | vendita (da comprata a venduta) | aumento di una quota comprata |
| Ordine (New York / Greenwich) | 3 ott 2022 9:00 / 13:00 | 1 mar 2016 9:00 / 14:00 | 1 mar 2022 9:00 / 14:00 |
| Segnali 1, 3, 6, 9, 12 mesi | +1 +1 +1 +1 +1 | -1 -1 +1 -1 -1 | +1 -1 +1 +1 +1 |
| Volatilità a mano = programma | 0,108251 | 0,154600 | 0,103433 |
| Quota prima, poi dopo (volte il conto) | -0,11387, +0,07698 | +0,01100, -0,03234 | +0,02042, +0,04834 |
| Differenza fra i prezzi | 0,0356% | 0,0294% | 0,0536% |
| Scarto | 0,002% | 0,002% | 0,01% |
| Interessi della notte di quel giorno (1 notte) | -0,004167% (2,25% contro 3,00%, margine 0,75%) | -0,009722% (2,00% contro -0,75%, venduta) | -0,017708% (0,13% contro 4,50%, margine 2%) |

Segnali, volatilità, quota, prezzo delle 9:00, differenza, scarto e interessi a mano coincidono con programma e strumenti. Dopo il calcolo, sugli stessi tre ordini, coincidono anche la posizione aperta dal motore, il costo dell'ordine in dollari e gli interessi in dollari della notte. Non ci sono protezioni in questa prova. Nessuno dei tre tocca la notte tripla.

## Controllo dei dati
Dettaglio per coppia in `controllo_dati.csv`. Tutte le coppie hanno prezzi dal 2 gennaio 2014; nessun dato dopo il 31 dicembre 2024.
* 237 fine mese (coppia per mese, 2015-2024) hanno usato il prezzo di un giorno prima.
* 48 casi coppia-mese senza segnale: la coppia è rimasta com'era. Vengono da 8 fine mese mancanti (anche con i 5 giorni prima), ognuno usato 6 volte: marzo 2023 (3 coppie), giugno 2023 (2), aprile 2023, agosto 2023, novembre 2021 (1 ciascuno).
* 124 ordini oltre 5 minuti dopo le 9:00; 2 spostati di 3 giorni di scambio (GBPCAD 7 gennaio 2019, ZARJPY 6 settembre 2021); 83 in un'ora con spesa per 3.
* Chiusura finale: USDHUF non ha prezzi dopo le 16:00, usato l'ultimo prima.

## Versioni provate
Tre (A fissata, B, C), tutte dichiarate, su tre gruppi (48, 28, 20), più le 48 coppie da sole in versione A: 57 righe in `varianti.csv`. I conti con differenza doppia, lira più cara e spese a zero sono controlli, non versioni: stanno in `riassunto.csv`.

## Risultati per versione (48 coppie, il gruppo che decide)
| | A (1, 3, 6, 9, 12) | B (1, 3, 12) | C (12) |
|---|---|---|---|
| Rendimento l'anno | -8,38% | -9,33% | -8,40% |
| Conto finale da 10.000 $ | 4.554 $ | 4.146 $ | 4.546 $ |
| Sharpe | -0,71 | -0,79 | -0,57 |
| t robusto | -2,12 | -2,34 | -1,68 |
| Probabilità | 0,009 | 0,006 | 0,026 |
| Discesa più grande | -57,4% | -61,1% | -58,7% |
| Mesi in guadagno su 100 | 37 | 41 | 45 |
| Ordini / cambi di verso l'anno | 5.136 / 138 | 5.152 / 201 | 5.176 / 89 |
| Volte il conto scambiate andata e ritorno, l'anno | 14,9 | 18,9 | 10,8 |
| Valore aperto medio / massimo a fine giorno | 3,19 / 5,41 | 3,29 / 5,28 | 4,70 / 5,56 |
| Esposizione netta massima (dollaro) | 1,83 | 1,73 | 1,85 |
| Peggior perdita dentro il giorno | -3,87% (26 nov 2021) | -4,77% (20 mar 2020) | -4,49% (10 nov 2022) |
| Prima delle spese (rendimento l'anno) | -3,39% | -4,27% | -1,96% |
| Differenza fra i prezzi doppia | -8,75% | -9,80% | -8,67% |
| Lira con 20 punti in più | -10,00% | -10,86% | -10,33% |
| 7 ott 2016 / 3 gen 2019 / 5 ago 2024 | +1,20 / +0,34 / +0,13% | +1,38 / +0,47 / +0,80% | +0,98 / +0,07 / -1,10% |

Il valore aperto al cambio di mese non supera mai 5; sopra 5 ci arriva dopo, per i prezzi e le perdite.

### Voci del guadagno e delle spese (media delle somme annue, in percento del conto)
| | A | B | C |
|---|---|---|---|
| Solo prezzo | -2,80 | -3,71 | -1,05 |
| Differenza fra i prezzi | -0,40 | -0,51 | -0,29 |
| Scarto | -0,14 | -0,18 | -0,10 |
| Interessi incassati | +2,20 | +2,33 | +3,23 |
| Interessi pagati | -3,56 | -3,56 | -4,69 |
| Margine sulle notti | -3,39 | -3,49 | -4,93 |

## Per anno
| Anno | A | B | C | A prima delle spese | A con lira più cara |
|---|---|---|---|---|---|
| 2016 | -5,25% | -7,71% | -14,83% | -1,35% | -6,9% |
| 2017 | -8,95% | -5,80% | -11,57% | -4,83% | -10,6% |
| 2018 | -19,69% | -20,45% | -17,88% | -14,98% | -20,9% |
| 2019 | -18,90% | -18,30% | -10,44% | -14,94% | -19,4% |
| 2020 | +6,51% | +3,09% | -2,30% | +12,82% | +3,8% |
| 2021 | -8,00% | -10,61% | -9,49% | -3,70% | -9,0% |
| 2022 | -1,78% | -1,88% | +5,77% | +2,47% | -2,8% |
| 2023 | +1,77% | +1,09% | +5,54% | +5,51% | -0,3% |
| 2024 | -17,26% | -19,72% | -16,86% | -7,99% | -19,9% |

Per scrivere i rendimenti per anno dei tre gruppi: `riassunto.csv`.

## Letture accanto (non decidono)
| Gruppo, versione | Rendimento l'anno | Sharpe | t | Probabilità | Discesa | Mesi in guadagno | Anni in perdita |
|---|---|---|---|---|---|---|---|
| 28, A | -9,87% | -0,73 | -2,20 | 0,004 | -63,5% | 41 | 2016-2019, 2021-2024 |
| 28, B | -10,55% | -0,78 | -2,35 | 0,003 | -65,8% | 44 | tutti |
| 28, C | -8,07% | -0,46 | -1,39 | 0,034 | -59,2% | 50 | 2016-2021, 2024 |
| 20, A | -6,67% | -0,49 | -1,42 | 0,062 | -49,3% | 43 | 2016-2019, 2021, 2022, 2024 |
| 20, B | -7,90% | -0,58 | -1,60 | 0,046 | -55,0% | 43 | 2016-2019, 2021, 2022, 2024 |
| 20, C | -9,49% | -0,59 | -1,70 | 0,035 | -61,3% | 43 | 2016-2019, 2021, 2024 |

Per tutte: esame intero: no (netto non positivo, anni in perdita, t sotto 3, probabilità sotto 0,80). Prima delle spese le 28 fanno -7,47% (A) e le 20 +2,15% (A).

### Ogni coppia da sola (versione A, 1 volta il conto, probabilità contando 48)
4 coppie su 48 chiudono in guadagno; nessuna passa l'esame; ognuna ha almeno 3 anni in perdita.

| Coppia | Rendimento l'anno | Sharpe | t | Probabilità | Anni in perdita |
|---|---|---|---|---|---|
| USDTRY | +7,42% | 0,57 | 1,38 | 0,34 | 4 |
| EURTRY | +4,82% | 0,38 | 1,04 | 0,16 | 3 |
| CHFJPY | +2,73% | 0,45 | 1,35 | 0,20 | 3 |
| SGDJPY | +0,77% | 0,16 | 0,49 | 0,05 | 4 |
| EURJPY | -0,08% | 0,02 | 0,07 | 0,02 | 6 |
| ... | | | | | |
| EURNZD | -4,84% | -0,78 | -2,35 | 0,00 | 8 |
| NZDUSD | -5,17% | -0,70 | -2,10 | 0,00 | 8 |
| NZDJPY | -5,28% | -0,66 | -1,97 | 0,00 | 8 |
| USDZAR | -5,70% | -0,45 | -1,35 | 0,00 | 6 |
| ZARJPY | -6,28% | -0,45 | -1,34 | 0,00 | 6 |

Con la lira più cara di 20 punti USDTRY passa a -7,67% e EURTRY a -10,09% l'anno: restano in guadagno 2 coppie su 48.

### Per valuta (versione A)
Il gruppo è in perdita, quindi la "quota del guadagno di una sola valuta" non ha senso. L'unica valuta le cui coppie insieme sono in guadagno è la lira turca (USDTRY +4,9 e EURTRY +4,5 punti di contributo, somma semplice sui nove anni). Le perdite maggiori stanno nelle coppie con dollaro americano, dollaro neozelandese ed euro. Dettaglio in `per_valuta.csv`.

## Sensibilità alle versioni vicine
Le tre durate danno lo stesso esito (da -8,4% a -9,3% l'anno, sette anni in perdita per ognuna, non sempre gli stessi). Il risultato non dipende dalla scelta delle durate.

## Anomalie e possibili errori
* Il risultato è molto peggiore del conto a mente delle regole (circa +1% netto). La parte di spese torna (margine 3,4% contro 3,5% previsto, differenza e scarto 0,54% contro 0,5%, valore aperto 3,19 contro 3,25, cambi di verso 138 contro 140); è il prezzo a mancare (-3,4% l'anno contro +5% ipotizzato).
* Per escludere un errore ho rifatto il conto del solo prezzo in modo grezzo e separato (chiusure prima delle 16:00, quote di fine mese, nessuna spesa): gli anni coincidono nel segno ed entro 1,5 punti, tranne il 2022 (+6,1% contro +2,5%); il conto grezzo non è salvato in un file (2018 -13,6% contro -15,0%, 2019 -15,4% contro -14,9%, 2020 +11,6% contro +12,8%).
* Il minimo di volatilità del 5% dà ai cambi legati la quota massima (0,167 volte il conto ciascuno), come da regole.
* Nessun errore trovato negli strumenti comuni o nei dati oltre ai difetti già scritti nella scheda.

## Che cosa non è verificato
* Revisione indipendente.
* La perdita dentro il giorno usa le chiusure dei minuti, non massimi e minimi; non è calcolata per le coppie da sole.
* Il conto grezzo separato controlla solo il prezzo, non le spese.
* Margini dell'intermediario e scarto sono quelli della scheda (il margine viene da una ricerca, lo scarto è una stima).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che blocchi o cambi l'esito.

## Letture delle regole che ho dovuto scegliere
Per intero in `AMBIGUITA.md`. Le principali: pesi della volatilità riportati a somma 1; coppia senza dati a fine mese tiene le sue unità; conto del momento valutato ai prezzi delle 9:00; le 28 e le 20 sono conti a sé divisi per il loro numero di coppie; differenza doppia comprende la commissione.

## Fatti per la scheda
1. Con posizioni miste su tutte le 48 coppie il solo margine dell'intermediario sulle notti costa in media circa 1,07% l'anno per ogni volta il conto tenuta aperta (2016-2024).
2. In 8 casi coppia-fine mese (marzo, aprile, giugno, agosto 2023 e novembre 2021) non c'è nessun prezzo fra le 15:30 e le 16:00 di New York né l'ultimo giorno del mese né nei 5 giorni di scambio prima.
