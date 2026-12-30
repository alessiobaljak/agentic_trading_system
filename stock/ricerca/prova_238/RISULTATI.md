# Prova 238: risultati (2016-2024, conto da 10.000 $)

**V1 (quella che decide): lettura scritta prima: non passa; esame intero: no (t robusto 2.42 sotto 3).** Il 2025-2026 non è stato aperto né guardato.

| versione | l'anno | discesa | SPY l'anno | SPY discesa | finale $ | SPY $ | anni in perdita | anni in perdita (composti) | prob. a | prob. b | t | rimescolati |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 SPY sempre + 100% a debito | +17,3% | -60,8% | +14,4% | -33,7% | 41787 | 33525 | 1 [2022] | 1 [2022] | 0,32 | 0,31 | 2,42 | 0/100 |
| V2 regola base SPY | +5,7% | -28,6% | +14,4% | -33,7% | 16388 | 33525 | 2 [2020, 2022] | 2 [2020, 2022] | 0,09 | 0,00 | 1,45 | 0/100 |
| V3 regola base QQQ | +4,0% | -22,4% | +14,4% | -33,7% | 14225 | 33525 | 4 [2016, 2020, 2022, 2024] | 4 [2016, 2020, 2022, 2024] | 0,01 | 0,00 | 1,04 | 0/100 |

## Condizioni
| versione | 1 criterio | 2a prob. | 2b prob. differenza | 3 rimescolato | 4 esame intero |
|---|---|---|---|---|---|
| V1 | no | no | no | sì | no |
| V2 | no | no | no | sì | no |
| V3 | no | no | no | sì | no |

* V1: esame intero: no (t robusto 2.42 sotto 3); probabilità da sola con lo sconto 0,91; Sharpe oltre i contanti 0,61 (SPY 0,73).
* V2: esame intero: no (t robusto 1.45 sotto 3; probabilita' con lo sconto per 3 versioni 0.73 sotto 0,80; 2 anni in perdita (2020, 2022), al massimo 1); probabilità da sola con lo sconto 0,73; Sharpe oltre i contanti 0,37 (SPY 0,73).
* V3: esame intero: no (t robusto 1.04 sotto 3; probabilita' con lo sconto per 3 versioni 0.56 sotto 0,80; 4 anni in perdita (2016, 2020, 2022, 2024), al massimo 1); probabilità da sola con lo sconto 0,56; Sharpe oltre i contanti 0,22 (SPY 0,73).

## Operazioni
| versione | ingressi 2016-2024 | chiuse | vinte | guadagno medio | perdita media | chiusure forzate per margine |
|---|---|---|---|---|---|---|
| V1 | 29 | 29 | 90% | +1,9% | -4,4% | 1 |
| V2 | 29 | 29 | 90% | +1,9% | -4,4% | 0 |
| V3 | 25 | 25 | 80% | +2,3% | -5,0% | 0 |

## Anno per anno (guadagno del conto)
| anno | V1 | V2 | V3 |
|---|---|---|---|
| 2016 | +19,6% | +7,8% | -1,6% |
| 2017 | +25,2% | +5,0% | +4,2% |
| 2018 | +3,4% | +12,0% | +9,2% |
| 2019 | +32,0% | +3,4% | +10,2% |
| 2020 | +6,5% | -6,0% | -6,8% |
| 2021 | +40,2% | +10,1% | +7,9% |
| 2022 | -18,9% | +1,4% | -1,1% |
| 2023 | +28,6% | +7,3% | +11,0% |
| 2024 | +31,4% | +11,0% | +4,5% |

## Prima del 2016 (solo informazione, fuori dalla lettura; contanti a zero prima del 2006)
| versione | da | l'anno | discesa | SPY l'anno | SPY discesa |
|---|---|---|---|---|---|
| V1 | 1993-11-12 | +12,0% | -54,7% | +8,9% | -55,2% |
| V2 | 1993-11-12 | +4,3% | -10,2% | +8,9% | -55,2% |
| V3 | 1999-12-22 | +4,2% | -13,4% | +4,1% | -55,2% |

## Da sapere
Pochi ingressi: la forza statistica del segnale è limitata.

Non verificato: scarto e prezzo d'apertura veri (ipotesi); tasse SEC e FINRA e tasso del debito di oggi applicati a tutto il periodo; data del salvataggio delle regole (la storia di git non è stata letta). Nessuna revisione indipendente.

File: `AMBIGUITA.md`, `varianti.csv`, `esito.json`, `operazioni_V*.csv`, `prova.py`; motore `../prova_238/motore.py`.

## Nota
V1 ha subito **1 chiusura forzata per margine** (30% sui fondi quotati): a leva 2 nel crollo del 2020. La discesa di -60,8% è molto peggiore di quella dello SPY (-33,7%).
