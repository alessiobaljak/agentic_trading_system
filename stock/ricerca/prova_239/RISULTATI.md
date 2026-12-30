# Prova 239: risultati (2016-2024, conto da 10.000 $)

**V1 (quella che decide): lettura scritta prima: non passa; esame intero: no (t robusto 1.82 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1).** Il 2025-2026 non è stato aperto né guardato.

| versione | l'anno | discesa | SPY l'anno | SPY discesa | finale $ | SPY $ | anni in perdita | anni in perdita (composti) | prob. a | prob. b | t | rimescolati |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 doppio 7 SPY | +6,2% | -11,8% | +14,4% | -33,7% | 17122 | 33525 | 2 [2018, 2022] | 4 [2018, 2020, 2022, 2023] | 0,16 | 0,00 | 1,82 | 0/100 |
| V2 SPY sempre + 100% a debito | +16,9% | -37,8% | +14,4% | -33,7% | 40783 | 33525 | 2 [2018, 2022] | 2 [2018, 2022] | 0,42 | 0,44 | 2,42 | 0/100 |
| V3 doppio 7 QQQ | +9,2% | -13,6% | +14,4% | -33,7% | 21959 | 33525 | 3 [2016, 2018, 2022] | 3 [2016, 2018, 2022] | 0,34 | 0,01 | 2,23 | 1/100 |

## Condizioni
| versione | 1 criterio | 2a prob. | 2b prob. differenza | 3 rimescolato | 4 esame intero |
|---|---|---|---|---|---|
| V1 | no | no | no | sì | no |
| V2 | no | no | no | sì | no |
| V3 | no | no | no | sì | no |

* V1: esame intero: no (t robusto 1.82 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1); probabilità da sola con lo sconto 0,87; Sharpe oltre i contanti 0,47 (SPY 0,73).
* V2: esame intero: no (t robusto 2.42 sotto 3; 2 anni in perdita (2018, 2022), al massimo 1); probabilità da sola con lo sconto 0,96; Sharpe oltre i contanti 0,68 (SPY 0,73).
* V3: esame intero: no (t robusto 2.23 sotto 3; 3 anni in perdita (2016, 2018, 2022), al massimo 1); probabilità da sola con lo sconto 0,94; Sharpe oltre i contanti 0,62 (SPY 0,73).

## Operazioni
| versione | ingressi 2016-2024 | chiuse | vinte | guadagno medio | perdita media | chiusure forzate per margine |
|---|---|---|---|---|---|---|
| V1 | 86 | 85 | 74% | +1,5% | -2,3% | 0 |
| V2 | 86 | 85 | 74% | +1,5% | -2,3% | 0 |
| V3 | 92 | 91 | 74% | +2,1% | -3,0% | 0 |

## Anno per anno (guadagno del conto)
| anno | V1 | V2 | V3 |
|---|---|---|---|
| 2016 | +13,4% | +23,4% | -3,3% |
| 2017 | +9,1% | +29,6% | +19,6% |
| 2018 | -3,7% | -12,1% | -0,3% |
| 2019 | +5,5% | +33,4% | +4,3% |
| 2020 | -0,0% | +15,5% | +24,6% |
| 2021 | +22,9% | +54,0% | +14,9% |
| 2022 | -6,8% | -26,4% | -5,9% |
| 2023 | +5,0% | +25,1% | +9,5% |
| 2024 | +13,2% | +32,8% | +23,7% |

## Prima del 2016 (solo informazione, fuori dalla lettura; contanti a zero prima del 2006)
| versione | da | l'anno | discesa | SPY l'anno | SPY discesa |
|---|---|---|---|---|---|
| V1 | 1993-11-12 | +7,1% | -16,9% | +8,9% | -55,2% |
| V2 | 1993-11-12 | +13,4% | -58,6% | +8,9% | -55,2% |
| V3 | 1999-12-22 | +6,5% | -26,6% | +4,1% | -55,2% |

## Da sapere
Il segnale si conosce a chiusura fatta: l'ordine è all'apertura dopo, non alla chiusura come nel libro.

Non verificato: scarto e prezzo d'apertura veri (ipotesi); tasse SEC e FINRA e tasso del debito di oggi applicati a tutto il periodo; data del salvataggio delle regole (la storia di git non è stata letta). Nessuna revisione indipendente.

File: `AMBIGUITA.md`, `varianti.csv`, `esito.json`, `operazioni_V*.csv`, `prova.py`; motore `../prova_238/motore.py`.

## Nota sugli anni
V1: l'esame (somma dei rendimenti giornalieri) conta 2 anni in perdita (2018, 2022); col guadagno composto oltre gli interessi sono **4** (2018, 2020, 2022, 2023).
