# Prova 241: risultati (2016-2024, conto da 10.000 $)

**V1 (quella che decide): lettura scritta prima: non passa; esame intero: no (t robusto 1.28 sotto 3; probabilita' con lo sconto per 3 versioni 0.72 sotto 0,80; 2 anni in perdita (2020, 2022), al massimo 1).** Il 2025-2026 non è stato aperto né guardato.

| versione | l'anno | discesa | SPY l'anno | SPY discesa | finale $ | SPY $ | anni in perdita | anni in perdita (composti) | prob. a | prob. b | t | rimescolati |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 regola B, quota f/2 | +3,1% | -9,7% | +14,4% | -33,7% | 13203 | 33525 | 2 [2020, 2022] | 2 [2020, 2022] | 0,08 | 0,00 | 1,28 | 0/100 |
| V2 regola C, quota f/2 | +2,9% | -2,5% | +14,4% | -33,7% | 12918 | 33525 | 4 [2018, 2020, 2022, 2023] | 4 [2018, 2020, 2022, 2023] | 0,15 | 0,00 | 1,72 | 0/100 |
| V3 SPY sempre + f/2 a debito (regola B) | +15,3% | -42,9% | +14,4% | -33,7% | 36021 | 33525 | 2 [2018, 2022] | 2 [2018, 2022] | 0,44 | 0,27 | 2,45 | 2/100 |

## Condizioni
| versione | 1 criterio | 2a prob. | 2b prob. differenza | 3 rimescolato | 4 esame intero |
|---|---|---|---|---|---|
| V1 | no | no | no | sì | no |
| V2 | no | no | no | sì | no |
| V3 | no | no | no | sì | no |

* V1: esame intero: no (t robusto 1.28 sotto 3; probabilita' con lo sconto per 3 versioni 0.72 sotto 0,80; 2 anni in perdita (2020, 2022), al massimo 1); probabilità da sola con lo sconto 0,72; Sharpe oltre i contanti 0,35 (SPY 0,73).
* V2: esame intero: no (t robusto 1.72 sotto 3; 4 anni in perdita (2018, 2020, 2022, 2023), al massimo 1); probabilità da sola con lo sconto 0,82; Sharpe oltre i contanti 0,46 (SPY 0,73).
* V3: esame intero: no (t robusto 2.45 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1); probabilità da sola con lo sconto 0,94; Sharpe oltre i contanti 0,69 (SPY 0,73).

## Operazioni
| versione | ingressi 2016-2024 | chiuse | vinte | guadagno medio | perdita media | chiusure forzate per margine |
|---|---|---|---|---|---|---|
| V1 | 29 | 29 | 90% | +1,9% | -4,4% | 0 |
| V2 | 86 | 85 | 74% | +1,5% | -2,3% | 0 |
| V3 | 29 | 29 | 90% | +1,9% | -4,4% | 0 |

## Anno per anno (guadagno del conto)
| anno | V1 | V2 | V3 |
|---|---|---|---|
| 2016 | +2,7% | +3,1% | +14,4% |
| 2017 | +2,2% | +2,7% | +22,9% |
| 2018 | +5,3% | +0,7% | -1,9% |
| 2019 | +2,5% | +2,8% | +31,5% |
| 2020 | -1,9% | +0,3% | +14,4% |
| 2021 | +3,1% | +4,5% | +32,2% |
| 2022 | +1,8% | +0,1% | -18,4% |
| 2023 | +5,8% | +5,1% | +26,9% |
| 2024 | +6,9% | +6,7% | +26,9% |

## Quota usata (solo informazione)
| regola | media su tutti i giorni | media nei giorni dentro | ingressi 2016-2024 saltati | quota agli ingressi (minima - massima) |
|---|---|---|---|---|
| B | 4.1% | 32.6% | 0 di 29 | 29.8% - 34.4% |
| C | 6.1% | 21.5% | 0 di 86 | 20.2% - 23.0% |

## Da sapere
La quota non supera la metà del conto: nella V1 la gran parte dei soldi resta ferma. Prova che la quota non guarda avanti: `test_quota.py`.

Non verificato: scarto e prezzo d'apertura veri (ipotesi); tasse SEC e FINRA e tasso del debito di oggi applicati a tutto il periodo; data del salvataggio delle regole (la storia di git non è stata letta). Nessuna revisione indipendente.

File: `AMBIGUITA.md`, `varianti.csv`, `esito.json`, `operazioni_V*.csv`, `prova.py`; motore `../prova_238/motore.py`.
