# 0901-30dic-stato-ribilancio.req

_eseguito: 2026-12-30 04:25 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 67.2s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-30 04:24 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14562 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-30 04:24 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-30 03:27 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,842.84** su $10,000 (+18.43%) · costi $132.84 · funding pagato $-1,410.31
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-30 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,020.64** su $10,000 (+10.21%) · costi $115.29 · funding pagato $-1,365.01
- posizioni: 34 long, 23 short · ultimo ribilancio 2026-12-30
- ordini limite: 3788 eseguiti su 3874 · tutto a mercato sarebbe costato $209.12 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.3%, ASTERUSDT -11.7%, SKYUSDT -10.6%, VVVUSDT -9.5%, LITUSDT -9.1%, PROMUSDT -8.8%, ZROUSDT -8.8%, SENTUSDT -8.4%, ELSAUSDT -8.3%, AVAXUSDT +8.1%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-30 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,193.13** su $10,000 (+11.93%) · costi $195.96 · funding pagato $-1,434.42
- posizioni: 31 long, 27 short · ultimo ribilancio 2026-12-30
- ordini limite: 3818 eseguiti su 3894 · tutto a mercato sarebbe costato $299.78 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -10.4%, SKYUSDT -9.5%, PUMPUSDT -8.8%, VVVUSDT -8.5%, LITUSDT -8.1%, ADAUSDT +8.0%, 1000SHIBUSDT +7.9%, PROMUSDT -7.8%, ATOMUSDT +7.7%, FARTCOINUSDT -7.6%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-30 04:16 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,996.59** su $10,000 (+9.97%) · costi $161.24 · funding pagato $-1,368.54
- posizioni: 34 long, 23 short · ultimo ribilancio 2026-12-30
- ordini limite: 3686 eseguiti su 3766 · tutto a mercato sarebbe costato $200.51 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -11.9%, ASTERUSDT -11.3%, SKYUSDT -10.3%, VVVUSDT -9.2%, LITUSDT -8.8%, PROMUSDT -8.5%, ZROUSDT -8.5%, AVAXUSDT +8.3%, SENTUSDT -8.1%, ELSAUSDT -8.0%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $11,088.92 (+10.89%), 8 long e 14 short, ultimo cambio 2026-12-30
- G1 con la tendenza a metà: acceso, equity $10,211.63 (+2.12%), 34 long e 23 short, ultimo cambio 2026-12-30
- F5 con la tendenza: acceso, equity $10,474.37 (+4.74%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $10,480.46 (+4.80%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $10,516.15 (+5.16%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: acceso, equity $10,885.54 (+8.86%), 9 long e 24 short, ultimo cambio 2026-12-28

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-30 03:46 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-30 03:39 UTC)
- equity: **$1,064.52** su $1,000.00 (+6.45%) · posizioni 32 long, 17 short · ordini limite eseguiti 1448 su 1526 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,412.43
- ultima decisione 2026-12-30: 24 ordini, eseguiti a limite 24, a mercato 0; sotto il minimo 27 variazioni (7.2% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -5.35%, BTWUSDT +1.30%, EDENUSDT +0.95%, ELSAUSDT -8.32%, EVAAUSDT -1.79%, FFUSDT -6.15%, LITUSDT -9.08%, PIEVERSEUSDT -6.53%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.67% dal massimo
- margine (2026-12-30 03:39 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-30 03:39 UTC): 49 monete, scarto totale 7.7% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-29 03:02 UTC): `GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-30 03:28 UTC)
- equity: **$1,017.18** (+1.72%) · posizioni 8 long, 5 short
- avvio: 2026-12-28 08:07 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- ultimo errore (2026-12-29 15:47 UTC): `GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}`
- allarmi accesi: nessuno

## Conti paper come il demo, con i dati del mercato vero (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 1,049.15 (+4.92%), 31 long e 25 short, ordini limite eseguiti 54 su 56, aggiornato 2026-12-30 03:28 UTC
- F5 con la tendenza: acceso, equity 1,110.06 (+11.01%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-30 03:28 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 1,108.99 (+10.90%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-30 03:28 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 1,110.06 (+11.01%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-30 03:28 UTC
- F5 con la tendenza solo sulle comprate: acceso, equity 1,088.44 (+8.84%), 9 long e 24 short, ordini limite eseguiti 32 su 33, aggiornato 2026-12-30 03:29 UTC
- G1: acceso, equity 1,046.74 (+4.67%), 34 long e 23 short, ordini limite eseguiti 98 su 101, aggiornato 2026-12-30 03:29 UTC
- G1 con la tendenza: acceso, equity 1,105.24 (+10.52%), 8 long e 14 short, ordini limite eseguiti 58 su 62, aggiornato 2026-12-30 03:29 UTC
- G1 con la tendenza a metà: acceso, equity 1,062.28 (+6.23%), 33 long e 23 short, ordini limite eseguiti 120 su 123, aggiornato 2026-12-30 03:29 UTC
- G11: acceso, equity 1,021.26 (+2.13%), 31 long e 27 short, ordini limite eseguiti 94 su 94, aggiornato 2026-12-30 03:29 UTC
- G1 neutra: acceso, equity 1,046.85 (+4.68%), 34 long e 23 short, ordini limite eseguiti 101 su 103, aggiornato 2026-12-30 03:27 UTC
- Ordini sotto il prezzo, 4 ore: tolta dal paper; valore finale 1,000.00 USDT, 0 monete rimaste in mano, fermo dal 2026-12-29 20:26 UTC
- Ordini sotto il prezzo, 24 ore: tolta dal paper; valore finale 994.37 USDT, 4 monete rimaste in mano, fermo dal 2026-12-29 20:50 UTC
- Gemello sui dati del demo, F5 con la tendenza e il tetto al 50%: acceso, equity 1,044.55 (+4.46%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-30 03:28 UTC
- Gemello sui dati del demo, G1: acceso, equity 1,020.43 (+2.04%), 32 long e 17 short, ordini limite eseguiti 80 su 87, aggiornato 2026-12-30 03:29 UTC
- mercato demo, letture pubbliche: regole: 746 voci, 1.1 s; prezzi mark: 746 voci, 1.0 s; miglior prezzo: 609 voci, 1.0 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.8 s; funding delle ultime 9 ore, tutte le monete: 998 voci in 12 ore diverse, 1.0 s

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 38 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.72% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.46% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.28% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | +0.03% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.62% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.22% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.34% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.27% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.59% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.01% |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | -0.09% |
| 2026-12-28 | -0.94% | -0.76% | -0.18% | +0.00% | +0.41% |
| 2026-12-29 | +2.89% | +4.64% | -1.76% | +0.00% | -0.54% |
| 2026-12-30 | -0.59% | -0.18% | -0.41% | +0.00% | +0.43% |

- dal 2026-11-09 (52 giorni): demo +6.97%, paper +5.31%; differenza media al giorno +0.026%, oscillazione 0.730%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.126% (con quelle monete -0.116%), oscillazione 0.412% (con 0.828%); quelle di oggi pesano nel paper G1 il 39.47% lordo del conto (8 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: MMTUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-28 | +0.430% | +0.256% | +0.015% | +0.103% |
| 2026-12-29 | +0.459% | +0.403% | +0.003% | +0.004% |
| 2026-12-30 | +0.099% | +0.068% | +0.006% | +0.008% |

- sul demo, dal 2026-11-07 (54 giorni): funding incassato +142.83 USDT, commissioni pagate 4.51 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-28 08:07 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 49, peso 335 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 315
Dal 2026-12-25 00:00 a 2026-12-30 04:24 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 45 monete su 45

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-25 | 209.40 | 0.0450 | 0.0215% | 71% | 29% | 36 |
| 2026-12-26 | 178.02 | 0.0480 | 0.0270% | 75% | 25% | 32 |
| 2026-12-27 | 49.39 | 0.0114 | 0.0231% | 90% | 10% | 6 |
| 2026-12-28 | 608.82 | 0.1589 | 0.0261% | 68% | 32% | 63 |
| 2026-12-29 | 131.98 | 0.0300 | 0.0227% | 91% | 9% | 24 |
| 2026-12-30 | 247.15 | 0.0590 | 0.0239% | 84% | 16% | 35 |
| 6 giorni | 1,424.75 | 0.3523 | 0.0247% | 75% | 25% | 196 |
- controllo: commissioni dagli incassi 0.3523 USDT, dalle esecuzioni 0.3523 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-25 | +3.8109 | +0.9166 | +0.9070 | +0.8718 | +1.1154 | 53/60 |
| 2026-12-26 | +4.2211 | +1.0516 | +0.9378 | +0.9566 | +1.2751 | 53/60 |
| 2026-12-27 | +6.3289 | +1.1439 | +2.0721 | +1.5893 | +1.5236 | 54/61 |
| 2026-12-28 | +4.4713 | +1.7757 | +1.0301 | +1.1721 | +0.4934 | 51/60 |
| 2026-12-29 | +4.9123 | +0.9960 | +1.4212 | +1.3471 | +1.1480 | 51/60 |
| 2026-12-30 (in corso) | +1.3180 | +1.0588 | +0.0000 | +0.0000 | +0.2591 | —/57 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +4.9199 | +1.1286 | +0.7663 | +0.7556 | +2.2693 | — |
| INITUSDT | +3.5841 | +1.1012 | +1.2646 | +1.2183 | +0.0000 | — |
| BIGTIMEUSDT | +2.9552 | +0.9477 | +1.0848 | +0.9227 | +0.0000 | +4.97% |
| PROMUSDT | +1.6173 | +0.6004 | +0.4698 | +0.5471 | +0.0000 | -8.82% |
| AGTUSDT | +1.1785 | +0.3717 | +0.4308 | +0.3760 | +0.0000 | -3.95% |
| BARDUSDT | +1.0918 | +0.1523 | +0.1497 | +0.1664 | +0.6233 | +3.00% |
| LABUSDT | +0.8458 | +0.0695 | +0.1387 | +0.1443 | +0.4933 | -5.94% |
| ICNTUSDT | +0.7911 | -0.0222 | +0.3410 | +0.1376 | +0.3347 | +1.83% |
| SENTUSDT | +0.7038 | +0.0964 | +0.1737 | +0.1358 | +0.2979 | -8.36% |
| IDOLUSDT | +0.5966 | +0.0879 | +0.0697 | +0.1041 | +0.3349 | -6.37% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-25, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-25, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-25, FFUSDT mancante sul demo 6 giorni dal 2026-12-25, LITUSDT mancante sul demo 6 giorni dal 2026-12-25, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-25, MMTUSDT mancante sul demo 5 giorni dal 2026-12-25, ALLOUSDT mancante sul demo 3 giorni dal 2026-12-28, EDENUSDT mancante sul demo 3 giorni dal 2026-12-28
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-30 04:25 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,064.52 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -12.28/-12.39 · ASTERUSDT -11.69/-11.67 · SKYUSDT -10.64/-10.84 · VVVUSDT -9.51/-9.39 · LITUSDT -9.08/+0.00 · ZROUSDT -8.81/-8.85
- PROMUSDT -8.82/-8.66 · SENTUSDT -8.36/-8.16 · ELSAUSDT -8.32/+0.00 · AVAXUSDT +8.07/+7.74 · ADAUSDT +7.40/+7.42 · 1000SHIBUSDT +7.29/+7.33
- ATOMUSDT +7.11/+7.13 · SUIUSDT +7.00/+7.04 · SEIUSDT +7.03/+7.03 · PIEVERSEUSDT -6.53/+0.00 · XLMUSDT +6.43/+6.41 · USELESSUSDT -6.42/-6.27
- IDOLUSDT -6.37/-6.34 · 1000BONKUSDT +6.33/+6.00 · FFUSDT -6.15/+0.00 · DOTUSDT +6.05/+6.08 · APTUSDT +5.91/+5.95 · LABUSDT -5.94/-5.84
- FETUSDT +5.88/+5.93 · BCHUSDT +5.72/+4.63 · TRUMPUSDT +5.66/+5.69 · INJUSDT +5.66/+5.31 · JUPUSDT +5.54/+5.52 · ALLOUSDT -5.35/+0.00
- 1000PEPEUSDT +5.25/+5.01 · BIGTIMEUSDT +4.97/+5.00 · AKEUSDT -4.45/-4.79 · WLDUSDT +4.57/+4.38 · ONDOUSDT +4.53/+4.44 · PORTALUSDT -4.48/-4.45
- MONUSDT +4.27/+4.11 · EIGENUSDT +4.26/+3.80 · GALAUSDT +4.09/+3.65 · AGTUSDT -3.95/-3.75 · RIVERUSDT -3.20/-3.52 · WLFIUSDT +3.51/+3.12
- JELLYJELLYUSDT -3.44/-3.37 · FIGHTUSDT -2.76/-3.23 · APEUSDT +3.20/+2.86 · BARDUSDT +3.00/+2.93 · ICNTUSDT +1.83/+1.80 · EVAAUSDT -1.79/+0.00
- EULUSDT +1.74/+1.51 · POWERUSDT -1.65/-1.33 · CKBUSDT +1.49/+1.41 · MEMEUSDT +1.41/+1.46 · STRKUSDT +1.30/+1.25 · BTWUSDT +1.30/+0.00
- EDENUSDT +0.95/+0.00 · SKYAIUSDT +0.73/+0.61 · ATUSDT +0.54/+0.60
- monete: paper 57, demo 49; esposizione lorda paper 300.0%, demo 256.0%; somma delle differenze 47.8% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,064.52 USDT, paper 11,020.64; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-28 00 | +0.1668% | +0.0450% | +0.1218% | 54/61 |
| 2026-12-28 08 | +0.0968% | +0.0448% | +0.0520% | 51/60 |
| 2026-12-28 16 | +0.1101% | +0.0439% | +0.0662% | 51/60 |
| 2026-12-28 altre | +0.0463% | +0.1111% | -0.0648% | 48/159 |
| 2026-12-29 00 | +0.0936% | +0.0321% | +0.0614% | 51/60 |
| 2026-12-29 08 | +0.1335% | +0.0868% | +0.0467% | 51/60 |
| 2026-12-29 16 | +0.1265% | +0.0360% | +0.0906% | 51/60 |
| 2026-12-29 altre | +0.1078% | +0.2486% | -0.1408% | 48/173 |
| 2026-12-30 00 | +0.0995% | +0.0289% | +0.0706% | 51/60 |
| 2026-12-30 altre | +0.0243% | +0.0389% | -0.0146% | 16/46 |

- regolamento 2026-12-30 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT +0.0277/— · JELLYJELLYUSDT +0.0238/+0.0039 · PROMUSDT +0.0155/+0.0026 · AGTUSDT +0.0100/+0.0017 · SKYAIUSDT -0.0096/-0.0039 · ICNTUSDT +0.0085/+0.0017 · PIEVERSEUSDT +0.0000/+0.0049 · IDOLUSDT +0.0030/+0.0017 · BIGTIMEUSDT +0.0008/+0.0024 · WLDUSDT +0.0014/+0.0019 · BTWUSDT +0.0000/+0.0014

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
