# Prova 123: fondi a leva su più classi con la tendenza di ogni gamba (2016-2024, 2.264 giorni, non committato)
**Cosa può sbagliare:** (1) quadratura di V1 contro il riferimento a chiusura: +1,68 punti l'anno (regola: 0,5), contro quello all'apertura -0,01 (la differenza è l'ora del ribilancio, la notte vale molto sui fondi); (2) tassa SEC e lettura della serie 34 (AMBIGUITA.md) scelte da me; (3) il criterio passa solo V6 e di poco; (4) fondi a leva = discese vere (V1 -71%); (5) primo registro cancellato per errore mio nel riferimento, rifatto uguale (vedi sotto).
| Variante | Annuo conto | Discesa | Sharpe oltre contanti | t robusto | Anni non positivi | Criterio | Esame | Costi l'anno |
|---|---|---|---|---|---|---|---|---|
| V1 UPRO55+TMF45 | +15,4% | -70,6% | 0,55 | 1,62 | 2018, 2022 | no (discesa) | no | 0,01% |
| V2 tendenza SPY e TLT | +13,1% | -45,5% | 0,58 | 2,00 | 2018, 2022, 2023 | no | no | 0,16% |
| V3 con regola 34 | +13,2% | -44,7% | 0,60 | 2,09 | 2018, 2022, 2023 | no | no | 0,29% |
| V4 TQQQ e TMF | +20,4% | -40,8% | 0,73 | 2,45 | 2018, 2022 | no (discesa) | no | 0,17% |
| V5 tre classi | +11,7% | -36,8% | 0,59 | 2,01 | 2018, 2022, 2023 | no | no | 0,27% |
| V6 solo UPRO con tendenza | **+15,8%** | **-30,3%** | 0,74 | 2,30 | 2018, 2022 | **sì** | no (t, anni, prob. 0,50) | 0,06% |
| SPY (stessi giorni) | +14,4% | -33,7% | 0,73 | 2,48 | 2018, 2022 | | | |
Accanto: HFEA 40/60 +8,0% / -75,3%; UPRO tenuto +27,4% / -76,8%; TMF tenuto -14,3% / -91,9%; QQQ tenuto +19,3% / -35,1% (con il senno di poi).
**Controllo contro la fortuna** (200 spostamenti, seme 123, misura annuo): nessuna gamba sopra il 95° percentile (V6 UPRO: 35° percentile, Sharpe 83°; V5 oro: 7°). La tendenza non si distingue dalla sorte. V2-V1: -2,3 punti l'anno, discesa +25 punti, Sharpe +0,04; V6-V2: +2,7 punti, discesa +15, Sharpe +0,15 (la gamba dei titoli di Stato non aiuta, 2022 e 2023 negativi in V2). Il 2022 resta negativo in tutte (V6 -20,6%, SPY -19,8%).
**Periodo chiuso** (aperto una volta, solo V6, `CHIUSO_2025_2026.md`): annuo +5,7%, discesa -16,9%, Sharpe 0,18, 2025 +13,4%, 2026 -1,7%; SPY +11,1% / -18,8% / 0,46: non batte lo SPY.
Varianti: 6 più 5 accanto, tutte registrate in `varianti.csv` (11 righe, nessun errore). Il primo giro registrato (12 righe, stesse variabili) l'ho cancellato io per rifare il riferimento di quadratura, che aveva un errore mio (33%): le sei varianti sono identiche; il registro ora è del secondo giro. Non giudico la credibilità: spetta al revisore.
File: `prova.py`, `verifiche_prova123.py` (9 controlli ok), `AMBIGUITA.md`, `CHIUSO_2025_2026.md`, `risultati/` (riepilogo, serie giornaliere, controllo_fortuna.csv, controlli.json).
