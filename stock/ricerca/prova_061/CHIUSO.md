# Prova 61: periodo chiuso (aperto il 16 dicembre 2026)

Apertura segnata in `stock/ricerca/aperture.json` (16/12/2026, prima di leggere qualunque dato dal 2025), criteri in `APERTURA.md` (commit 79971f5). Solo **61-V1** (252 giorni) e **61-V2** (126 giorni). Stesso codice di `prova.py`, importato e non modificato; `chiuso.py` lo chiama con i dati più lunghi. Periodo: dal 2 gennaio 2025 all'11 dicembre 2026 (ultima chiusura disponibile), 488 giorni di borsa. Nessun ritocco dopo l'apertura. L'«insieme» è come nella prova: SPY al 100% più la gamba netta (TLT, GLD, DBC, UUP, lunga o corta).

## Esito: 61-V1 non passa (criterio 4 falso); 61-V2 passa tutti e quattro

| Criterio | 61-V1 (252 giorni) | 61-V2 (126 giorni) |
|---|---|---|
| 1. Rendimento netto positivo | **VERO**: +23,0% | **VERO**: +26,7% |
| 2. Sharpe oltre i contanti almeno metà del 2016-2024 | **VERO**: 0,42 contro soglia 0,27 (2016-2024: 0,54) | **VERO**: 0,51 contro soglia 0,40 (2016-2024: 0,81) |
| 3. Discesa non oltre 1,5 volte quella del 2016-2024 | **VERO**: -24,5% contro limite -41,1% (2016-2024: -27,4%) | **VERO**: -23,6% contro limite -35,7% (2016-2024: -23,8%) |
| 4. Sharpe oltre i contanti più alto dello SPY | **FALSO**: 0,42 contro 0,46 | **VERO**: 0,51 contro 0,46 |

## Numeri accanto (senza giudicare)
* Rendimento dell'insieme 2025: V1 +13,2%, V2 +13,6%, SPY +17,7%. 2026 a oggi (fino all'11/12): V1 +8,7%, V2 +11,6%, SPY +4,2%. Totale: V1 +23,0%, V2 +26,7%, SPY +22,7%.
* Solo la gamba netta: V1 +0,7% in tutto (2025 -3,4%, 2026 +4,3%), V2 +3,5% (2025 -3,1%, 2026 +6,8%); gamba lorda +11,4% e +13,6%; costo medio della gamba circa 5,2% e 4,8% l'anno.
* Aprile 2025: insieme V1 -4,8%, V2 -4,1%, SPY -0,9% (gamba netta: V1 -3,5%, V2 -2,9%).
* Discesa peggiore: V1 -24,5% e V2 -23,6%, dal picco del 19/02/2025 al fondo del 08/04/2025. SPY: -18,8% nelle stesse date.
* Sharpe senza togliere i contanti (solo informativo): V1 0,61 (2016-2024: 0,64), V2 0,70 (0,91).
* Discesa della serie oltre i contanti (informativo): V1 -25,0% (2016-2024: -28,7%), V2 -24,1% (-23,8%). Stesso esito del criterio 3.
* Vantaggio di V2 su SPY: Sharpe 0,51 contro 0,46 (differenza piccola, su 488 giorni; non c'è una probabilità calcolata, perché le regole dell'apertura non la chiedono).

## Come è stato fatto
* Dati nuovi (scaricati il 16/12/2026, ignorati da git): `stock/ricerca/dati/p6c_yahoo_{SPY,TLT,GLD,DBC,UUP}.csv` (Yahoo via yfinance, dal 2007 all'11/12/2026), `p6c_fred_DFF.csv` e `p6c_fred_DTB3.csv` (FRED con `curl` su fredgraph.csv, perché `requests` veniva rifiutato dal proxy; tagliati all'11/12/2026). Nessun file di dati esistente, di regole o di contanti modificato.
* Controllo dei dati nuovi contro i vecchi sul 2016-2024: stessi giorni, stessi prezzi grezzi, rendimenti corretti diversi al massimo di 3e-06 (ricorrezione dei dividendi di Yahoo), tassi identici; l'insieme delle due varianti sul 2016-2024 con dati nuovi differisce dall'ufficiale al massimo di 1e-06 al giorno.
* Contanti: `stock/ricerca/contanti.py` non legge dopo il 2024. Si è usata la sua stessa funzione `contanti_giornalieri` (non modificata) sostituendo in memoria la lettura con la serie DTB3 fino all'11/12/2026 (controllata uguale all'ufficiale sul 2016-2024). Sharpe oltre i contanti con `prova_001/esame.py` (`contanti=`) sull'insieme e sullo SPY (chiusura-chiusura, come nella prova); riferimento 2016-2024 ricalcolato allo stesso modo (2016-01-04 / 2024-12-31, 2264 giorni).
* I segnali di fine mese e la banda del 10% sono calcolati sull'intera storia dal 2007 e portati dal 2024 al 2025, poi si taglia dal 2 gennaio 2025.

## Letture che ho dovuto scegliere
1. Discesa del criterio 3: misurata sul rendimento netto vero dell'insieme (capitale che parte da 1, stessa regola per 2016-2024 e periodo chiuso); la discesa della serie oltre i contanti si scrive accanto e dà lo stesso esito.
2. «Rendimento netto positivo» = rendimento composto dell'insieme (SPY più gamba netta), non della sola gamba (che si scrive accanto: +0,7% e +3,5%).
3. Il criterio 4 è il solo confronto di Sharpe oltre i contanti (come scritto in APERTURA.md), senza la probabilità di 0,80 dell'esame di sviluppo.

File: `risultati/chiuso_risultati.json` (tutti i numeri, con gli ordini di fine mese 2025-2026), `risultati/chiuso_criteri.csv`, `risultati/chiuso_V1.csv`, `risultati/chiuso_V2.csv` (giornalieri), `chiuso.py`, `test_prova061_chiuso.py`.
