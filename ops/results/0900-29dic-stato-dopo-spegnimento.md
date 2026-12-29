# 0900-29dic-stato-dopo-spegnimento.req

_eseguito: 2026-12-29 21:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 73.1s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-29 21:21 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14590 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-29 21:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-29 20:25 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,672.02** su $10,000 (+16.72%) · costi $132.84 · funding pagato $-1,404.30
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-29 21:11 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,914.69** su $10,000 (+9.15%) · costi $114.41 · funding pagato $-1,357.04
- posizioni: 36 long, 24 short · ultimo ribilancio 2026-12-29
- ordini limite: 3728 eseguiti su 3814 · tutto a mercato sarebbe costato $206.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.5%, ASTERUSDT -11.7%, SKYUSDT -10.8%, VVVUSDT -9.6%, LITUSDT -9.2%, PROMUSDT -8.9%, ZROUSDT -8.6%, ELSAUSDT -8.5%, SENTUSDT -8.3%, AVAXUSDT +7.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-29 21:16 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,092.22** su $10,000 (+10.92%) · costi $194.71 · funding pagato $-1,425.41
- posizioni: 30 long, 24 short · ultimo ribilancio 2026-12-29
- ordini limite: 3759 eseguiti su 3835 · tutto a mercato sarebbe costato $295.40 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.6%, SKYUSDT -10.7%, PUMPUSDT -9.8%, VVVUSDT -9.5%, LITUSDT -9.1%, PROMUSDT -8.8%, FARTCOINUSDT -8.5%, ELSAUSDT -8.4%, ADAUSDT +8.4%, 1000SHIBUSDT +8.3%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-29 21:20 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,861.86** su $10,000 (+8.62%) · costi $160.33 · funding pagato $-1,360.57
- posizioni: 36 long, 24 short · ultimo ribilancio 2026-12-29
- ordini limite: 3626 eseguiti su 3706 · tutto a mercato sarebbe costato $197.34 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -12.2%, ASTERUSDT -11.4%, SKYUSDT -10.6%, VVVUSDT -9.4%, LITUSDT -9.0%, PROMUSDT -8.7%, ZROUSDT -8.4%, ELSAUSDT -8.3%, SENTUSDT -8.1%, AVAXUSDT +7.7%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $11,007.05 (+10.07%), 10 long e 12 short, ultimo cambio 2026-12-29
- G1 con la tendenza a metà: acceso, equity $10,126.86 (+1.27%), 36 long e 24 short, ultimo cambio 2026-12-29
- F5 con la tendenza: acceso, equity $10,209.64 (+2.10%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $10,212.50 (+2.12%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $10,245.69 (+2.46%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: acceso, equity $10,626.24 (+6.26%), 9 long e 24 short, ultimo cambio 2026-12-28

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-29 20:44 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-29 20:36 UTC)
- equity: **$1,060.33** su $1,000.00 (+6.03%) · posizioni 33 long, 18 short · ordini limite eseguiti 1424 su 1502 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,408.24
- ultima decisione 2026-12-29: 7 ordini, eseguiti a limite 6, a mercato 1; sotto il minimo 45 variazioni (7.1% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -5.35%, BTWUSDT +1.19%, EDENUSDT +0.89%, ELSAUSDT -8.52%, EVAAUSDT -1.22%, FFUSDT -6.34%, LITUSDT -9.18%, MMTUSDT +3.15%, PIEVERSEUSDT -6.54%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -5.05% dal massimo
- margine (2026-12-29 20:36 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-29 20:36 UTC): 51 monete, scarto totale 7.1% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-29 03:02 UTC): `GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-29 20:26 UTC)
- equity: **$1,007.20** (+0.72%) · posizioni 8 long, 5 short
- avvio: 2026-12-28 08:07 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- ultimo errore (2026-12-29 15:47 UTC): `GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}`
- allarmi accesi: nessuno

## Conti paper come il demo, con i dati del mercato vero (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 1,033.69 (+3.37%), 31 long e 25 short, ordini limite eseguiti 54 su 56, aggiornato 2026-12-29 20:26 UTC
- F5 con la tendenza: acceso, equity 1,078.92 (+7.89%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-29 20:26 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 1,077.78 (+7.78%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-29 20:26 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 1,078.92 (+7.89%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-29 20:26 UTC
- F5 con la tendenza solo sulle comprate: acceso, equity 1,063.68 (+6.37%), 9 long e 24 short, ordini limite eseguiti 32 su 33, aggiornato 2026-12-29 20:26 UTC
- G1: acceso, equity 1,034.87 (+3.49%), 36 long e 24 short, ordini limite eseguiti 65 su 67, aggiornato 2026-12-29 20:26 UTC
- G1 con la tendenza: acceso, equity 1,099.04 (+9.90%), 10 long e 12 short, ordini limite eseguiti 35 su 37, aggiornato 2026-12-29 20:26 UTC
- G1 con la tendenza a metà: acceso, equity 1,052.15 (+5.22%), 35 long e 24 short, ordini limite eseguiti 77 su 79, aggiornato 2026-12-29 20:26 UTC
- G11: acceso, equity 1,011.05 (+1.10%), 30 long e 24 short, ordini limite eseguiti 70 su 70, aggiornato 2026-12-29 20:26 UTC
- G1 neutra: acceso, equity 1,035.17 (+3.52%), 36 long e 24 short, ordini limite eseguiti 65 su 67, aggiornato 2026-12-29 20:24 UTC
- Ordini sotto il prezzo, 4 ore: tolta dal paper; valore finale 1,000.00 USDT, 0 monete rimaste in mano, fermo dal 2026-12-29 20:26 UTC
- Ordini sotto il prezzo, 24 ore: tolta dal paper; valore finale 994.37 USDT, 4 monete rimaste in mano, fermo dal 2026-12-29 20:50 UTC
- Gemello sui dati del demo, F5 con la tendenza e il tetto al 50%: acceso, equity 1,033.62 (+3.36%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-29 20:26 UTC
- Gemello sui dati del demo, G1: acceso, equity 1,018.06 (+1.81%), 32 long e 18 short, ordini limite eseguiti 51 su 57, aggiornato 2026-12-29 20:27 UTC
- mercato demo, letture pubbliche: regole: 746 voci, 1.1 s; prezzi mark: 746 voci, 1.1 s; miglior prezzo: 609 voci, 1.1 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.8 s; funding delle ultime 9 ore, tutte le monete: 837 voci in 11 ore diverse, 0.8 s

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 37 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.42% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | +0.00% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.89% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.26% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | -0.02% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.58% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.53% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.55% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.14% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.53% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.18% |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | -0.12% |
| 2026-12-28 | -0.94% | -0.76% | -0.18% | +0.00% | +0.37% |
| 2026-12-29 | +1.88% | +3.45% | -1.57% | +0.00% | -0.38% |

- dal 2026-11-09 (51 giorni): demo +6.54%, paper +4.30%; differenza media al giorno +0.038%, oscillazione 0.726%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.176% (con quelle monete -0.061%), oscillazione 0.408% (con 0.799%); quelle di oggi pesano nel paper G1 il 42.39% lordo del conto (9 monete, elenco nella sezione del demo)

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-28 | +0.430% | +0.256% | +0.015% | +0.103% |
| 2026-12-29 | +0.463% | +0.403% | +0.003% | +0.004% |

- sul demo, dal 2026-11-07 (53 giorni): funding incassato +141.78 USDT, commissioni pagate 4.45 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-28 08:07 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 53, peso 355 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 195
Dal 2026-12-24 00:00 a 2026-12-29 21:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 49 monete su 49

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-24 | 359.91 | 0.1047 | 0.0291% | 55% | 45% | 31 |
| 2026-12-25 | 209.40 | 0.0450 | 0.0215% | 71% | 29% | 36 |
| 2026-12-26 | 178.02 | 0.0480 | 0.0270% | 75% | 25% | 32 |
| 2026-12-27 | 49.39 | 0.0114 | 0.0231% | 90% | 10% | 6 |
| 2026-12-28 | 698.94 | 0.1589 | 0.0227% | 72% | 28% | 66 |
| 2026-12-29 | 131.98 | 0.0300 | 0.0227% | 91% | 9% | 24 |
| 6 giorni | 1,627.63 | 0.3981 | 0.0245% | 71% | 29% | 195 |
- controllo: commissioni dagli incassi 0.3981 USDT, dalle esecuzioni 0.3981 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-24 | +3.7724 | +0.7341 | +0.9968 | +0.8946 | +1.1470 | 51/58 |
| 2026-12-25 | +3.8109 | +0.9166 | +0.9070 | +0.8718 | +1.1154 | 53/60 |
| 2026-12-26 | +4.2211 | +1.0516 | +0.9378 | +0.9566 | +1.2751 | 53/60 |
| 2026-12-27 | +6.3289 | +1.1439 | +2.0721 | +1.5893 | +1.5236 | 54/61 |
| 2026-12-28 | +4.4713 | +1.7757 | +1.0301 | +1.1721 | +0.4934 | 51/60 |
| 2026-12-29 (in corso) | +4.9123 | +0.9960 | +1.4212 | +1.3471 | +1.1480 | 51/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +6.0827 | +1.2905 | +0.9860 | +0.9560 | +2.8502 | — |
| INITUSDT | +3.2616 | +0.9914 | +1.1513 | +1.1189 | +0.0000 | +2.04% |
| BIGTIMEUSDT | +2.7342 | +0.8064 | +1.0154 | +0.9124 | +0.0000 | +4.59% |
| PROMUSDT | +1.5119 | +0.4286 | +0.5904 | +0.4929 | +0.0000 | -8.88% |
| AGTUSDT | +1.2176 | +0.4237 | +0.4311 | +0.3628 | +0.0000 | -3.95% |
| ONEUSDT | +0.8491 | +0.3646 | +0.2390 | +0.2455 | +0.0000 | — |
| LABUSDT | +0.8274 | +0.1024 | +0.1425 | +0.1194 | +0.4631 | -5.95% |
| BARDUSDT | +0.6718 | +0.0606 | +0.1118 | +0.1351 | +0.3642 | +2.82% |
| JCTUSDT | +0.6485 | +0.1776 | +0.0834 | +0.1157 | +0.2718 | — |
| SENTUSDT | +0.6338 | +0.0865 | +0.1398 | +0.1279 | +0.2795 | -8.29% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-24, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-24, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-24, FFUSDT mancante sul demo 6 giorni dal 2026-12-24, LITUSDT mancante sul demo 6 giorni dal 2026-12-24, MMTUSDT mancante sul demo 6 giorni dal 2026-12-24, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-24, ALLOUSDT mancante sul demo 2 giorni dal 2026-12-28, EDENUSDT mancante sul demo 2 giorni dal 2026-12-28
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 9 monete su 60, peso lordo 42.39%: LITUSDT -9.18%, ELSAUSDT -8.52%, PIEVERSEUSDT -6.54%, FFUSDT -6.34%, ALLOUSDT -5.35%, MMTUSDT +3.15%, EVAAUSDT -1.22%, BTWUSDT +1.19%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-29 21:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,060.33 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -12.51/-11.84 · ASTERUSDT -11.70/-11.73 · SKYUSDT -10.82/-10.37 · VVVUSDT -9.57/-9.41 · LITUSDT -9.18/+0.00 · PROMUSDT -8.88/-8.76
- ZROUSDT -8.62/-8.05 · ELSAUSDT -8.52/+0.00 · SENTUSDT -8.29/-8.14 · AVAXUSDT +7.56/+7.28 · ADAUSDT +6.89/+7.00 · 1000SHIBUSDT +6.78/+6.60
- ATOMUSDT +6.62/+6.35 · IDOLUSDT -6.24/-6.59 · PIEVERSEUSDT -6.54/+0.00 · SUIUSDT +6.53/+6.32 · SEIUSDT +6.49/+6.15 · USELESSUSDT -6.47/-6.32
- FFUSDT -6.34/+0.00 · OPUSDT +6.02/+5.80 · XLMUSDT +5.99/+5.79 · LABUSDT -5.95/-5.70 · 1000BONKUSDT +5.91/+5.95 · DOTUSDT +5.64/+5.39
- APTUSDT +5.51/+5.40 · FETUSDT +5.49/+5.15 · ALLOUSDT -5.35/+0.00 · BCHUSDT +5.35/+4.64 · INJUSDT +5.26/+5.28 · TRUMPUSDT +5.14/+4.91
- JUPUSDT +5.06/+4.95 · 1000PEPEUSDT +4.87/+4.98 · AKEUSDT -4.36/-4.82 · BIGTIMEUSDT +4.59/+4.21 · AGTUSDT -3.95/-4.50 · PORTALUSDT -4.46/-4.47
- WLDUSDT +4.27/+4.38 · ONDOUSDT +4.22/+4.01 · MONUSDT +3.97/+4.18 · EIGENUSDT +3.96/+3.88 · GALAUSDT +3.81/+3.67 · RIVERUSDT -3.23/-3.62
- BARDUSDT +2.82/+3.49 · JELLYJELLYUSDT -3.45/-3.41 · WLFIUSDT +3.24/+3.09 · MMTUSDT +3.15/+0.00 · APEUSDT +2.98/+2.88 · ICNTUSDT +1.72/+2.58
- INITUSDT +2.04/+1.87 · POWERUSDT -1.66/-1.23 · EULUSDT +1.62/+1.51 · SKYAIUSDT -1.61/-0.66 · CKBUSDT +1.39/+1.41 · MEMEUSDT +1.31/+1.39
- EVAAUSDT -1.22/+0.00 · STRKUSDT +1.21/+1.16 · BTWUSDT +1.19/+0.00 · FIGHTUSDT -1.07/-0.69 · EDENUSDT +0.89/+0.00 · ATUSDT +0.50/+0.60
- monete: paper 60, demo 51; esposizione lorda paper 300.0%, demo 252.6%; somma delle differenze 55.7% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,060.33 USDT, paper 10,914.69; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-27 00 | +0.1079% | +0.0334% | +0.0745% | 53/60 |
| 2026-12-27 08 | +0.1954% | +0.0575% | +0.1379% | 54/61 |
| 2026-12-27 16 | +0.1499% | +0.0365% | +0.1133% | 54/61 |
| 2026-12-27 altre | +0.1437% | +0.6053% | -0.4616% | 54/162 |
| 2026-12-28 00 | +0.1675% | +0.0454% | +0.1221% | 54/61 |
| 2026-12-28 08 | +0.0971% | +0.0452% | +0.0519% | 51/60 |
| 2026-12-28 16 | +0.1105% | +0.0443% | +0.0662% | 51/60 |
| 2026-12-28 altre | +0.0465% | +0.1122% | -0.0657% | 48/159 |
| 2026-12-29 00 | +0.0939% | +0.0324% | +0.0615% | 51/60 |
| 2026-12-29 08 | +0.1340% | +0.0876% | +0.0464% | 51/60 |
| 2026-12-29 16 | +0.1270% | +0.0363% | +0.0907% | 51/60 |
| 2026-12-29 altre | +0.1083% | +0.2465% | -0.1383% | 48/168 |

- regolamento 2026-12-29 16, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): JELLYJELLYUSDT +0.0308/+0.0051 · INITUSDT +0.0291/— · ICNTUSDT +0.0125/+0.0021 · PROMUSDT +0.0111/+0.0021 · AGTUSDT +0.0079/— · MEMEUSDT +0.0062/— · GALAUSDT +0.0047/+0.0029 · ELSAUSDT +0.0000/+0.0029 · PIEVERSEUSDT +0.0000/+0.0025 · WLFIUSDT +0.0017/+0.0022 · BTWUSDT +0.0000/+0.0022 · EDENUSDT +0.0000/+0.0019 · FETUSDT -0.0005/+0.0017

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
