# La misura dei fatti gravi (idea 158)

Regole: `research/notizie/FATTI_GRAVI.md`, punti 6-8. Script: `research/notizie/fatti_gravi_misura.py`. Generato il 2027-01-02T04:30:53+00:00 UTC. Prezzi mark a un'ora da data.binance.vision (file giornalieri, impronte in `misura.json`).

**Esito: NON SERVE.** Casi segnati 61, contati (senza i ripetuti nei 7 giorni) 57, con i 7 giorni completi 50. Media netta a 7 giorni +2.66%, t sui casi 1.00, t con i giorni insieme 1.05 (27 giorni), direzione giusta 31/50 (+62%), soglia del t di oggi 2.00 (da 15 casi; a 40 casi 2). Prima dei 40 casi non si dice mai «non serve».

## Per orizzonte (casi contati, rendimento netto: segno girato per «giù», meno il Bitcoin, spese tolte)

| orizzonte | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta |
|---|---|---|---|---|---|---|
| 1 giorni | 56 | -0.03% | -0.02 | 31 | -0.03 | 26/56 (+46%) |
| 3 giorni | 54 | +1.28% | 0.66 | 29 | 0.35 | 31/54 (+57%) |
| 7 giorni | 50 | +2.66% | 1.00 | 27 | 1.05 | 31/50 (+62%) |

## A 7 giorni, per gruppo

| gruppo | casi | media netta | t | direzione giusta |
|---|---|---|---|---|
| forza 2 | 5 | +3.28% | 0.27 | 3/5 (+60%) |
| forza 1 | 45 | +2.59% | 0.96 | 28/45 (+62%) |
| notizia di meno di 6 ore | 4 | +1.11% | 0.20 | 3/4 (+75%) |
| notizia di più di 12 ore | 29 | +3.56% | 0.87 | 20/29 (+69%) |
| solo su | 25 | -5.90% | -2.48 | 10/25 (+40%) |
| solo giù | 25 | +11.21% | 2.72 | 21/25 (+84%) |
| senza VVV del 26 novembre | 49 | +2.99% | 1.11 | 31/49 (+63%) |
| solo i casi aggiunti da una correzione | 4 | -8.44% | -0.96 | 2/4 (+50%) |

## Ogni caso

Rendimenti netti. «Partenza» = prima ora intera dopo il commit. «n/c» = orizzonte non finito (mancano i giorni nell'archivio). «ripetuto» = già segnata nei 7 giorni prima nella stessa direzione: non si conta.

| giorno | moneta | dir. | forza | ore | partenza (UTC) | commit | 1 giorno | 3 giorni | 7 giorni | nota |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-23 | ACEUSDT | giù | 2 | 8 | 11-23 05:00 | baf335f | -14.69% | -5.93% | -17.11% |  |
| 2026-11-23 | APTUSDT | su | 1 | 5 | 11-23 05:00 | baf335f | +1.44% | -0.47% | +0.09% |  |
| 2026-11-23 | CYBERUSDT | giù | 1 | 21 | 11-23 05:00 | baf335f | -7.04% | -4.57% | +4.90% |  |
| 2026-11-24 | MONUSDT | giù | 1 | 9 | 11-24 05:00 | 1377db3 | +21.70% | +20.77% | +29.42% |  |
| 2026-11-24 | SKYUSDT | giù | 2 | 17 | 11-24 05:00 | 1377db3 | -8.04% | -20.58% | -32.21% |  |
| 2026-11-25 | AAVEUSDT | su | 1 | 13 | 11-25 05:00 | be1600b | -0.96% | -0.71% | +2.33% |  |
| 2026-11-25 | LINKUSDT | su | 1 | 13 | 11-25 05:00 | be1600b | +2.09% | +3.58% | +0.50% |  |
| 2026-11-25 | UNIUSDT | su | 1 | 13 | 11-25 05:00 | be1600b | +0.31% | +1.00% | +3.16% |  |
| 2026-11-26 | HYPEUSDT | su | 1 | 15 | 11-26 05:00 | 8a96915 | +5.81% | +3.16% | +6.79% | aggiunto da una correzione |
| 2026-11-26 | VVVUSDT | su | 1 | 7 | 11-26 05:00 | 8a96915 | -2.29% | -2.86% | -13.64% | aggiunto da una correzione |
| 2026-11-27 | FLUIDUSDT | giù | 1 | 7 | 11-27 05:00 | 7055e11 | +0.68% | -0.38% | -1.54% |  |
| 2026-11-27 | XMRUSDT | giù | 1 | 14 | 11-27 05:00 | 7055e11 | +7.90% | +9.65% | +8.65% |  |
| 2026-11-28 | BABYUSDT | giù | 1 | 6 | 11-28 05:00 | e9b9e84 | -1.97% | +14.62% | +8.94% |  |
| 2026-11-28 | KGENUSDT | su | 1 | 22 | 11-28 05:00 | e9b9e84 | -0.83% | +1.38% | -1.10% |  |
| 2026-11-29 | WLFIUSDT | giù | 2 | 23 | 11-29 05:00 | 17e1ffa | +23.31% | +18.74% | +32.48% |  |
| 2026-12-01 | ZROUSDT | su | 1 | 22 | 12-01 05:00 | ccc761e | -3.86% | -8.49% | -21.53% |  |
| 2026-12-02 | ZECUSDT | su | 1 | 12 | 12-02 05:00 | 6dab4bf | -3.35% | +28.92% | +14.03% |  |
| 2026-12-03 | APEUSDT | giù | 1 | 10 | 12-03 05:00 | c627c44 | -4.81% | +9.68% | +0.86% |  |
| 2026-12-04 | BTCUSDT | giù | 1 | 22 | 12-04 05:00 | 3a3129d | +13.64% | +7.94% | +9.52% |  |
| 2026-12-05 | HYPEUSDT | su | 1 | 7 | 12-05 05:00 | fc02913 | +2.84% | -7.14% | -6.86% |  |
| 2026-12-05 | NEARUSDT | su | 1 | 8 | 12-05 05:00 | fc02913 | +1.80% | -1.88% | -15.49% |  |
| 2026-12-06 | ARKMUSDT | giù | 1 | 17 | 12-06 05:00 | d8da48b | +2.63% | +6.46% | +4.11% |  |
| 2026-12-06 | BNBUSDT | su | 1 | 7 | 12-06 05:00 | d8da48b | -2.70% | -6.58% | -5.65% |  |
| 2026-12-07 | ESPUSDT | su | 1 | 19 | 12-07 05:00 | 10dd05c | -6.85% | -15.26% | -15.48% |  |
| 2026-12-07 | LINKUSDT | su | 1 | 13 | 12-07 05:00 | 10dd05c | -2.77% | -5.89% | -4.86% |  |
| 2026-12-07 | ZROUSDT | su | 1 | 0 | 12-07 05:00 | 10dd05c | -6.84% | -4.29% | -6.93% | ripetuto (già il 2026-12-01): non conta |
| 2026-12-08 | APEUSDT | giù | 1 | 15 | 12-08 05:00 | 77f1e15 | -0.82% | -19.86% | -14.28% | ripetuto (già il 2026-12-03): non conta; aggiunto da una correzione |
| 2026-12-08 | HYPEUSDT | su | 1 | 17 | 12-08 05:00 | 77f1e15 | -0.78% | +1.28% | +7.17% | ripetuto (già il 2026-12-05): non conta; aggiunto da una correzione |
| 2026-12-08 | IOTAUSDT | giù | 1 | 16 | 12-08 05:00 | 77f1e15 | -0.91% | +1.76% | +4.16% | aggiunto da una correzione |
| 2026-12-08 | NEARUSDT | su | 1 | 17 | 12-08 05:00 | 77f1e15 | -4.32% | -10.21% | -16.38% | ripetuto (già il 2026-12-05): non conta; aggiunto da una correzione |
| 2026-12-08 | STRKUSDT | su | 1 | 20 | 12-08 05:00 | 77f1e15 | -26.56% | -27.19% | -31.09% | aggiunto da una correzione |
| 2026-12-12 | ATOMUSDT | su | 1 | 12.4 | 12-12 05:00 | 7c66393 | -0.90% | -0.23% | +0.40% |  |
| 2026-12-13 | BABYUSDT | giù | 1 | 9.4 | 12-13 05:00 | f12c300 | +0.96% | +6.45% | +3.46% |  |
| 2026-12-13 | CFXUSDT | giù | 1 | 2.9 | 12-13 05:00 | f12c300 | -6.59% | -20.22% | -12.24% |  |
| 2026-12-14 | BTWUSDT | giù | 1 | 22.9 | 12-14 05:00 | 5e6fa2f | -2.81% | +8.01% | +52.65% |  |
| 2026-12-15 | 1000000MOGUSDT | giù | 1 | 22 | 12-15 05:00 | 228acb0 | +5.81% | -1.91% | +13.15% |  |
| 2026-12-15 | BNBUSDT | su | 1 | 1.2 | 12-15 05:00 | 228acb0 | +0.59% | +0.92% | +1.44% |  |
| 2026-12-15 | ZECUSDT | su | 1 | 13.5 | 12-15 05:00 | 228acb0 | -1.71% | +2.43% | -5.51% |  |
| 2026-12-16 | LINKUSDT | su | 1 | 14.9 | 12-16 05:00 | 724bc2a | +3.23% | +8.95% | +4.23% |  |
| 2026-12-17 | INITUSDT | giù | 2 | 13.7 | 12-17 05:00 | 23b98cb | -27.15% | -45.65% | +19.52% |  |
| 2026-12-18 | 2ZUSDT | su | 1 | 12.5 | 12-18 05:00 | c95518b | -1.72% | -5.42% | -10.04% |  |
| 2026-12-18 | EIGENUSDT | su | 1 | 11.5 | 12-18 05:00 | c95518b | -0.42% | +3.90% | -14.31% |  |
| 2026-12-18 | TAOUSDT | su | 1 | 10.7 | 12-18 05:00 | c95518b | +1.98% | +3.92% | -5.40% |  |
| 2026-12-19 | CCUSDT | su | 1 | 13.3 | 12-19 05:00 | 7e47c6f | -1.12% | +6.62% | +9.19% |  |
| 2026-12-19 | GALAUSDT | giù | 2 | 9.1 | 12-19 05:00 | 7e47c6f | -2.48% | +9.89% | +13.71% |  |
| 2026-12-19 | INJUSDT | su | 1 | 7 | 12-19 05:00 | 7e47c6f | +0.43% | +1.65% | -2.08% |  |
| 2026-12-20 | EVAAUSDT | giù | 1 | 6.6 | 12-20 05:00 | 4d377d5 | +5.47% | +10.61% | +10.68% |  |
| 2026-12-20 | XTZUSDT | giù | 1 | 20.2 | 12-20 05:00 | 4d377d5 | -3.93% | +4.40% | +7.27% |  |
| 2026-12-21 | METISUSDT | giù | 1 | 17.8 | 12-21 05:00 | 58a74ed | +2.39% | -1.12% | +6.82% |  |
| 2026-12-21 | ONDOUSDT | giù | 1 | 6.6 | 12-21 05:00 | 58a74ed | +17.95% | +16.32% | +26.12% |  |
| 2026-12-21 | TACUSDT | giù | 1 | 0.8 | 12-21 05:00 | 58a74ed | +4.48% | +16.97% | +15.14% |  |
| 2026-12-22 | BTWUSDT | giù | 1 | 18 | 12-22 05:00 | 1af6b94 | +25.37% | +47.17% | +70.75% |  |
| 2026-12-22 | XVSUSDT | giù | 1 | 18.6 | 12-22 05:00 | 1af6b94 | -0.69% | -1.98% | +1.07% |  |
| 2026-12-24 | DIAUSDT | su | 1 | 20.4 | 12-24 05:00 | 8a735f5 | -23.04% | -32.93% | -36.54% |  |
| 2026-12-25 | INITUSDT | giù | 1 | 19.6 | 12-25 05:00 | 6515cb5 | -12.52% | -10.55% | n/c |  |
| 2026-12-25 | MANTRAUSDT | giù | 1 | 22.7 | 12-25 05:00 | 6515cb5 | -0.03% | +3.62% | n/c |  |
| 2026-12-25 | RVNUSDT | giù | 1 | 22.7 | 12-25 05:00 | 6515cb5 | -3.03% | +9.72% | n/c |  |
| 2026-12-27 | MANTAUSDT | giù | 1 | 21.1 | 12-27 05:00 | 8478ab5 | +6.98% | +8.01% | n/c |  |
| 2026-12-29 | 1000XECUSDT | giù | 1 | 16.1 | 12-29 05:00 | 579f4d0 | -3.08% | n/c | n/c |  |
| 2026-12-30 | SKYAIUSDT | giù | 1 | 14 | 12-30 05:00 | e55dee6 | +17.47% | n/c | n/c |  |
| 2026-12-31 | TAOUSDT | giù | 1 | 22.6 | 12-31 05:00 | ef0c63c | n/c | n/c | n/c |  |

## Come ho letto le regole (scelte da controllare)

* L'ora del commit viene dalla storia vera del repository (`gh api`, cartella di scambio dei dati `research/data/notizie_mark/commit_orari.json`): la copia locale di git è troncata al 7 dicembre e dice per tutti i fogli vecchi «7 dicembre 05:22», che metterebbe la partenza dopo i prezzi. Per un caso aggiunto da una correzione conta il primo commit che lo contiene (11-26: HYPE e VVV alle 04:24:46).
* Partenza: la prima ora intera strettamente dopo il commit; l'apertura della candela a quell'ora. Fine: apertura della candela a partenza + 1, 3, 7 giorni. Rendimento semplice, moneta meno Bitcoin (per il Bitcoin niente da togliere). Segno girato per «giù», poi si tolgono le spese una volta (0,12% BTC, ETH, SOL; 0,14% le altre).
* «Direzione giusta» = rendimento con il segno e senza le spese (ma già meno il Bitcoin) maggiore di zero.
* Regola dei 7 giorni: un «sì» non conta se la stessa moneta aveva un «sì» nella stessa direzione da 1 a 7 giorni prima (anche se quello non contava).
* VVV del 26 novembre conta (terza correzione del foglio); sopra c'è anche la riga «senza VVV».
* La soglia del t prima dei 40 casi vale solo da 15 casi con i 7 giorni completi; sotto i 15 casi si scrive per confronto ma l'esito è «in corso».
* Funding non incluso (limite scritto dalla regola 6). Date senza foglio (9 e 10 dicembre): mattine saltate, non recuperate.
* Un orizzonte è completo solo se esistono nell'archivio il file del giorno di partenza e quello del giorno di arrivo.
