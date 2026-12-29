# Prova 217: il regista delle 12 strategie del paper (29 dicembre 2026)

**Limite (REGOLE.md sezione 1)**: le 12 sono state scelte per il paper da chi conosceva il loro passato. Il confronto con lo SPY e' quindi gonfiato; il confronto piu' pulito e' regista contro 12 sempre accese.

## Riepilogo
**La versione A (fissata) non passa la lettura.** Periodo giudicato 2/2/2017 - 31/12/2024, 1991 giorni (prima decisione 31/1/2017 con 10 strategie disponibili).

| Condizione (A) | numeri | esito |
|---|---|---|
| 1. criterio del proprietario | 16,40% l'anno contro 14,62% dello SPY; discesa -17,4% contro -33,7% | vera |
| 2. meglio delle 12 sempre accese | 16,40% contro 15,93%; Sharpe 1,13 contro 1,07; discesa -17,4% contro -17,7% | vera (margini piccoli) |
| 3a. probabilita' di battere lo SPY | 0,879 (serve 0,80) | vera |
| 3b. probabilita' sulla serie differenza | 0,315 (serve 0,80) | **falsa** |
| 4. esame intero | esame intero: no (2 anni in perdita: 2018, 2022); t robusto 3,26, probabilita' con sconto 0,997 | **falsa** |
| 5. decisioni rimescolate | tutte vere 1, 2, 3 in 0 giri su 100 (al massimo 5) | vera, ma vuota: la 3b non riesce in nessun giro |

Il 2025-2026 non si apre.

## Le versioni e i confronti
| | rendimento l'anno | discesa | Sharpe oltre i contanti | 1 | 2 | 3a | 3b | esame intero |
|---|---|---|---|---|---|---|---|---|
| A (252, rischio SPY) | 16,40% | -17,4% | 1,13 | si' | si' | 0,879 | 0,315 | no (2018, 2022) |
| B (252, m=1) | 13,04% | -12,1% | 1,29 | no | no | 0,944 | 0,101 | no (2018, 2022) |
| C (63, rischio SPY) | 19,45% | -13,4% | 1,38 | si' | si' | 0,975 | 0,533 | passa (in perdita solo 2018) |
| D (inverso volatilita') | 14,07% | -13,9% | 1,15 | no | no | 0,899 | 0,151 | no (2018, 2022) |
| 12 sempre accese, rischio SPY | 15,93% | -17,7% | 1,07 | | | | | |
| 12 sempre accese, m=1 | 13,15% | -10,5% | 1,26 | | | | | |
| SPY | 14,62% | -33,7% | 0,71 | | | | | |

C non passa la 3b e comunque non puo' prendere il posto di A (REGOLE.md sezione 6).

## La prova come e' scritta, e scala di tempo
`REGOLE.md` (congelato) e `STRATEGIE.md`; letture in `AMBIGUITA.md` (scritte alle 21:34 UTC, prima di ogni rendimento). Giorni di borsa di SPY; decisione a fine mese con dati fino al giorno prima (D-1), quote dal secondo giorno di borsa del mese dopo.

## Implementazione
`dati.py` (serie e rigenerazioni), `motore.py` (regola), `prova.py` (versioni, confronti, rimescolate), `controllo.py`, `test_prova217.py` (5 test, passano). Codice non salvato in git. Seme 217.

## Varianti provate
4: A, B, C, D, registrate una volta in `varianti.csv`. Controlli (non versioni): 100 giri rimescolati, 12 ricalcoli senza una strategia.

## Risultati
Per anno (%, totale):

| anno | A | B | C | D | uguali SPY | uguali m=1 | SPY | contanti |
|---|---|---|---|---|---|---|---|---|
| 2017 (da febbraio) | 17,8 | 13,5 | 18,1 | 13,4 | 16,3 | 13,3 | 19,5 | 0,9 |
| 2018 | -2,2 | 0,9 | 0,7 | -1,9 | -2,9 | 0,4 | -4,6 | 1,9 |
| 2019 | 19,8 | 14,7 | 21,9 | 15,6 | 23,2 | 17,8 | 31,2 | 2,1 |
| 2020 | 32,0 | 23,5 | 45,0 | 30,6 | 34,0 | 24,9 | 18,3 | 0,4 |
| 2021 | 29,6 | 22,1 | 30,8 | 23,2 | 29,0 | 21,4 | 28,7 | 0,0 |
| 2022 | -7,9 | -3,2 | 6,6 | -4,0 | -12,1 | -5,9 | -18,2 | 2,0 |
| 2023 | 22,7 | 15,9 | 13,6 | 18,7 | 23,0 | 17,7 | 26,2 | 5,2 |
| 2024 | 24,2 | 18,6 | 22,3 | 20,1 | 23,6 | 18,1 | 24,9 | 5,1 |

| | A | B | C | D | uguali SPY | uguali m=1 |
|---|---|---|---|---|---|---|
| cambi l'anno | 11,3 | 11,3 | 24,9 | 11,3 | 0,25 | 0,25 |
| capitale scambiato l'anno (per la leva), volte | 4,9 | 2,9 | 10,3 | 6,4 | 0,75 | 0,51 |
| spese, punti l'anno | 0,24 | 0,15 | 0,52 | 0,32 | 0,04 | 0,03 |
| prestito, punti l'anno | 3,76 | 0,00 | 3,69 | 4,70 | 3,30 | 0,00 |
| contanti medi (negativo = debito) | -55% | 0% | -54% | -68% | -48% | 0% |
| m medio / massimo | 1,55 / 1,90 | 1 / 1 | 1,62 / 3,80 | 1,69 / 1,90 | 1,48 / 1,50 | 1 / 1 |
| mesi (su 95) in cui il tetto ha ridotto m | 82 | 0 | 81 | 95 | 87 | 0 |
| giorni di riduzione giornaliera | 0 | 0 | 0 | 0 | 0 | 0 |
| leva massima (sulle L) | 1,96 | 1,38 | 1,97 | 1,95 | 1,96 | 1,33 |

Strategia per strategia, versione A (tutte le versioni in `risultati/per_strategia.csv`; contanti medi nella tabella sopra):

| strategia | mesi disponibile | mesi accesa | quota media (w) | contributo, punti l'anno |
|---|---|---|---|---|
| 13 | 85 | 67 | 8,1% | 0,73 |
| 20 | 95 | 86 | 9,1% | 1,45 |
| 35 | 95 | 91 | 10,7% | 2,21 |
| 50 | 95 | 80 | 8,3% | 1,59 |
| 56 | 95 | 81 | 8,2% | 1,53 |
| 60 | 95 | 74 | 7,3% | 1,23 |
| 61 | 95 | 61 | 5,9% | 0,91 |
| 88 | 95 | 83 | 9,9% | 0,71 |
| 96 | 95 | 78 | 8,0% | 1,49 |
| 116 | 95 | 79 | 7,9% | 1,95 |
| 153 | 95 | 81 | 8,2% | 1,68 |
| 176 | 71 | 70 | 8,4% | 4,46 |

Controllo "A senza una" (`risultati/senza_una.csv`): togliendo una qualunque fra le altre 11, A resta sopra lo SPY (16,1% - 17,9%). **Senza la 176: A 12,80%, discesa -21,0%, Sharpe 0,83, sotto lo SPY**; le uguali senza la 176: 13,34%, -19,7%, 0,85 (meglio di A).

Correlazione media fra le 12: 0,28; le piu' alte 116-153 0,91, 61-153 0,89, 56-116 0,83, 61-116 0,83 (`risultati/correlazione.csv`).

Rimescolate: Sharpe sopra quello vero in 14 giri su 100, rendimento sopra in 19; mediane 15,1% e Sharpe 1,01; condizione 1 vera in 60 giri, 2 in 17, 3a in 50, 3b in 0.

## Variante migliore e sensibilita'
C (63 giorni) e' la migliore nei numeri (19,45%, discesa -13,4%, Sharpe 1,38). La finestra conta molto: da 252 a 63 giorni il rendimento sale di 3 punti; i pesi per volatilita' (D) lo fanno scendere di 2,3 e sotto lo SPY. E' una sola finestra vista dopo i risultati: non si puo' scegliere.

## Anomalie, problemi e cose non verificate
* **Alto**: "togliendo la 176 la versione A smette di battere lo SPY (12,80% contro 14,62% l'anno)" (regola della sezione 9).
* **Medio**: le serie 96 (commissione 0,05%) e le altre hanno costi di scarto o commissione uguali o piu' alti di quelli del README (alle aste 0): lasciati, a sfavore.
* **Medio**: il prestito del 6,75% si paga anche per fette che stanno ferme senza interessi (strategie fuori dal mercato o solo di notte): lettura delle regole, prudente.
* **Basso**: il file della 50 comincia il 6/1/2011, la scheda dice 9/10/2001; nessun effetto (il periodo giudicato parte nel 2017).
* **Non verificato**: le serie delle 12 prove sono usate come sono (rifatte e coincidenti al 1e-16 solo 60, 61, 116 con i costi originali); la leva L e' quella scritta, senza controllare di quanto le posizioni interne scivolino sopra; regole controllate come salvate solo con `git status` (storia non letta); nessun revisore.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi il verdetto.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-12 e la tabella delle 12 serie).
