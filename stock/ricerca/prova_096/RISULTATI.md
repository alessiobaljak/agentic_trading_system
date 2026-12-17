# Prova 96: cambio di regime con modello a stati nascosti (2016-2024, 17 dicembre 2026)
**Cosa può sbagliare:** gli stati arrivano in ritardo; 2020 e 2022 sono due soli eventi; la V1 sta fuori ~60% dei giorni (poco SPY = poco rendimento); letture mie in `VERIFICA.md` (covarianze diagonali, due giorni = T0-1 e T0, «tutte» = N 95); costi 0,05% a mercato (non quelli con ordine limite).
**Esito: NON promettente** (nessuna variante passa). Modello: hmmlearn 0.3.3, probabilità filtrate (test), stima solo fino al segnale, seme 7. Codice non ancora committato. Registro: `varianti.csv` (6 righe). Serie: tipo C0.
SPY tenuto 2016-2024: Sharpe oltre i contanti 0,73, +12,19% annuo oltre i contanti (+14,41% sul conto), discesa -33,8%.

| Var. | Sharpe oltre contanti | annuo oltre | discesa | cambi | anni neg. | t rob. | prob. sconto N=10 (N=6 / N=95) | prob. batte SPY |
|---|---|---|---|---|---|---|---|---|
| V1 2 stati | 0,50 | +3,76% | -13,6% | 31 | 2018, 2022, 2023 | 1,72 | 0,50 (0,60 / 0,19) | 0,22 |
| V2 3 stati | 0,67 | +4,94% | -18,2% | 22 | 2020, 2022 | 2,29 | 0,69 (0,77 / 0,35) | 0,41 |
| V3 TLT | 0,04 | -0,57% | -47,1% | 32 | 2018, 2022, 2023 | 0,12 | 0,08 (0,13 / 0,01) | 0,01 |
| V4 soglia | **0,91** | +10,24% | -20,9% | 17 | 2022 | 2,90 | 0,88 (0,93 / 0,62) | 0,71 |
| V5 500 giorni | 0,52 | +4,13% | -13,6% | 28 | 2018, 2022, 2023 | 1,78 | 0,52 (0,62 / 0,21) | 0,24 |
| V6 a caso | mediana 0,43; 5° perc. 0,11; 95° perc. 0,91 (min -0,10, max 1,26) | | | | | | | |

* **V1 contro il controllo**: Sharpe 0,50, rango 0,576, sotto il 95° percentile (0,91): non distinguibile dal caso; prob. di battere il 95° percentile 0,11.
* **Migliore: V4 (soglia, senza modello)**: ha 2022 negativo (-19,3% composto oltre i contanti; SPY -19,8%), t robusto 2,90 sotto 3, batte lo SPY con 0,71 (sotto 0,80). Il modello statistico (V1, V2, V5) fa peggio della regola semplice: più cambi, meno rendimento.
* **Costo medio**: V1 0,21% l'anno, V2 0,08%, V3 0,46%, V4 0,11%, V5 0,19% (quota investita media: 0,40; 0,39; 1,00; 0,77; 0,41). Il guadagno è meno rischio, non più rendimento.
* **Accanto (senza giudicare)**, composto oltre i contanti 2018 / 2020 / 2022: V1 -7,3 / +5,0 / -5,4; V2 +0,8 / -9,9 / -4,1; V3 -7,7 / +23,7 / -34,6; V4 +1,1 / +8,4 / -19,3; V5 -7,3 / +5,9 / -5,4; SPY -6,4 / +17,9 / -19,8. Giorno peggiore: V1 -5,85%, V4 -4,55%. Correlazione giornaliera con la 75 (V1): V1 0,37; V2 0,73; V3 0,00; V4 0,45; V5 0,41. Cambi per anno in `risultati/risultati.json`.
* **Sensibilità**: V1 e V5 (1000 contro 500 giorni) quasi uguali (0,50 / 0,52); la V2 migliora ma ha 2020 negativo (esce tardi nel crollo e perde il rimbalzo); il TLT nello stato agitato crolla nel 2022 (-34,6%).
* **Anomalie**: nessun errore di motore o dati. La V1 sta in contanti il 60% dei giorni: lo stato «agitato» del modello a 2 stati cattura circa metà dei giorni (da guardare, non un errore).
* **Varianti non previste che propongo (non eseguite)**: soglia di probabilità 0,3 o 0,7 invece di 0,5; soglia di volatilità al 75° e 85° percentile (sarebbe cercare la cifra buona sullo stesso dato: sconsigliata).
* File: `prova.py`, `test_prova096_regole.py` (5 test passati), `risultati/` (serie giornaliere, posizioni, controllo a caso, json).
