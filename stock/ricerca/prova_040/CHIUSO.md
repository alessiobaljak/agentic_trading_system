# Prova 40: periodo chiuso, variante X2 (TLT), costo 0,05% (13 dicembre 2026)

Eseguito come scritto in `APERTURA.md` (commit 9942578). Codice: `chiuso.py` (importa `prova.py` e `prova_036/prova.py` senza modificarli). Risultati: `risultati/chiuso_risultati.json`, `risultati/chiuso_giornaliero.csv`. Una sola variante, un solo calcolo, nessun ritocco.

## Esito dei quattro criteri: NON PASSA (2 su 4)
| # | criterio | esito | numeri |
|---|---|---|---|
| 1 | rendimento netto positivo | SI | +11,0% in totale (2 gennaio 2025 – 11 dicembre 2026, 488 giorni) |
| 2 | Sharpe almeno la metà dello sviluppo | NO | chiuso 0,419; metà dello sviluppo (0,953/2) = 0,477 |
| 3 | discesa massima entro 1,5 volte lo sviluppo | SI | chiuso −19,6%; limite 1,5 × −27,2% = −40,8% |
| 4 | Sharpe più alto dello SPY | NO | X2 0,419; SPY 0,685 |

Con lo Sharpe di riferimento 0,98 del revisore il criterio 2 darebbe comunque NO (soglia 0,49).

## Numeri
| | sviluppo 2008-01-02 – 2024-12-31 | chiuso 2025-01-02 – 2026-12-11 |
|---|---|---|
| giorni | 4279 | 488 |
| Sharpe netto (X2) | 0,953 (senza costi 1,042) | 0,419 (senza costi 0,498) |
| annuo composto | 14,8% | 5,6% |
| rendimento totale | +946,5% | +11,0% |
| discesa massima | −27,2% | −19,6% |
| t robusto | 4,37 | 0,76 |
| beta sullo SPY | 0,54 | 0,83 |
| costo medio | 0,55 punti base al giorno | 0,49 punti base al giorno |
| SPY: Sharpe / annuo / rendimento totale / discesa | 0,604 / 10,6% / +453,3% / −51,9% | 0,685 / 11,1% / +22,7% / −18,8% |

Rendimento per anno (netto, composto): 2025 **+6,0%**, 2026 (fino all'11 dicembre) **+4,7%**. Per riferimento, nello sviluppo l'unico anno negativo è il 2022 (−10,5%).

## Giorni fuori dallo SPY (peso SPY sotto 1)
Chiuso: 155 giorni su 488 (31,8%), di cui 18 con peso zero (tutto in TLT); peso medio dello SPY 85,5%. Sviluppo: 1394 su 4279, di cui 160 a peso zero; peso medio 85,0%.

## Le peggiori giornate del periodo chiuso (netto di X2; rendimento SPY; peso SPY)
| giorno | X2 | SPY | peso SPY |
|---|---|---|---|
| 2025-04-04 | −5,88% | −5,85% | 1,00 |
| 2025-04-03 | −4,93% | −4,93% | 1,00 |
| 2026-11-05 | −4,42% | −4,41% | 1,00 |
| 2025-04-10 | −4,38% | −4,38% | 0,94 |
| 2025-10-10 | −2,70% | −2,70% | 1,00 |
| 2025-03-10 | −2,66% | −2,66% | 1,00 |
| 2026-06-05 | −2,58% | −2,58% | 1,00 |
| 2026-01-20 | −2,04% | −2,04% | 1,00 |
In tutte le peggiori giornate il segnale era tutto sullo SPY: la parte in TLT non ha protetto.

## Dati e controllo prima del calcolo
Scaricati da Yahoo (yfinance, stesso metodo di `scarica.py` delle prove 28 e 34) in `stock/ricerca/dati/p40c_yahoo_{SPY,TLT,VIX}.csv` (ignorati da git), fino all'11 dicembre 2026 (ultima chiusura disponibile; il 13 è domenica). Cboe e Alpaca non usati: Yahoo ha dato tutto, senza buchi.
Coincidenza con i dati vecchi sui giorni in comune fino al 31 dicembre 2024: giorni solo nei vecchi 0, solo nei nuovi 0 (per il VIX 1768 giorni prima del 2000, non usati: il segnale parte dal 2008); prezzi di chiusura identici (scarto massimo 0); rendimenti con prezzo aggiustato: scarto massimo 1,9e-06 per SPY e 3,0e-06 per TLT (ricalcolo Yahoo degli aggiustamenti per i dividendi dopo il 2024); VIX identico.

## Differenze dal codice di `prova.py` (tutte dichiarate)
1. Costo per lato 0,0005 (impostato su `prova.LATO` nell'involucro); tassa SEC invariata (0,0000206 sul venduto). Il resto della funzione di costo è quello di `simula_x` (costo su entrambi i lati: SPY e TLT).
2. Dati letti dai file `p40c_*` e non dai vecchi; il segnale (media dei 17 voti, peso spostato di due giorni) è calcolato con le funzioni di `prova_036` sull'intera storia, poi si tagliano i periodi.
3. Lo Sharpe del periodo di sviluppo con questo costo risulta **0,953**, non 0,98 come indicato nel brief. Non ho verificato da cosa dipende (possibile: il revisore può avere contato i costi in altro modo, per esempio la cassa senza costo). Uso 0,953 come riferimento, perché è il calcolo con lo stesso codice; non cambia l'esito dei criteri.
4. Gli indicatori `misure` sono quelli della prova 36 (Sharpe su 252 giorni); il confronto con lo SPY è sugli stessi giorni.

## Anomalie
Nessun errore di motore o di dati. Nota: il 2022 resta il punto debole e nel periodo chiuso la variante ha reso circa la metà dello SPY con t robusto 0,76. Il periodo chiuso non si riapre per questa prova.
