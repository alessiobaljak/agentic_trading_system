# Prova 224: un conto solo, le strategie di pochi giorni a turno (30 dicembre 2026; solo fino al 31/12/2024)

**La versione fissata (A) non passa**: cade la condizione 2 (contro la migliore da sola rende di più ma scende un po' di più). La riserva a parti uguali non è proponibile. **Il 2025-2026 non si apre.**
Periodo 2/5/2016 - 31/12/2024. Regole `REGOLE_224.md`, letture e costi `AMBIGUITA_224.md`. Parità superata per tutte le 11 (`risultati_224/parita.csv`). Nessun revisore. Versioni contate nell'esame: 3 (4 per U).

## Versioni e confronti
| | l'anno | discesa | Sharpe oltre i contanti | anni in perdita oltre gli interessi | con m = 1 |
|---|---|---|---|---|---|
| **A a turni (fissata)** | 20,8% | -18,2% | 1,10 | 2022 | 19,7% / -21,1% |
| B per famiglie | 19,3% | -21,7% | 1,02 | 2022 | 12,3% / -13,0% |
| C con la notte | 27,1% | -18,0% | 1,35 | 2018, 2022 | 26,4% / -18,8% |
| U parti uguali, conto solo | 18,2% | -21,6% | 0,97 | 2018, 2022 | 12,8% / -14,3% |
| U più la 176 | 24,1% | -22,1% | 1,22 | | 20,4% / -13,3% |
| Migliore da sola (VIX) | 17,3% | -16,8% | 1,10 | | |
| 176 da sola (2018-2024) | 19,7% | -12,0% | 1,58 | | |
| Parti uguali a fette (informazione) | 13,8% | -21,8% | 0,85 | | |
| SPY | 14,8% | -33,7% | 0,75 | 2018, 2022 | |

## Le condizioni
| Condizione | A | B | C |
|---|---|---|---|
| 1. più dello SPY, discesa non peggiore | sì | sì | sì |
| 2. contro la migliore da sola | **no**: +3,5 punti, discesa 1,4 punti peggiore | **no**: discesa 4,9 peggiore | **no**: discesa 1,2 peggiore; anche contro la 176 (30,2% dal 2018 ma discesa -18,0% contro -12,0%) |
| 3. meglio di U | sì: 20,8 contro 18,2; 1,10 contro 0,97; -18,2 contro -21,6 | **no**: discesa 0,1 peggiore | sì: 27,1 contro 24,1 (U più 176) |
| 4. meglio della migliore alla stessa discesa | sì: 20,8 contro 18,1 (moltiplicatore 1,08) | **no**: 19,3 contro 20,2 (1,28) | sì: 27,1 contro 18,0 (1,07) |
| 5. probabilità contro lo SPY (a; b) | sì: 0,88; 0,98 | sì: 0,82; 0,95 | sì: 0,97; 1,00 |
| 6. esame intero | **passa** (t 3,71; in perdita solo 2022) | passa (t 3,56) | **no** (2018 e 2022 in perdita; t 4,32) |
| 7. controlli | sì | **no** (senza l'episodio non batte U) | sì |
| 8. caso | sì: terne al 98,8° percentile, segnali fatti scorrere al 100° | **no**: famiglie al 76,5° | non richiesto |

U: probabilità 0,77 e 0,77, esame intero **no** (2018 e 2022), condizione 1 vera in tutti e tre i controlli: non proponibile.

## Controlli (l'anno / discesa)
| | A | U | B | C | U più 176 |
|---|---|---|---|---|---|
| un giorno di ritardo | 18,5 / -24,3 | 16,8 / -25,5 | 17,2 / -22,9 | 24,6 / -25,3 | 22,6 / -26,0 |
| spese doppie | 19,4 / -18,8 | 17,3 / -22,2 | 17,8 / -21,9 | 17,6 / -23,7 | 15,2 / -27,7 |
| senza l'episodio | 20,7 / -18,1 (6/2-1/5/2020) | 18,7 / -21,6 | 19,3 / -21,7 (23/2-18/5/2022) | 25,3 / -18,0 (18/2-12/5/2020) | 22,8 / -22,1 |

## Anno per anno (%, totale)
| anno | A | B | C | U | migliore (VIX) | SPY | contanti | A sopra U | A sopra SPY |
|---|---|---|---|---|---|---|---|---|---|
| 2016 (da maggio) | 5.2 | 2.7 | 5.2 | 4.7 | 4.7 | 10.1 | 0.2 | sì | no |
| 2017 | 20.0 | 18.4 | 20.0 | 19.7 | 19.4 | 21.7 | 0.9 | sì | no |
| 2018 | 3.6 | 1.2 | -1.3 | -0.3 | -3.1 | -4.6 | 1.9 | sì | sì |
| 2019 | 37.5 | 37.0 | 31.9 | 35.5 | 22.5 | 31.2 | 2.1 | sì | sì |
| 2020 | 52.3 | 42.6 | 97.1 | 47.7 | 32.4 | 18.3 | 0.4 | sì | sì |
| 2021 | 25.8 | 25.0 | 51.2 | 24.7 | 26.2 | 28.7 | 0.0 | sì | no |
| 2022 | -10.3 | -7.6 | -7.3 | -15.1 | 0.4 | -18.2 | 2.0 | sì | sì |
| 2023 | 31.5 | 29.8 | 32.9 | 28.5 | 25.0 | 26.2 | 5.2 | sì | sì |
| 2024 | 26.8 | 27.9 | 32.4 | 25.2 | 28.0 | 24.9 | 5.1 | sì | sì |

## Come lavora A
* Moltiplicatore medio 0,93 (massimo 1,66); posizioni di notte in media 1,18 volte il conto (massimo 1,93), di giorno 1,21 (massimo 1,90). Il margine minimo è sempre bastato.
* Spese 1,2 punti l'anno, debito 1,3, prestito dei corti 0,2; scambi 42 volte il conto l'anno. Unire le posizioni ne risparmia poco (41,5 contro 40,1).
* Ordini: mediano 5 $ (sono quasi tutte piccole correzioni), il 14% sotto 1 $. Allo scoperto il più piccolo è di 233 $; l'arrotondamento ad azioni intere cambia di oltre il 20% la posizione in 313 ordini corti su 7.397.
* Contributo lordo, punti l'anno: 35 3,8; 20 3,8; 153 2,4; VIX 2,2; 61 2,1; 116 2,0; 60 1,9; 56 1,5; 96 1,4; 50 1,4; 88 0,9.
* In C il 16% dei titoli della 176 costa più di 100 $: con 10.000 $ non si comprano interi (la serie usata non lo simula).

## A senza ciascuna delle 11
Resta sopra lo SPY in tutti i casi (18,6% - 22,4%). Senza la 35 la discesa va a -24,4% e non batte più U; negli altri dieci casi batte U (`risultati_224/senza_una.csv`).

## Cosa regge e cosa no
* Regge: il conto unico con le tre a turno batte lo SPY, le parti uguali (in tutti i nove anni) e il caso; con spese doppie e con ritardo resta sopra lo SPY.
* Non regge: non è meglio della migliore da sola a parità della regola scritta; B non aggiunge niente; C ha due anni in perdita.

## Problemi
* **Bloccanti**: nessuno trovato nel calcolo.
* **Alto**: chi sta a turno (20, 35, 88) è stato scelto dopo aver visto i risultati delle singole sugli stessi anni; il confronto con le 165 terne non toglie questo difetto.
* **Alto**: A dipende dalla 35: senza, la discesa sale a -24,4% e non batte le parti uguali.
* **Alto**: con ogni ordine una seduta dopo la discesa di A passa da -18,2% a -24,3%.
* **Alto**: in tutto 29 versioni di conti insieme su queste strategie e questi anni; le strategie sono nel paper per il loro passato e il 2025-2026 l'hanno già visto.
* Medio: A supera lo SPY in 6 anni su 9 (sotto nel 2016, 2017, 2021).
* Medio: nel controllo del ritardo la 176 non si può ritardare; in C l'arrotondamento dei titoli non è simulato.
* Non verificato: nessuna revisione di backtest-auditor; ordini veri alle due ore (aste da 30.000 $); codice non salvato in git.

## File
`calcolo_224.py` (motore e parità), `lettura_224.py`, `posizioni.py`, `varianti_224.csv`, `risultati_224/` (`serie.csv.gz`, `serie_sole.csv.gz`, `per_anno.csv`, `parita.csv`, `senza_una.csv`, `versioni.json`, `caso_*.json`).
