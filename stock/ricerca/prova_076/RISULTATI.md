# Prova 76, risultati (16 dicembre 2026; rapporto intero in `risultati/RAPPORTO.md`)
**Esito: non promettente.** Nessuna delle 5 varianti passa l'esame (giudizio 2019-2024, 1.510 giorni, oltre i contanti, sconto ufficiale N = 6).
Controllo contro lo sguardo avanti (23 test, `test_prova076_regole.py`) passato prima di ogni numero; la copia con sguardo avanti viene vista.
| Variante | Sharpe | Annuo oltre | Discesa | t robusto | p N=6 | Anni non positivi |
|---|---|---|---|---|---|---|
| V1 rischio uguale | -0,43 | -0,4% | -4% | -1,09 | 0,01 | 2020-2023 |
| **V2 le 10 migliori** | **0,92** | **+1,4%** | -5% | 2,40 | 0,74 | 2021, 2022 |
| V3 minima varianza | -8,16 | -0,8% | -4% | -23,6 | 0,00 | tutti |
| V4 per regime | -0,96 | -0,9% | -6% | -2,39 | 0,00 | 2020-2024 |
| V5 volatilità 10% | -2,11 | -4,2% | -23% | -5,17 | 0,00 | tutti |
| V6 controllo | -2,34 | -2,2% | -13% | -6,04 | 0,00 | tutti |
| V1b (accanto) | 0,62 | +2,6% | -7% | 1,79 | 0,50 | 2022 |
SPY: Sharpe 0,77, +14,3% oltre i contanti, discesa -34%; V2 batte lo SPY per Sharpe e discesa (probabilità 0,63) e batte V6 (1,00); non passa per anni negativi, t sotto 3 e sconto 0,74.
Soglia dello Sharpe annuo con lo sconto: 0,62 (N=6), 1,66 (N=2.084). V2 accanto: N=2.084 0,05; N=72 0,29; N=6 con V delle sole 6 varianti 0,22.
Il guadagno di V2 viene da due prove: 66 (comprate per contanti) e 67 (cambi dell'S&P 500), +5,4 punti ciascuna in sei anni; le griglie 19 e 20 pesano 28% e perdono. Serie medie in portafoglio: V1 619, V2 10, V3 1.354, V4 681, V6 1.910.
Marzo 2020: V2 -1,0% (SPY -12,5%). 2022: V2 -2,9% oltre i contanti (SPY -19,8%). Anni V2 (oltre): 2,4 / 0,6 / -0,6 / -2,9 / 3,7 / 5,6.
Vicine di V2: costo 0% Sharpe 1,14 (t 3,03); costo 0,20% 0,68; finestra 24 mesi 0,26; 60 mesi 0,94; universo ridotto 0,46. Estesa 2003-2024: V1b 0,56, V2 0,47, SPY 0,59.
Anomalie: contraddizione fra «700 giorni» e «circa 613 serie» (chiusa in `VERIFICA.md`); leva di V5 letta alla lettera sovra-addebita i contanti (lettura sul conto accanto: -0,92); serie E non equivalenti per capitale.
Registro: `risultati/varianti.csv` (48 righe, nessuna fallita). Nessuna lettura del periodo chiuso. Il verdetto di credibilità non spetta a me.
