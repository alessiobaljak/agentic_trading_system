# Prova 218: scegliere le strategie secondo il clima del mercato (solo fino al 31/12/2024)

## Riepilogo
La versione fissata (A) **non passa**. Condizioni 1, 2 e 5 vere; la 3 è vera solo a metà (3a sì, 3b no); la 4 no.
**Esame intero: no** (t robusto 2,93 sotto 3; anni in perdita oltre gli interessi 2018 e 2022, al massimo 1). Il 2025-2026 non si apre.

## La prova come è scritta e scala di tempo
`REGOLE.md`, sezioni 2-7 (non riformulate qui). Clima con i dati fino a D-1; decisione a fine settimana (B: a fine mese); quote dai rendimenti di D+2;
252 giorni l'anno. Periodo giudicato 3/5/2016 - 31/12/2024, 2.181 giorni; prima decisione 29/4/2016. Il 2016 è un anno parziale.

## Implementazione
`clima.py`, `controllo.py`, `prova.py`, `test_prova218.py` (5 test passati, su dati finti). Riusati senza modifiche `prova_217/{dati,motore}.py`, `esame.py`, `giudizio.py`.
Commit non letto (per incarico); l'impronta del codice è in `varianti.csv`. Seme 218. Una seconda esecuzione dà `risultati.json` identico.
Ordine: `controllo`, `clima`, `prova`. Letture e costi: `AMBIGUITA.md`, scritto prima di ogni conto.

## Dati
Rigenerazioni di 60, 61, 116 uguali ai file salvati e a `dati/p217`; nessuna data mancante; VIX di FRED dal 1990 uguale alla copia di casa.
Tassa FINRA aggiunta a 13 (0,11 punti l'anno) e 176 (0,19): file in `dati/p218`.

## Il clima, contato prima dei rendimenti
C1 salita e calma, C2 salita e agitata, C3 discesa e calma, C4 discesa e agitata. Giorno per giorno in `risultati/clima.csv`; per anno in `risultati/clima_conti.csv`.

| | C1 | C2 | C3 | C4 |
|---|---|---|---|---|
| giorni da dicembre 2015 | 1268 | 615 | 12 | 391 |
| decisioni settimanali | 255 | 123 | 2 | 73 |
| decisioni mensili | 61 | 25 | 0 | 18 |

C3 quasi non esiste (10 giorni giudicati): la sua colonna della tabella non è provata.

## Varianti provate
Quattro, tutte in `varianti.csv`; nessuna fallita.

| | annuo | discesa massima | Sharpe oltre i contanti | t robusto | 1 | 2 | 3a | 3b | 4 |
|---|---|---|---|---|---|---|---|---|---|
| **A** (fissata) | 14,84% | -18,3% | 1,08 | 2,93 | sì | sì | 0,814 | 0,262 | no |
| B (mensile) | 15,93% | -17,0% | 1,15 | 3,27 | sì | sì | 0,874 | 0,323 | no |
| C (senza m) | 12,00% | -11,9% | 1,18 | 3,22 | no | no | 0,879 | 0,118 | no |
| D (imparata) | 12,48% | -19,5% | 0,84 | 2,44 | no | no | 0,611 | 0,073 | no |
| 12 in parti uguali, settimana, con m | 12,97% | -19,1% | 0,89 | | | | | | |
| 12 in parti uguali, mese, con m | 13,04% | -19,0% | 0,90 | | | | | | |
| 12 in parti uguali, m = 1 | 11,20% | -11,4% | 1,09 | | | | | | |
| SPY | 14,67% | -33,7% | 0,74 | | | | | | |

Tutte e quattro hanno due anni in perdita oltre gli interessi (2018 e 2022). Probabilità con lo sconto dell'esame: A 0,99, B 1,00, C 1,00, D 0,97.

## Le condizioni della A
1. Sì: 14,84% contro 14,67% dello SPY (solo 0,17 punti), discesa -18,3% contro -33,7%.
2. Sì: 14,84% contro 12,97%, Sharpe 1,08 contro 0,89, discesa -18,3% contro -19,1%.
3. (a) sì, 0,814; (b) no, 0,262.
4. No: esame intero non passato (t 2,93; 2018 e 2022 in perdita).
5. Sì: clima rimescolato, 0 giri su 100 con 1, 2 e 3 veri. Sharpe sopra A in 4 giri, annuo sopra A in 6. Mediana dei giri: annuo 9,9%, Sharpe 0,63, discesa -24,6%.

## Anno per anno (%)
| anno | A | B | C | D | parti uguali (settimana) | parti uguali m=1 | SPY | contanti |
|---|---|---|---|---|---|---|---|---|
| 2016 | 4,0 | 5,0 | 4,5 | 1,8 | 2,7 | 3,3 | 9,2 | 0,2 |
| 2017 | 19,3 | 19,4 | 17,7 | 19,6 | 16,9 | 13,8 | 21,7 | 0,9 |
| 2018 | -10,0 | -1,7 | -4,8 | -6,2 | -4,1 | -0,3 | -4,6 | 1,9 |
| 2019 | 13,0 | 11,0 | 12,7 | 20,7 | 20,4 | 15,9 | 31,2 | 2,1 |
| 2020 | 60,1 | 60,9 | 30,6 | 24,8 | 31,1 | 23,0 | 18,3 | 0,4 |
| 2021 | 31,5 | 32,1 | 22,5 | 28,2 | 26,0 | 19,5 | 28,7 | 0,0 |
| 2022 | -9,4 | -7,0 | -2,9 | -14,3 | -14,0 | -7,3 | -18,2 | 2,0 |
| 2023 | 15,4 | 7,8 | 13,0 | 21,5 | 20,4 | 16,0 | 26,2 | 5,2 |
| 2024 | 19,3 | 23,2 | 15,0 | 20,4 | 21,3 | 16,6 | 24,9 | 5,1 |

La A sta sotto lo SPY in 2016, 2017, 2018, 2019, 2023 e 2024: il vantaggio viene dal 2020, 2021 e 2022.

## Uso (A)
| clima | giorni | strategie (quota prima di m / con m) e punti portati in tutto |
|---|---|---|
| C1 | 1226 | 20, 60, 61, 116, 153: 0,20 / 0,23; +10,3, +14,7, +7,8, +15,8, +16,4 |
| C2 | 595 | 13, 35, 50, 56, 96, 176: 0,17 / 0,30; +2,7, +5,6, +9,1, +13,8, +13,3, +23,6 |
| C3 | 10 | 13, 20, 88, 176: 0,25 / 0,47; -0,3, +1,3, 0,0, 0,0 |
| C4 | 350 | 13, 88, 176: 0,33 / 0,63; +6,4, +4,9, +20,9 |

Contributo per strategia in punti l'anno: 176 5,14; 153 1,89; 116 1,82; 60 1,70; 56 1,59; 96 1,54; 20 1,34; 50 1,05; 13 1,01; 61 0,90; 35 0,65; 88 0,57.

| | A | B | C | D |
|---|---|---|---|---|
| cambi di clima l'anno | 8,9 | 3,1 | 8,9 | 8,9 |
| entrate e uscite di strategie l'anno | 84 | 29 | 84 | 31 |
| capitale scambiato l'anno, volte | 31,4 | 11,4 | 21,8 | 11,9 |
| spese, punti l'anno | 1,57 | 0,57 | 1,09 | 0,59 |
| debito, punti l'anno | 3,12 | 3,00 | 0 | 3,49 |
| m medio / massimo | 1,45 / 1,90 | 1,44 / 1,90 | 1 / 1 | 1,51 / 1,69 |
| leva massima | 1,95 | 1,99 | 1,66 | 1,94 |
| tagli per la leva oltre 2 | 0 | 0 | 0 | 0 |

In A il tetto di leva ha ridotto m in 374 decisioni su 453.

## La A senza ciascuna delle 12 (annuo / discesa / Sharpe)
| senza | A | parti uguali | condizione 1 | condizione 2 |
|---|---|---|---|---|
| 13 | 17,1 / -17,8 / 1,18 | 14,0 / -20,3 / 0,92 | sì | sì |
| 20 | 14,7 / -21,0 / 1,05 | 12,9 / -19,4 / 0,88 | sì | no |
| 35 | 15,7 / -18,9 / 1,12 | 12,8 / -21,3 / 0,87 | sì | sì |
| 50 | 15,1 / -18,6 / 1,11 | 13,0 / -18,1 / 0,91 | sì | no |
| 56 | 14,4 / -18,7 / 1,09 | 12,8 / -17,1 / 0,93 | no | no |
| 60 | 14,5 / -18,1 / 1,04 | 12,6 / -18,5 / 0,84 | no | sì |
| 61 | 16,5 / -18,5 / 1,18 | 14,0 / -20,6 / 0,96 | sì | sì |
| 88 | 15,9 / -21,0 / 1,09 | 13,7 / -20,7 / 0,89 | sì | no |
| 96 | 14,5 / -18,5 / 1,07 | 12,6 / -17,8 / 0,89 | no | no |
| 116 | 14,3 / -18,1 / 1,06 | 12,7 / -16,3 / 0,93 | no | no |
| 153 | 14,5 / -18,6 / 1,05 | 12,5 / -19,3 / 0,89 | no | sì |
| 176 | 11,1 / -16,6 / 0,78 | 11,8 / -20,2 / 0,77 | no | no |

## Variante migliore e sensibilità
La B è la migliore per annuo (15,93%) e la sola con m a passare le condizioni 1 e 2 oltre alla A; non può sostituirla e non passa né la 3b né l'esame.

## Anomalie
* **Alto**: `VIXCLS.csv` è finito per errore nella radice del repository (file non salvato in git). Il controllo delle aree ha bloccato lo spostamento; va tolto a mano.
* **Alto**: il margine sullo SPY è di 0,17 punti l'anno e la condizione 1 cade togliendo una qualsiasi fra 56, 60, 96, 116, 153 o 176; senza la 176 la A rende 11,1%.
* Medio: la scheda dà il primo giorno della 50 al 9/10/2001, il file parte dal 6/1/2011. Tocca solo la storia usata dalla D per la 50, non A, B, C.
* Basso: la tassa FINRA non era nelle serie della 13 e della 176.

## Cosa non è verificato
Che le regole siano salvate in git (storia non letta); il margine titolo per titolo dentro 13 e 176; la variante a solo scopo informativo con il debito compensato dai corti (non calcolabile da queste serie);
il valore di oggi della tassa FINRA; nessuna revisione di backtest-auditor. Il 2025-2026 non è stato letto.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
* Nessuna sulle regole. Il file `VIXCLS.csv` in radice: chi lo toglie?

## Letture delle regole che ho dovuto scegliere
In `AMBIGUITA.md`, punti 1-14.
