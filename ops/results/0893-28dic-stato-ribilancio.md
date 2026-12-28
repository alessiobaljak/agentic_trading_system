# 0893-28dic-stato-ribilancio.req

_eseguito: 2026-12-28 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 71.2s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-28 04:21 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14635 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-28 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-28 04:06 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,328.05** su $10,000 (+13.28%) · costi $132.84 · funding pagato $-1,324.90
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-28 04:13 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,607.18** su $10,000 (+6.07%) · costi $113.93 · funding pagato $-1,294.74
- posizioni: 37 long, 23 short · ultimo ribilancio 2026-12-28
- ordini limite: 3667 eseguiti su 3753 · tutto a mercato sarebbe costato $204.34 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.9%, ASTERUSDT -12.1%, VVVUSDT -10.9%, SKYUSDT -10.7%, LITUSDT -9.5%, PROMUSDT -9.2%, ZROUSDT -9.0%, SENTUSDT -8.5%, ELSAUSDT -7.9%, AVAXUSDT +7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-28 04:17 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,081.68** su $10,000 (+10.82%) · costi $181.45 · funding pagato $-1,350.10
- posizioni: 33 long, 24 short · ultimo ribilancio 2026-12-28
- ordini limite: 3703 eseguiti su 3777 · tutto a mercato sarebbe costato $292.74 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.9%, VVVUSDT -10.6%, SKYUSDT -10.5%, PUMPUSDT -10.1%, LITUSDT -9.3%, PROMUSDT -9.0%, FARTCOINUSDT -8.8%, SENTUSDT -8.3%, ADAUSDT +8.0%, 1000SHIBUSDT +7.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-28 03:21 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,523.85** su $10,000 (+5.24%) · costi $153.07 · funding pagato $-1,295.73
- posizioni: 37 long, 23 short · ultimo ribilancio 2026-12-28
- ordini limite: 3567 eseguiti su 3645 · tutto a mercato sarebbe costato $195.64 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.6%, ASTERUSDT -11.8%, VVVUSDT -10.6%, SKYUSDT -10.4%, LITUSDT -9.2%, PROMUSDT -9.0%, ZROUSDT -8.8%, SENTUSDT -8.3%, AVAXUSDT +7.7%, ELSAUSDT -7.7%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,140.43 (+1.40%), 10 long e 8 short, ultimo cambio 2026-12-28
- G1 con la tendenza a metà: acceso, equity $9,700.20 (-3.00%), 37 long e 23 short, ultimo cambio 2026-12-28
- F5 con la tendenza: acceso, equity $9,724.90 (-2.75%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,749.14 (-2.51%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,760.02 (-2.40%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: nessuno stato scritto

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-28 03:33 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-28 03:26 UTC)
- equity: **$1,040.82** su $1,000.00 (+4.08%) · posizioni 34 long, 17 short · ordini limite eseguiti 1418 su 1495 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,388.73
- ultima decisione 2026-12-28: 27 ordini, eseguiti a limite 26, a mercato 1; sotto il minimo 31 variazioni (5.7% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -5.55%, BTWUSDT +1.19%, EDENUSDT +0.89%, ELSAUSDT -7.93%, EVAAUSDT -1.19%, FFUSDT -6.81%, LITUSDT -9.49%, MMTUSDT +2.78%, PIEVERSEUSDT -6.81%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -6.79% dal massimo
- margine (2026-12-28 03:26 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-28 03:26 UTC): 51 monete, scarto totale 5.9% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-28 04:12 UTC)
- equity: **$969.38** (-3.06%) · posizioni 8 long, 5 short
- avvio: 2026-12-27 17:25 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## Conti paper come il demo (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 995.44 (-0.46%), 28 long e 19 short, ordini limite eseguiti 44 su 47, aggiornato 2026-12-28 04:13 UTC
- F5 con la tendenza: acceso, equity 994.54 (-0.55%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-28 04:13 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 993.85 (-0.61%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-28 04:13 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 994.54 (-0.55%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-28 04:13 UTC
- F5 con la tendenza solo sulle comprate: non ancora partito
- G1: acceso, equity 992.84 (-0.72%), 33 long e 17 short, ordini limite eseguiti 45 su 50, aggiornato 2026-12-28 04:17 UTC
- G1 con la tendenza: acceso, equity 995.80 (-0.42%), 9 long e 5 short, ordini limite eseguiti 13 su 14, aggiornato 2026-12-28 04:17 UTC
- G1 con la tendenza a metà: acceso, equity 995.17 (-0.48%), 33 long e 17 short, ordini limite eseguiti 47 su 50, aggiornato 2026-12-28 04:17 UTC
- G11: acceso, equity 989.32 (-1.07%), 31 long e 17 short, ordini limite eseguiti 47 su 48, aggiornato 2026-12-28 03:21 UTC
- G1 neutra: acceso, equity 990.50 (-0.95%), 34 long e 17 short, ordini limite eseguiti 48 su 51, aggiornato 2026-12-28 03:26 UTC
- Ordini sotto il prezzo, 4 ore: non ancora partito
- Ordini sotto il prezzo, 24 ore: non ancora partito
- mercato demo, letture pubbliche: regole: 746 voci, 1.1 s; prezzi mark: 746 voci, 1.0 s; miglior prezzo: 609 voci, 1.0 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.7 s; funding delle ultime 9 ore, tutte le monete: 999 voci in 13 ore diverse, 1.1 s

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 36 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.73% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.50% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.03% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.83% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.27% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | -0.01% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.57% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.48% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.51% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.17% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.53% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.18% |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | -0.09% |
| 2026-12-28 | -0.94% | -0.23% | -0.71% | +0.00% | +0.11% |

- dal 2026-11-09 (50 giorni): demo +4.58%, paper +1.36%; differenza media al giorno +0.059%, oscillazione 0.703%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.218% (con quelle monete +0.071%), oscillazione 0.397% (con 0.729%); quelle di oggi pesano nel paper G1 il 42.64% lordo del conto (9 monete, elenco nella sezione del demo)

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
| 2026-12-28 | +0.171% | +0.082% | +0.015% | +0.102% |

- sul demo, dal 2026-11-07 (52 giorni): funding incassato +134.17 USDT, commissioni pagate 4.42 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-27 17:25 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 53, peso 355 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 240
Dal 2026-12-23 00:00 a 2026-12-28 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 49 monete su 49

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-23 | 368.53 | 0.0789 | 0.0214% | 94% | 6% | 19 |
| 2026-12-24 | 359.91 | 0.1047 | 0.0291% | 55% | 45% | 31 |
| 2026-12-25 | 209.40 | 0.0450 | 0.0215% | 71% | 29% | 36 |
| 2026-12-26 | 178.02 | 0.0480 | 0.0270% | 75% | 25% | 32 |
| 2026-12-27 | 49.39 | 0.0114 | 0.0231% | 90% | 10% | 6 |
| 2026-12-28 | 698.94 | 0.1589 | 0.0227% | 72% | 28% | 66 |
| 6 giorni | 1,864.18 | 0.4470 | 0.0240% | 74% | 26% | 190 |
- controllo: commissioni dagli incassi 0.4470 USDT, dalle esecuzioni 0.4470 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-23 | +2.9555 | +0.7321 | +0.5853 | +0.6425 | +0.9956 | 53/60 |
| 2026-12-24 | +3.7724 | +0.7341 | +0.9968 | +0.8946 | +1.1470 | 51/58 |
| 2026-12-25 | +3.8109 | +0.9166 | +0.9070 | +0.8718 | +1.1154 | 53/60 |
| 2026-12-26 | +4.2211 | +1.0516 | +0.9378 | +0.9566 | +1.2751 | 53/60 |
| 2026-12-27 | +6.3289 | +1.1439 | +2.0721 | +1.5893 | +1.5236 | 54/61 |
| 2026-12-28 (in corso) | +1.8448 | +1.7757 | +0.0000 | +0.0000 | +0.0691 | —/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +6.5612 | +1.0824 | +1.0721 | +1.1293 | +3.2774 | — |
| INITUSDT | +2.9989 | +0.9857 | +1.0282 | +0.9850 | +0.0000 | +2.04% |
| BIGTIMEUSDT | +1.7398 | +0.0761 | +0.8313 | +0.8324 | +0.0000 | +4.51% |
| PROMUSDT | +1.2230 | +0.3284 | +0.6101 | +0.2845 | +0.0000 | -9.22% |
| AGTUSDT | +1.2133 | +0.4561 | +0.4018 | +0.3554 | +0.0000 | -4.06% |
| ONEUSDT | +0.9350 | +0.3551 | +0.2474 | +0.3326 | +0.0000 | — |
| JCTUSDT | +0.8440 | +0.1716 | +0.1480 | +0.1795 | +0.3449 | — |
| IDOLUSDT | +0.7444 | +0.1128 | +0.0853 | +0.0877 | +0.4585 | -6.13% |
| LABUSDT | +0.7169 | +0.0937 | +0.0876 | +0.1298 | +0.4057 | -6.00% |
| BARDUSDT | +0.6196 | +0.0977 | +0.1289 | +0.1186 | +0.2744 | +2.80% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-23, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-23, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-23, FFUSDT mancante sul demo 6 giorni dal 2026-12-23, LITUSDT mancante sul demo 6 giorni dal 2026-12-23, MMTUSDT mancante sul demo 6 giorni dal 2026-12-23, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-23, ALLOUSDT mancante sul demo 1 giorni dal 2026-12-28, EDENUSDT mancante sul demo 1 giorni dal 2026-12-28
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-28 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,040.82 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -12.93/-12.71 · ASTERUSDT -12.14/-12.13 · VVVUSDT -10.88/-11.20 · SKYUSDT -10.72/-10.87 · LITUSDT -9.49/+0.00 · PROMUSDT -9.22/-9.22
- ZROUSDT -9.03/-8.79 · SENTUSDT -8.54/-8.72 · ELSAUSDT -7.93/+0.00 · AVAXUSDT +7.52/+7.53 · ADAUSDT +6.87/+7.12 · PIEVERSEUSDT -6.81/+0.00
- FFUSDT -6.81/+0.00 · 1000SHIBUSDT +6.71/+6.79 · USELESSUSDT -6.70/-6.52 · SUIUSDT +6.49/+6.54 · ATOMUSDT +6.52/+6.53 · SEIUSDT +6.42/+6.30
- IDOLUSDT -6.13/-6.00 · 1000BONKUSDT +5.78/+6.04 · XLMUSDT +5.96/+6.00 · LABUSDT -6.00/-5.91 · OPUSDT +5.93/+5.89 · DOTUSDT +5.57/+5.56
- APTUSDT +5.46/+5.56 · ALLOUSDT -5.55/+0.00 · FETUSDT +5.49/+5.40 · INJUSDT +5.25/+5.43 · BCHUSDT +5.32/+4.80 · 1000PEPEUSDT +4.79/+5.07
- JUPUSDT +5.01/+5.06 · TRUMPUSDT +4.60/+4.80 · WLDUSDT +4.25/+4.58 · AKEUSDT -4.54/-4.51 · BIGTIMEUSDT +4.51/+4.42 · ONDOUSDT +4.21/+4.19
- MONUSDT +3.91/+4.09 · EIGENUSDT +3.91/+4.07 · AGTUSDT -4.06/-4.06 · GALAUSDT +3.79/+3.77 · PORTALUSDT -3.43/-3.46 · ALGOUSDT +3.12/+3.42
- RIVERUSDT -3.34/-2.98 · BARDUSDT +2.80/+2.97 · APEUSDT +2.97/+2.94 · MMTUSDT +2.78/+0.00 · INITUSDT +2.04/+2.16 · WLFIUSDT +2.12/+2.11
- ICNTUSDT +1.78/+1.75 · SKYAIUSDT -1.73/-1.14 · POWERUSDT -1.73/-1.44 · EULUSDT +1.61/+1.57 · CKBUSDT +1.38/+1.50 · MEMEUSDT +1.31/+1.31
- STRKUSDT +1.21/+1.17 · BTWUSDT +1.19/+0.00 · EVAAUSDT -1.19/+0.00 · FIGHTUSDT -1.11/-0.66 · EDENUSDT +0.89/+0.00 · ATUSDT +0.50/+0.64
- monete: paper 60, demo 51; esposizione lorda paper 300.0%, demo 257.4%; somma delle differenze 50.0% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,040.82 USDT, paper 10,607.18; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-26 00 | +0.1010% | +0.0175% | +0.0835% | 53/60 |
| 2026-12-26 08 | +0.0901% | +0.0261% | +0.0640% | 53/60 |
| 2026-12-26 16 | +0.0919% | +0.0251% | +0.0668% | 53/60 |
| 2026-12-26 altre | +0.1225% | +0.1055% | +0.0170% | 51/144 |
| 2026-12-27 00 | +0.1099% | +0.0344% | +0.0755% | 53/60 |
| 2026-12-27 08 | +0.1991% | +0.0591% | +0.1399% | 54/61 |
| 2026-12-27 16 | +0.1527% | +0.0376% | +0.1151% | 54/61 |
| 2026-12-27 altre | +0.1464% | +0.6229% | -0.4765% | 54/162 |
| 2026-12-28 00 | +0.1706% | +0.0467% | +0.1239% | 54/61 |
| 2026-12-28 altre | +0.0066% | +0.0349% | -0.0283% | 16/47 |

- regolamento 2026-12-28 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BIGTIMEUSDT +0.0714/+0.0179 · ARIAUSDT +0.0278/+0.0051 · INITUSDT +0.0185/— · PROMUSDT +0.0111/+0.0034 · ATOMUSDT +0.0046/+0.0013 · AGTUSDT +0.0046/— · ADAUSDT +0.0025/+0.0021 · PIEVERSEUSDT +0.0000/+0.0024 · ACEUSDT +0.0019/+0.0012 · 1000PEPEUSDT +0.0008/+0.0016 · BARDUSDT +0.0010/+0.0015 · WLDUSDT +0.0011/+0.0008

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
