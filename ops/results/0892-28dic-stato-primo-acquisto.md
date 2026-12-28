# 0892-28dic-stato-primo-acquisto.req

_eseguito: 2026-12-28 00:21 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 13.0s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-28 00:21 UTC_
- macchina: disco / libero 59G su 75G (usato 20%) · memoria disponibile 14643 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🔴 **offline**: nessun battito da 16 minuti)
- ultimo heartbeat: 2026-12-28 00:05 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-28 00:05 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,330.63** su $10,000 (+13.31%) · costi $125.61 · funding pagato $-1,320.39
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 61
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-28 00:11 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,582.93** su $10,000 (+5.83%) · costi $105.01 · funding pagato $-1,291.04
- posizioni: 37 long, 23 short · ultimo ribilancio 2026-12-28
- ordini limite: 3602 eseguiti su 3686 · tutto a mercato sarebbe costato $197.64 · in attesa del controllo dell'ora: 67
- pesi maggiori: ETHFIUSDT -12.9%, ASTERUSDT -12.1%, VVVUSDT -10.9%, SKYUSDT -10.7%, LITUSDT -9.5%, PROMUSDT -9.2%, ZROUSDT -9.0%, SENTUSDT -8.5%, ELSAUSDT -7.9%, AVAXUSDT +7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-28 00:16 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,080.55** su $10,000 (+10.81%) · costi $181.02 · funding pagato $-1,345.69
- posizioni: 33 long, 24 short · ultimo ribilancio 2026-12-28
- ordini limite: 3638 eseguiti su 3711 · tutto a mercato sarebbe costato $284.11 · in attesa del controllo dell'ora: 66
- pesi maggiori: ASTERUSDT -11.9%, VVVUSDT -10.6%, SKYUSDT -10.5%, PUMPUSDT -10.1%, LITUSDT -9.3%, PROMUSDT -9.0%, FARTCOINUSDT -8.8%, SENTUSDT -8.3%, ADAUSDT +8.0%, 1000SHIBUSDT +7.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-27 23:20 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,605.09** su $10,000 (+6.05%) · costi $147.13 · funding pagato $-1,289.11
- posizioni: 34 long, 27 short · ultimo ribilancio 2026-12-27
- ordini limite: 3502 eseguiti su 3578 · tutto a mercato sarebbe costato $189.11 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.4%, ASTERUSDT -9.8%, ONEUSDT -9.0%, VVVUSDT -8.8%, RAYSOLUSDT -8.5%, SKYUSDT -8.0%, AVAXUSDT +7.8%, PROMUSDT -7.8%, LITUSDT -7.5%, ZROUSDT -7.3%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $9,920.31 (-0.80%), 10 long e 8 short, ultimo cambio 2026-12-28
- G1 con la tendenza a metà: acceso, equity $9,642.75 (-3.57%), 37 long e 23 short, ultimo cambio 2026-12-28
- F5 con la tendenza: acceso, equity $9,499.40 (-5.01%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,499.69 (-5.00%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,496.63 (-5.03%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: nessuno stato scritto

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-27 23:32 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-27 23:15 UTC)
- equity: **$1,050.66** su $1,000.00 (+5.07%) · posizioni 32 long, 22 short · ordini limite eseguiti 1392 su 1468 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,398.57
- ultima decisione 2026-12-28: 27 ordini; sotto il minimo 31 variazioni (5.7% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -5.55%, BTWUSDT +1.19%, EDENUSDT +0.89%, ELSAUSDT -7.93%, EVAAUSDT -1.19%, FFUSDT -6.81%, LITUSDT -9.49%, MMTUSDT +2.78%, PIEVERSEUSDT -6.81%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -5.91% dal massimo
- margine (2026-12-27 23:15 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-27 23:15 UTC): 54 monete, scarto totale 9.3% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-28 00:10 UTC)
- equity: **$964.42** (-3.56%) · posizioni 14 long, 7 short
- avvio: 2026-12-27 17:25 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## Conti paper come il demo (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 1,001.13 (+0.11%), 13 long e 6 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:11 UTC
- F5 con la tendenza: acceso, equity 999.96 (-0.00%), 3 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:11 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 999.96 (-0.00%), 3 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:11 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 999.96 (-0.00%), 3 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:11 UTC
- F5 con la tendenza solo sulle comprate: non ancora partito
- G1: acceso, equity 1,000.72 (+0.07%), 15 long e 7 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:15 UTC
- G1 con la tendenza: acceso, equity 999.92 (-0.01%), 2 long e 2 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:16 UTC
- G1 con la tendenza a metà: acceso, equity 1,000.71 (+0.07%), 20 long e 4 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:16 UTC
- G11: acceso, equity 1,001.00 (+0.10%), 18 long e 4 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 00:20 UTC
- G1 neutra: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 23:27 UTC
- Ordini sotto il prezzo, 4 ore: non ancora partito
- Ordini sotto il prezzo, 24 ore: non ancora partito
- mercato demo, letture pubbliche: regole: 746 voci, 1.0 s; prezzi mark: 746 voci, 1.0 s; miglior prezzo: 609 voci, 0.9 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.8 s; funding delle ultime 9 ore, tutte le monete: 1000 voci in 11 ore diverse, 1.0 s

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 35 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | — |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | — |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | — |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | — |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | — |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | — |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | — |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | — |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | — |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | — |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | — |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | — |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | — |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | — |

- dal 2026-11-09 (49 giorni): demo +5.57%, paper +1.59%; differenza media al giorno +0.075%, oscillazione 0.702%
- demo meno paper senza le monete che il demo non ha: non letto (prezzi non letti: finestra del ribilancio (23:50-01:45 UTC)); quelle di oggi pesano nel paper G1 il 36.21% lordo del conto (7 monete, elenco nella sezione del demo)

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-15 | +0.295% | +0.213% | +0.006% | +0.069% |
| 2026-12-16 | +0.397% | +0.535% | +0.005% | +0.010% |
| 2026-12-17 | +0.365% | +0.203% | +0.006% | +0.009% |
| 2026-12-18 | +0.301% | +0.142% | +0.005% | +0.008% |
| 2026-12-19 | +0.235% | +0.160% | +0.005% | +0.049% |
| 2026-12-20 | +0.340% | +0.167% | +0.003% | +0.007% |
| 2026-12-21 | +0.322% | +0.324% | +0.026% | +0.021% |
| 2026-12-22 | +0.350% | +0.354% | +0.007% | +0.009% |
| 2026-12-23 | +0.278% | +0.199% | +0.007% | +0.011% |
| 2026-12-24 | +0.350% | +0.205% | +0.010% | +0.043% |
| 2026-12-25 | +0.357% | +0.206% | +0.004% | +0.007% |
| 2026-12-26 | +0.402% | +0.175% | +0.005% | +0.004% |
| 2026-12-27 | +0.602% | +0.752% | +0.001% | +0.002% |
| 2026-12-28 | — | +0.047% | — | +0.018% |

- sul demo, dal 2026-11-07 (51 giorni): funding incassato +132.39 USDT, commissioni pagate 4.26 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-27 17:25 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- non letto: finestra del ribilancio del demo (23:50-01:45 UTC), richiedere dopo

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
- non letto: finestra del ribilancio del demo (23:50-01:45 UTC), richiedere dopo

## G1: il funding per regolamento, demo contro paper (sola lettura)
- non letto: finestra del ribilancio del demo (23:50-01:45 UTC), richiedere dopo

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

## Ultima decisione
- esito: **🟢 APERTA** (2026-10-21 07:02 UTC)
- motivo: aperta SYRUPUSDT long (gen_4c6df481), ordine limite riempito a 0.20076
- asset valutati: 80 · segnali: 1 · miglior segnale SYRUPUSDT gen_4c6df481 (conf. 55.6/soglia 30)

## Ultimo run di ottimizzazione
_aggiornato: 2026-09-21 12:43 UTC · 1320 coppie valutate, 0 passate in questo run_

_Nessuna coppia ha passato in questo run._

## Dove muoiono le candidate (autopsia del GATE 1)

**strategie base** — 1320 valutazioni, 0 passate (0.00%) · 2026-09-21 12:43 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| regime | 22 | 1.7% |
| recovery | 64 | 4.8% |
| pf_ex_top | 3 | 0.2% |
| holdout | 1 | 0.1% |
| trades | 6 | 0.5% |
| consistency | 17 | 1.3% |
| total_return | 1207 | 91.4% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| total_return | 26463 | 78.0% |
| recovery | 2737 | 8.1% |
| pf_ex_top | 242 | 0.7% |
| regime | 2815 | 8.3% |
| trades | 936 | 2.8% |
| consistency | 589 | 1.7% |
| holdout | 153 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-28 00:01 UTC · coppie validate: **278** · GATE 1 pronto: True
- tasso di passaggio misurato: **0.320%**

**Parametri modificati rispetto ai default:**

| Parametro | Valore |
|---|---|
| GATE_WIN_RATE_FLOOR | 0.396614 |

**Ultime decisioni:**

- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma

## Trade chiusi — perché usciamo
- totale: **784** · vinti: 433 (55%) · PnL realizzato: **-182.75**
- confronto col mercato: noi -18.28% vs BTC buy&hold +7.54% nello stesso periodo → **sotto** il mercato

- costi: **92.60 USDT** su 784 trade (0.12/trade) _(stimati dal modello del gate, non misurati dai fill)_
  - commissioni 52.35 · spread 39.87 · funding +0.38
  - lordo -90.15 → netto -182.75 · **break-even 11.33%** dell'equity
  - piu' costose: UBUSDT 4.45 · DEXEUSDT 4.26 · SYRUPUSDT 3.79 · HEMIUSDT 2.92 · XPINUSDT 2.90
  - ⚠️ Costi operativi elevati: servono 11.33% solo per pareggiare (soglia 1.5%)

| Uscita | Trade | % | PnL |
|---|---|---|---|
| Stop loss (prima di qualsiasi TP) | 344 | 44% | -645.04 |
| Trailing stop | 339 | 43% | +254.72 |
| Scale-out (>=1 TP incassato, residuo a BE) | 74 | 9% | +133.32 |
| Time exit (orizzonte scaduto) | 16 | 2% | +37.10 |
| Take profit (fino all'ultimo gradino) | 7 | 1% | +36.61 |
| Kill switch | 4 | 1% | +0.55 |

- gradini raggiunti (su 784 trade): 0 TP: 695 (89%) · 1 TP: 69 (9%) · 2 TP: 13 (2%) · 3 TP: 7 (1%)

- **drawdown di portafoglio: 192.12 USDT** (ritorno -182.75 · recovery -0.95) · max 15 posizioni aperte insieme
  - il gate prometteva recovery ≥ 2.0 per ogni coppia (peggiore in registro: 0.00); il PORTAFOGLIO realizza -0.95
  _uscite in ordine di TEMPO: e' la buca vera, quella che il gate non vede perche' valida una coppia alla volta._

- escursione favorevole (mfe_r, 784 trade): mediana **0.76R** · ≥1R: 33% · ≥1.5R: 13% · ≥3R: 3% · ≥5R: 0%
  _quanto lontano arriva il prezzo, in unità di R: dice se la scala di TP è raggiungibile. Dettaglio: `python -m scripts.mfe_report`_

## Deriva paper vs gate
_nessun verdetto ancora: servono trade chiusi su coppie validate._

## Calibrazione della confidenza
_la confidenza del segnale modula size e leva: qui si verifica che predica davvero l'esito, invece di darlo per scontato._

- verdetto: **insufficient** · 0 trade · correlazione None · influenza applicata **x1.0**
- servono 30 trade, ce ne sono 0
```
