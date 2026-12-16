# Prova 60: periodo chiuso (aperto il 16 dicembre 2026)

Apertura segnata in `stock/ricerca/aperture.json` (16/12/2026, prima di leggere qualunque dato dal 2025), criteri in `APERTURA.md` (commit 79971f5). Solo **60-V1** (21 giorni, obiettivo 15%, tetto 1,5) e **60-V5** (21 giorni, obiettivo 20%, tetto 2,0). Stesso codice di `prova.py`, importato e non modificato; `chiuso.py` lo chiama con i dati più lunghi. Periodo: dal 2 gennaio 2025 all'11 dicembre 2026 (ultima chiusura disponibile), 488 giorni di borsa. Nessun ritocco dopo l'apertura.

## Esito: nessuna delle due passa (criteri 2 e 4 falsi)

| Criterio | 60-V1 | 60-V5 |
|---|---|---|
| 1. Rendimento netto positivo | **VERO**: +15,2% | **VERO**: +16,1% |
| 2. Sharpe oltre i contanti almeno metà del 2016-2024 | **FALSO**: 0,29 contro soglia 0,43 (2016-2024: 0,86) | **FALSO**: 0,29 contro soglia 0,42 (2016-2024: 0,83) |
| 3. Discesa non oltre 1,5 volte quella del 2016-2024 | **VERO**: -18,6% contro limite -33,9% (2016-2024: -22,6%) | **VERO**: -24,1% contro limite -43,6% (2016-2024: -29,1%) |
| 4. Sharpe oltre i contanti più alto dello SPY | **FALSO**: 0,29 contro 0,44 | **FALSO**: 0,29 contro 0,44 |

## Numeri accanto (senza giudicare)
* Rendimento 2025: V1 +12,6%, V5 +14,5%, SPY +17,9%. Rendimento 2026 a oggi (fino all'11/12): V1 +2,3%, V5 +1,5%, SPY +3,1%. Totale: V1 +15,2%, V5 +16,1%, SPY +21,5%.
* Aprile 2025: V1 -3,2%, V5 -4,5%, SPY -0,4% (la quota scende solo dopo il crollo: V1 da 0,76 il 7 aprile a 0,47 il 10 e 0,29 dal 15 aprile).
* Discesa peggiore: V1 -18,6% e V5 -24,1%, dal picco del 20/02/2025 al fondo del 07/04/2025. SPY: -19,8% nelle stesse date.
* Quota media: V1 1,14 (350 giorni sopra 1), V5 1,51 (441 giorni sopra 1).
* Sharpe senza togliere i contanti (solo informativo): V1 0,53, V5 0,47 (2016-2024: 0,99 e 0,93).
* Discesa della serie oltre i contanti (informativo): V1 -19,0% (2016-2024: -22,6%), V5 -24,5% (-29,1%). Stesso esito del criterio 3.

## Come è stato fatto
* Dati nuovi (scaricati il 16/12/2026, ignorati da git): `stock/ricerca/dati/p6c_yahoo_SPY.csv` (Yahoo via yfinance, 2007-01-03 / 2026-12-11), `p6c_fred_DFF.csv` e `p6c_fred_DTB3.csv` (FRED, con `curl` su fredgraph.csv, perché `requests` veniva rifiutato dal proxy; DTB3 fino al 11/12/2026, DFF fino al 12/12 ma tagliato all'11). Nessun file di dati esistente e nessun file di regole o di contanti modificato.
* Controllo dei dati nuovi contro i vecchi sul 2016-2024: stessi giorni, stessi prezzi grezzi, rendimenti corretti diversi al massimo di 1,4e-06 (ricorrezione dei dividendi di Yahoo), tassi FRED identici; il conto netto delle due varianti sul 2016-2024 con dati nuovi differisce dall'ufficiale al massimo di 1,7e-06 al giorno.
* Contanti: `stock/ricerca/contanti.py` non legge dopo il 2024. Si è usata la sua stessa funzione `contanti_giornalieri` (non modificata) sostituendo in memoria la lettura con la serie DTB3 fino all'11/12/2026; controllo (nei test) che sul 2016-2024 dia lo stesso numero della funzione ufficiale (scarto sotto 1e-12). Sharpe oltre i contanti con `prova_001/esame.py` (`contanti=`), per strategia e per SPY (SPY apertura-apertura, come nella prova); riferimento 2016-2024 ricalcolato allo stesso modo (2016-01-12 / 2024-12-31, 2258 giorni).
* Il conto del periodo chiuso è la continuazione dello stesso conto che parte dal 2016 (quota e banda del 10% si portano dal 2024), tagliato dal 2 gennaio 2025.

## Letture che ho dovuto scegliere
1. Discesa del criterio 3: misurata sul rendimento netto vero (capitale che parte da 1, stessa regola per 2016-2024 e periodo chiuso); la discesa della serie oltre i contanti si scrive accanto e dà lo stesso esito.
2. «Rendimento netto positivo» = rendimento composto del netto (con interesse sui contanti e prestito, costi dentro), non oltre i contanti.
3. Il 2016-2024 di riferimento è calcolato con i dati ufficiali di prima; i dati nuovi servono solo dal 2025.

File: `risultati/chiuso_risultati.json` (tutti i numeri), `risultati/chiuso_criteri.csv`, `risultati/chiuso_V1.csv`, `risultati/chiuso_V5.csv` (giornalieri), `chiuso.py`, `test_prova060_chiuso.py`.
