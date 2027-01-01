# Prova 348: periodo chiuso (versione C)

Dal 1° gennaio 2025 al 2026-12-31. Conto da 1.000 USDT, composto.

## Criterio (solo questo decide)
* 2025 positivo: sì
* 2026 positivo: sì
* Sharpe dei due insieme almeno 0,5: sì

**Esito: PASSA**

2025 +30,9%, 2026 +58,1%; composto +106,9%; Sharpe (settimane) 1.43, (giorni) 1.29; discesa alle mezzanotti -23,9%; 637 entrate; senza copertura +0,6%.

## Accanto (non decide)

| conto | 2025 | 2026 | composto | discesa | entrate |
|---|---|---|---|---|---|
| C | +30,9% | +58,1% | +106,9% | -23,9% | 637 |
| fisso_100 | +28,9% | +39,8% | +80,1% | -17,1% | 637 |
| copertura_senza_passo | +30,3% | +61,9% | +110,9% | -24,3% | 637 |
| severa | +28,6% | -1,2% | +27,1% | -40,7% | 595 |
| tolti_dopo_5_s | +38,5% | +77,3% | +145,5% | -23,9% | 651 |
| tolti_dopo_60_s | +68,1% | +128,7% | +284,4% | -24,1% | 730 |

tolti_dopo_5_s: momento peggiore -56,3% dal massimo e -54,1% dalla mezzanotte (2025-10-10); posizioni aperte insieme al massimo 14. La liquidazione non è calcolata: il conto vero potrebbe essere chiuso dalla borsa.

tolti_dopo_60_s: momento peggiore -133,7% dal massimo e -135,3% dalla mezzanotte (2025-10-10); posizioni aperte insieme al massimo 38. La liquidazione non è calcolata: il conto vero potrebbe essere chiuso dalla borsa.

## Momento peggiore scambi

| giorno | dalla mezzanotte | dal massimo | posizioni | monete senza un prezzo (minuti) |
|---|---|---|---|---|
| 2025-10-10 | -54,7% | -56,8% | 11 | 0 (0) |
| 2026-04-19 | -3,4% | -24,6% | 2 | 0 (0) |
| 2026-04-11 | -1,4% | -24,5% | 2 | 0 (0) |
| 2026-04-10 | -2,3% | -24,0% | 2 | 0 (0) |
| 2026-04-12 | -0,0% | -23,9% | 1 | 0 (0) |
| 2026-04-20 | -0,6% | -23,7% | 1 | 0 (0) |
| 2026-04-08 | -1,2% | -23,3% | 3 | 0 (0) |
| 2026-06-03 | -3,3% | -23,0% | 4 | 0 (0) |
| 2026-12-01 | -5,6% | -23,0% | 6 | 0 (0) |
| 2026-12-04 | -9,5% | -21,1% | 12 | 0 (0) |
| 2026-12-03 | -7,4% | -20,3% | 4 | 0 (0) |
| 2026-03-31 | -7,6% | -18,7% | 2 | 0 (0) |
| 2025-02-03 | -17,1% | -18,2% | 10 | 0 (0) |
| 2026-06-19 | -8,4% | -16,4% | 4 | 0 (0) |
| 2026-09-09 | -13,9% | -14,5% | 11 | 0 (0) |
| 2026-08-22 | -12,0% | -14,2% | 12 | 0 (0) |
| 2026-01-19 | -9,6% | -11,8% | 10 | 0 (0) |
| 2025-11-07 | -7,5% | -8,5% | 3 | 0 (0) |

## Momento peggiore prezzo di riferimento

| giorno | dalla mezzanotte | dal massimo | posizioni | monete senza un prezzo (minuti) |
|---|---|---|---|---|
| 2025-10-10 | -52,2% | -54,4% | 11 | 0 (0) |
| 2026-04-19 | -3,3% | -24,5% | 2 | 0 (0) |
| 2026-04-11 | -1,2% | -24,3% | 2 | 0 (0) |
| 2026-04-12 | -0,0% | -23,9% | 1 | 0 (0) |
| 2026-04-10 | -1,9% | -23,7% | 2 | 0 (0) |
| 2026-04-20 | -0,5% | -23,7% | 1 | 0 (0) |
| 2026-04-08 | -1,2% | -23,3% | 3 | 0 (0) |
| 2026-12-01 | -5,5% | -23,0% | 6 | 0 (0) |
| 2026-06-03 | -3,2% | -23,0% | 4 | 0 (0) |
| 2026-12-03 | -7,3% | -20,2% | 4 | 0 (0) |
| 2026-12-04 | -8,0% | -19,8% | 12 | 0 (0) |
| 2026-03-31 | -7,6% | -18,7% | 2 | 0 (0) |
| 2026-06-19 | -8,3% | -16,4% | 4 | 0 (0) |
| 2025-02-03 | -14,9% | -16,1% | 10 | 0 (0) |
| 2026-09-09 | -12,2% | -12,8% | 11 | 0 (0) |
| 2026-08-22 | -8,8% | -11,0% | 12 | 0 (0) |
| 2026-01-19 | -6,9% | -9,2% | 10 | 0 (0) |
| 2025-11-07 | -7,5% | -8,5% | 3 | 0 (0) |

## Mese per mese

| mese | netto | mancanti fra le 50 | monete |
|---|---|---|---|
| 2025-01 | +0,1% | 0 | 50 |
| 2025-02 | +17,2% | 0 | 50 |
| 2025-03 | -1,8% | 0 | 50 |
| 2025-04 | +4,5% | 0 | 50 |
| 2025-05 | +1,2% | 1 | 50 |
| 2025-06 | +2,1% | 0 | 50 |
| 2025-07 | +0,8% | 0 | 50 |
| 2025-08 | +3,1% | 0 | 50 |
| 2025-09 | +13,6% | 0 | 50 |
| 2025-10 | -8,3% | 0 | 50 |
| 2025-11 | +4,1% | 0 | 50 |
| 2025-12 | -6,5% | 0 | 50 |
| 2026-01 | +13,4% | 0 | 50 |
| 2026-02 | +6,7% | 0 | 50 |
| 2026-03 | -15,2% | 0 | 50 |
| 2026-04 | -3,2% | 0 | 50 |
| 2026-05 | +8,7% | 0 | 50 |
| 2026-06 | +3,3% | 0 | 50 |
| 2026-07 | -2,0% | 0 | 50 |
| 2026-08 | +21,2% | 0 | 50 |
| 2026-09 | +20,2% | 0 | 50 |
| 2026-10 | +4,9% | 0 | 50 |
| 2026-11 | -14,3% | 0 | 50 |
| 2026-12 | +10,5% | 0 | 50 |

## Dieci giorni che pesano di più

* 2025-02-03: +12,9%
* 2025-10-10: -12,4%
* 2026-06-19: -8,2%
* 2025-09-22: +7,8%
* 2026-03-31: -7,5%
* 2026-07-02: -7,2%
* 2026-11-09: -7,1%
* 2025-11-21: +6,8%
* 2025-11-07: -6,3%
* 2025-07-11: -6,1%

## Dieci monete che pesano di più (somma sul conto)

* BULLAUSDT: -13,2%
* BTWUSDT: +12,1%
* RIVERUSDT: +11,4%
* ALPINEUSDT: -8,8%
* BRUSDT: +7,1%
* ESPORTSUSDT: +6,2%
* FUNUSDT: +6,1%
* AINUSDT: -6,0%
* JCTUSDT: -6,0%
* EVAAUSDT: +5,9%

## Dieci casi peggiori

* BULLAUSDT 2026-12-04: -91,1% sulla posizione (tempo)
* SIRENUSDT 2026-03-31: -83,1% sulla posizione (tempo)
* ALPINEUSDT 2025-10-01: -71,5% sulla posizione (tempo)
* BTRUSDT 2026-09-01: -68,3% sulla posizione (tempo)
* VELVETUSDT 2026-07-02: -66,5% sulla posizione (tempo)
* BANANAS31USDT 2025-07-11: -58,9% sulla posizione (tempo)
* AIAUSDT_prima_del_2026-01-20 2025-11-07: -57,7% sulla posizione (tempo)
* AINUSDT 2026-11-05: -56,5% sulla posizione (tempo)
* SKYAIUSDT 2026-06-27: -52,0% sulla posizione (tempo)
* PIPPINUSDT 2026-04-03: -50,7% sulla posizione (tempo)
