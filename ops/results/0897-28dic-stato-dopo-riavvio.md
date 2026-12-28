# 0897-28dic-stato-dopo-riavvio.req

_eseguito: 2026-12-28 08:17 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 70.8s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-28 08:16 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14631 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-28 08:16 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-28 08:07 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,288.08** su $10,000 (+12.88%) · costi $132.84 · funding pagato $-1,331.57
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-28 08:13 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,525.25** su $10,000 (+5.25%) · costi $113.93 · funding pagato $-1,300.58
- posizioni: 37 long, 23 short · ultimo ribilancio 2026-12-28
- ordini limite: 3667 eseguiti su 3753 · tutto a mercato sarebbe costato $204.34 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.9%, ASTERUSDT -12.1%, VVVUSDT -10.9%, SKYUSDT -10.7%, LITUSDT -9.5%, PROMUSDT -9.2%, ZROUSDT -9.0%, SENTUSDT -8.5%, ELSAUSDT -7.9%, AVAXUSDT +7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-28 07:18 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,021.96** su $10,000 (+10.22%) · costi $181.45 · funding pagato $-1,351.21
- posizioni: 33 long, 24 short · ultimo ribilancio 2026-12-28
- ordini limite: 3703 eseguiti su 3777 · tutto a mercato sarebbe costato $292.74 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.9%, VVVUSDT -10.6%, SKYUSDT -10.5%, PUMPUSDT -10.1%, LITUSDT -9.3%, PROMUSDT -9.0%, FARTCOINUSDT -8.8%, SENTUSDT -8.3%, ADAUSDT +8.0%, 1000SHIBUSDT +7.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-28 07:22 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,486.66** su $10,000 (+4.87%) · costi $153.07 · funding pagato $-1,298.73
- posizioni: 37 long, 23 short · ultimo ribilancio 2026-12-28
- ordini limite: 3567 eseguiti su 3645 · tutto a mercato sarebbe costato $195.64 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.6%, ASTERUSDT -11.8%, VVVUSDT -10.6%, SKYUSDT -10.4%, LITUSDT -9.2%, PROMUSDT -9.0%, ZROUSDT -8.8%, SENTUSDT -8.3%, AVAXUSDT +7.7%, ELSAUSDT -7.7%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,062.60 (+0.63%), 10 long e 8 short, ultimo cambio 2026-12-28
- G1 con la tendenza a metà: acceso, equity $9,617.08 (-3.83%), 37 long e 23 short, ultimo cambio 2026-12-28
- F5 con la tendenza: acceso, equity $9,498.76 (-5.01%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,510.05 (-4.90%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,534.60 (-4.65%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: acceso, equity $9,994.00 (-0.06%), 9 long e 24 short, ultimo cambio 2026-12-28

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-28 07:34 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-28 07:27 UTC)
- equity: **$1,035.11** su $1,000.00 (+3.51%) · posizioni 34 long, 17 short · ordini limite eseguiti 1418 su 1495 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,383.01
- ultima decisione 2026-12-28: 27 ordini, eseguiti a limite 26, a mercato 1; sotto il minimo 31 variazioni (5.7% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -5.55%, BTWUSDT +1.19%, EDENUSDT +0.89%, ELSAUSDT -7.93%, EVAAUSDT -1.19%, FFUSDT -6.81%, LITUSDT -9.49%, MMTUSDT +2.78%, PIEVERSEUSDT -6.81%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -7.31% dal massimo
- margine (2026-12-28 07:27 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-28 07:27 UTC): 51 monete, scarto totale 5.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-28 08:13 UTC)
- equity: **$981.13** (-1.89%) · posizioni 8 long, 5 short
- avvio: 2026-12-28 08:07 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## Conti paper come il demo, con i dati del mercato vero (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 999.69 (-0.03%), 23 long e 8 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:08 UTC
- F5 con la tendenza: acceso, equity 999.83 (-0.02%), 6 long e 1 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:08 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 999.82 (-0.02%), 6 long e 1 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:08 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 999.83 (-0.02%), 6 long e 1 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:08 UTC
- F5 con la tendenza solo sulle comprate: acceso, equity 999.43 (-0.06%), 6 long e 6 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:11 UTC
- G1: acceso, equity 999.61 (-0.04%), 18 long e 6 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:11 UTC
- G1 con la tendenza: acceso, equity 999.53 (-0.05%), 6 long e 1 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:12 UTC
- G1 con la tendenza a metà: acceso, equity 999.78 (-0.02%), 33 long e 10 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:12 UTC
- G11: acceso, equity 999.69 (-0.03%), 30 long e 9 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:12 UTC
- G1 neutra: acceso, equity 999.70 (-0.03%), 34 long e 9 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:12 UTC
- Ordini sotto il prezzo, 4 ore: acceso, equity 1,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:12 UTC
  - ultima ora: 23 ordini su 100 monete, messi 722.6 secondi dopo l'ora, sotto il minimo 2, rifiutati 0; minimo del conto 1000.0, operazioni chiuse 0
- Ordini sotto il prezzo, 24 ore: acceso, equity 1,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-28 08:12 UTC
  - ultima ora: 46 ordini su 100 monete, messi 722.6 secondi dopo l'ora, sotto il minimo 4, rifiutati 0; minimo del conto 1000.0, operazioni chiuse 0
- Gemello sui dati del demo, F5 con la tendenza e il tetto al 50%: acceso, equity 1,006.86 (+0.69%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-28 08:13 UTC
- Gemello sui dati del demo, G1: acceso, equity 989.01 (-1.10%), 33 long e 17 short, ordini limite eseguiti 45 su 50, aggiornato 2026-12-28 07:17 UTC
- mercato demo, letture pubbliche: regole: 746 voci, 1.0 s; prezzi mark: 746 voci, 1.0 s; miglior prezzo: 609 voci, 1.0 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.7 s; funding delle ultime 9 ore, tutte le monete: 1000 voci in 12 ore diverse, 1.0 s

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
| 2026-12-28 | -1.48% | -1.00% | -0.48% | +0.00% | -0.40% |

- dal 2026-11-09 (50 giorni): demo +4.01%, paper +0.58%; differenza media al giorno +0.064%, oscillazione 0.699%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.181% (con quelle monete +0.088%), oscillazione 0.430% (con 0.713%); quelle di oggi pesano nel paper G1 il 42.64% lordo del conto (9 monete, elenco nella sezione del demo)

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
| 2026-12-28 | +0.178% | +0.138% | +0.015% | +0.103% |

- sul demo, dal 2026-11-07 (52 giorni): funding incassato +134.24 USDT, commissioni pagate 4.42 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-28 08:07 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 53, peso 355 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 200
Dal 2026-12-23 00:00 a 2026-12-28 08:16 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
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
| 2026-12-28 (in corso) | +2.8749 | +1.7757 | +1.0301 | +0.0000 | +0.0691 | 51/60 |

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
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 9 monete su 60, peso lordo 42.64%: LITUSDT -9.49%, ELSAUSDT -7.93%, PIEVERSEUSDT -6.81%, FFUSDT -6.81%, ALLOUSDT -5.55%, MMTUSDT +2.78%, BTWUSDT +1.19%, EVAAUSDT -1.19%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-28 08:17 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,035.11 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -12.93/-12.53 · ASTERUSDT -12.14/-12.01 · VVVUSDT -10.88/-11.07 · SKYUSDT -10.72/-10.95 · LITUSDT -9.49/+0.00 · PROMUSDT -9.22/-9.12
- ZROUSDT -9.03/-8.64 · SENTUSDT -8.54/-8.86 · ELSAUSDT -7.93/+0.00 · AVAXUSDT +7.52/+7.48 · ADAUSDT +6.87/+7.14 · PIEVERSEUSDT -6.81/+0.00
- FFUSDT -6.81/+0.00 · 1000SHIBUSDT +6.71/+6.73 · USELESSUSDT -6.70/-6.47 · ATOMUSDT +6.52/+6.47 · SUIUSDT +6.49/+6.47 · SEIUSDT +6.42/+6.21
- IDOLUSDT -6.13/-5.74 · 1000BONKUSDT +5.78/+6.00 · LABUSDT -6.00/-5.83 · XLMUSDT +5.96/+5.98 · OPUSDT +5.93/+5.75 · DOTUSDT +5.57/+5.46
- ALLOUSDT -5.55/+0.00 · FETUSDT +5.49/+5.29 · APTUSDT +5.46/+5.46 · INJUSDT +5.25/+5.38 · BCHUSDT +5.32/+4.76 · 1000PEPEUSDT +4.79/+5.13
- JUPUSDT +5.01/+4.98 · TRUMPUSDT +4.60/+4.80 · WLDUSDT +4.25/+4.55 · AKEUSDT -4.54/-4.38 · BIGTIMEUSDT +4.51/+4.47 · ONDOUSDT +4.21/+4.11
- AGTUSDT -4.06/-4.03 · MONUSDT +3.91/+4.05 · EIGENUSDT +3.91/+4.03 · GALAUSDT +3.79/+3.80 · PORTALUSDT -3.43/-3.41 · ALGOUSDT +3.12/+3.41
- RIVERUSDT -3.34/-3.02 · BARDUSDT +2.80/+3.09 · APEUSDT +2.97/+2.95 · MMTUSDT +2.78/+0.00 · WLFIUSDT +2.12/+2.09 · INITUSDT +2.04/+2.11
- ICNTUSDT +1.78/+1.90 · SKYAIUSDT -1.73/-1.09 · POWERUSDT -1.73/-1.48 · EULUSDT +1.61/+1.59 · CKBUSDT +1.38/+1.47 · MEMEUSDT +1.31/+1.31
- STRKUSDT +1.21/+1.15 · BTWUSDT +1.19/+0.00 · EVAAUSDT -1.19/+0.00 · FIGHTUSDT -1.11/-0.66 · EDENUSDT +0.89/+0.00 · ATUSDT +0.50/+0.62
- monete: paper 60, demo 51; esposizione lorda paper 300.0%, demo 255.5%; somma delle differenze 51.4% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,035.11 USDT, paper 10,525.25; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-26 00 | +0.1016% | +0.0176% | +0.0839% | 53/60 |
| 2026-12-26 08 | +0.0906% | +0.0263% | +0.0643% | 53/60 |
| 2026-12-26 16 | +0.0924% | +0.0253% | +0.0671% | 53/60 |
| 2026-12-26 altre | +0.1232% | +0.1063% | +0.0169% | 51/144 |
| 2026-12-27 00 | +0.1105% | +0.0347% | +0.0758% | 53/60 |
| 2026-12-27 08 | +0.2002% | +0.0596% | +0.1406% | 54/61 |
| 2026-12-27 16 | +0.1535% | +0.0379% | +0.1156% | 54/61 |
| 2026-12-27 altre | +0.1472% | +0.6277% | -0.4805% | 54/162 |
| 2026-12-28 00 | +0.1716% | +0.0471% | +0.1245% | 54/61 |
| 2026-12-28 08 | +0.0995% | +0.0469% | +0.0526% | 51/60 |
| 2026-12-28 altre | +0.0067% | +0.0438% | -0.0371% | 16/53 |

- regolamento 2026-12-28 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT +0.0316/— · BIGTIMEUSDT +0.0178/+0.0022 · AGTUSDT +0.0089/— · PROMUSDT +0.0073/+0.0014 · ELSAUSDT +0.0000/+0.0066 · LABUSDT +0.0056/+0.0014 · GALAUSDT +0.0047/+0.0033 · FETUSDT +0.0017/+0.0042 · ATOMUSDT +0.0039/+0.0021 · ADAUSDT +0.0039/+0.0028 · PIEVERSEUSDT +0.0000/+0.0028 · SEIUSDT -0.0006/+0.0015

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
