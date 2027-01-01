# Prova 344: risultati (2016-2024, calcolati il 1° gennaio 2027; il 2025-2026 non si apre)

**La versione fissata V1 non passa: fallisce tutte le condizioni. L'originale resta com'è.** Esame intero di V1: **no** (t robusto 2,69 sotto 3; 2018 in perdita).

## Controllo dell'originale (`AMBIGUITA.md`)
Il controllo scritto all'inizio è fallito per poco (0,0000149 contro 0,00001 in un giorno): la soglia era sbagliata. Con la formula delle spese della 34 sulle posizioni di questo programma la serie salvata torna a 1e-16 (4.279 giorni, 2008-2024). La correzione è stata scritta prima di ogni rendimento della variante.

## Tabella (10.000 $, quote intere, spese del README)
| | l'anno | discesa | Sharpe oltre i contanti | mesi in guadagno su 100 | anni in perdita (conto dell'esame) | anni in perdita (composto) | quota media / massima |
|---|---|---|---|---|---|---|---|
| V1 (fissata, tetto 1,5) | 13,0% | -14,6% | 0,83 | 63 | 2018 | 2016, 2018, 2022 | 0,93 / 1,52 |
| V2 (tetto 2,0) | 10,7% | -19,0% | 0,59 | 61 | 2016, 2018, 2022 | 2016, 2018, 2022 | 1,10 / 2,08 |
| V3 (tetto 1,0) | 13,4% | -10,9% | 1,08 | 67 | nessuno | nessuno | 0,71 / 1,01 |
| O (originale) | 17,3% | -16,4% | 1,11 | 70 | 2018 | 2018, 2022 | 0,83 / 1,02 |
| Ok (originale a quota 1,116) | 18,6% | -18,5% | 1,09 | 70 | 2018 | 2018, 2022 | 0,93 / 1,15 |
| SPY | 14,4% | -33,7% | 0,73 | 71 | | 2018, 2022 | |

## Lettura scritta prima (V1)
| condizione | numero | esito |
|---|---|---|
| 1. più dello SPY con discesa non peggiore | 13,0% contro 14,4%; -14,6% contro -33,7% | no |
| 2a. probabilità dello Sharpe sopra lo SPY (0,80) | 0,62 (0,61 con i giorni veri) | no |
| 2b. serie V1 - SPY con lo sconto per 3 (0,80) | 0,28 | no |
| 3a. rende più di O | 13,0% contro 17,3% | no |
| 3b. Sharpe sopra O | 0,83 contro 1,11 | no |
| 3c. meglio di Ok | 13,0% contro 18,6% | no |
| 3d. non più anni in perdita di O | composto 3 contro 2 | no |
| 4. segnale rimescolato: il punto 1 passa al massimo 50 volte su 1.000 | 136 | no |
| 5. dose rimescolata: V1 supera almeno 950 giri su 1.000 | 105 | no |

La dose fa peggio che messa a caso negli stessi giorni (Sharpe mediano rimescolato 0,95 contro 0,83 vero).

## Esame intero
| | t robusto (con i giorni veri) | giorni efficaci / veri | probabilità con sconto (con i giorni veri) | anni in perdita | esito |
|---|---|---|---|---|---|
| V1 | 2,69 (2,48) | 2.665 / 2.264 | 0,98 (0,99 senza sconto) | 2018 | no |
| V2 | 1,94 (1,77) | 2.713 / 2.264 | 0,91 (0,96 senza sconto) | 2016, 2018, 2022 | no |
| V3 | 3,49 (3,24) | 2.633 / 2.264 | 1,00 | nessuno | passa (non è la fissata) |

**V3 non è una candidata**: passa l'esame ma rende meno dello SPY (13,4% contro 14,4%) e dell'originale (17,3%), non era la versione fissata, e con 0,02% di scarto perde il 2022 (coi soldi fermi a zero 2018 e 2022).

## Rendimento per anno (%)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 0,3 | 17,8 | -2,1 | 18,4 | 15,0 | 22,4 | 1,8 | 27,9 | 19,1 |
| V2 | -2,6 | 19,0 | -7,1 | 18,7 | 13,4 | 19,8 | 0,6 | 22,1 | 16,9 |
| V3 | 3,3 | 16,2 | 2,4 | 17,7 | 15,9 | 19,9 | 2,6 | 24,4 | 20,5 |
| O | 8,7 | 19,4 | -2,6 | 22,9 | 32,1 | 26,3 | 1,2 | 25,2 | 28,0 |
| SPY | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |

## Accanto (solo informazione)
* 0,02% di scarto per lato: V1 12,3% (discesa -14,7%), V2 10,1%, V3 12,9%, O 16,9%.
* Soldi fermi a zero: V1 12,2%, V2 10,1%, V3 12,8%, O 16,9%.
* V1: 575 ordini, spese 79 $, interessi sul debito 2.274 $, quota al tetto in 873 decisioni su 1.901 accese, nessuna chiusura forzata, 29.910 $ finali (O 42.051 $).
* 2008-2015 (l'anno, discesa, anni in perdita composti): V1 7,2%, -28,0%, 2008 e 2015; V3 6,8%, -23,3%, 2008 e 2015; O 10,1%, -28,2%, 2008; SPY 6,5%, -52,3%, 2008.

## Problemi e cosa non è verificato
Nessun problema Bloccante o Alto trovato da chi ha calcolato; non c'è stata revisione. Non verificati: prezzi d'asta veri (si usa la chiusura di Yahoo), VIX noto alle 16:15 contro l'ordine del giorno dopo (come l'originale), nessun ordine vero.
File: `prova.py`, `AMBIGUITA.md`, `varianti.csv`, `risultati/risultati.json`, `risultati/serie_nette.csv.gz`.

## Fatti per la scheda
* `ricerca/dati/p34_yahoo_VIX.csv` e `ricerca/dati/SPY.csv` coprono insieme 2008-2024 senza giorni mancanti: nessuno scarico serve per un segnale giornaliero su VIX e SPY.
* In un conto a quote intere con ordine in asta deciso il giorno prima, un rialzo fra decisione e asta porta la posizione poco sopra i soldi disponibili: il debito di quel margine va contato.
* `prova_001/esame.py` può contare più giorni efficaci dei giorni veri: t e probabilità si riportano anche limitati ai giorni veri.
