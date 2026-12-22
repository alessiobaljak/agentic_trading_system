# 0866-22dic-stato-ribilancio.req

_eseguito: 2026-12-22 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 65.8s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-22 04:21 UTC_
- macchina: disco / libero 59G su 75G (usato 18%) · memoria disponibile 14539 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-22 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-22 04:19 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,726.52** su $10,000 (+17.27%) · costi $122.92 · funding pagato $-1,132.84
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-22 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,939.51** su $10,000 (+9.40%) · costi $95.81 · funding pagato $-1,094.07
- posizioni: 31 long, 29 short · ultimo ribilancio 2026-12-22
- ordini limite: 3306 eseguiti su 3382 · tutto a mercato sarebbe costato $185.35 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -11.4%, ETHFIUSDT -9.6%, ASTERUSDT -9.0%, LDOUSDT -9.0%, AEROUSDT -8.9%, AVAXUSDT +8.5%, ADAUSDT +8.0%, RAYSOLUSDT -7.9%, 1000SHIBUSDT +7.7%, OPUSDT +7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-22 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,708.61** su $10,000 (+17.09%) · costi $146.31 · funding pagato $-1,118.95
- posizioni: 30 long, 30 short · ultimo ribilancio 2026-12-22
- ordini limite: 3368 eseguiti su 3414 · tutto a mercato sarebbe costato $261.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -9.8%, ASTERUSDT -9.2%, LDOUSDT -9.1%, 1000SHIBUSDT +8.4%, PUMPUSDT -8.4%, OPUSDT +8.3%, RAYSOLUSDT -8.0%, SUIUSDT +8.0%, ATOMUSDT +7.8%, 1000LUNCUSDT +7.7%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-22 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,926.90** su $10,000 (+9.27%) · costi $114.57 · funding pagato $-1,095.06
- posizioni: 31 long, 29 short · ultimo ribilancio 2026-12-22
- ordini limite: 3224 eseguiti su 3274 · tutto a mercato sarebbe costato $177.24 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -11.2%, ETHFIUSDT -9.4%, ASTERUSDT -8.8%, LDOUSDT -8.8%, AEROUSDT -8.7%, AVAXUSDT +8.7%, ADAUSDT +8.1%, 1000SHIBUSDT +7.8%, RAYSOLUSDT -7.8%, OPUSDT +7.6%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $9,916.24 (-0.84%), 8 long e 16 short, ultimo cambio 2026-12-22
- G1 con la tendenza a metà: acceso, equity $9,863.28 (-1.37%), 31 long e 29 short, ultimo cambio 2026-12-22
- F5 con la tendenza: acceso, equity $9,554.56 (-4.45%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,553.29 (-4.47%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,555.33 (-4.45%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-22 03:43 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-22 03:30 UTC)
- equity: **$1,064.61** su $1,000.00 (+6.46%) · posizioni 29 long, 24 short · ordini limite eseguiti 1312 su 1386 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,412.52
- ultima decisione 2026-12-22: 8 ordini, eseguiti a limite 7, a mercato 1; sotto il minimo 46 variazioni (9.6% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.46%, ELSAUSDT -4.04%, EVAAUSDT -0.85%, FFUSDT -5.16%, LITUSDT -7.41%, MMTUSDT +1.98%, PIEVERSEUSDT -4.72%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.66% dal massimo
- margine (2026-12-22 03:30 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-22 03:30 UTC): 53 monete, scarto totale 9.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-22 03:22 UTC)
- equity: **$951.77** (-4.82%) · posizioni 12 long, 9 short
- avvio: 2026-12-20 13:01 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 30 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.45% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.61% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.27% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.30% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.36% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.45% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.68% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.39% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.25% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.94% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | -0.07% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | +0.03% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.15% |
| 2026-12-22 | -0.24% | -0.14% | -0.10% | +0.00% | +0.26% |

- dal 2026-11-09 (44 giorni): demo +6.97%, paper +4.54%; differenza media al giorno +0.049%, oscillazione 0.698%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.019% (con quelle monete -0.040%), oscillazione 0.574% (con 0.631%); quelle di oggi pesano nel paper G1 il 25.62% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-09 | +0.273% | +0.167% | +0.003% | +0.016% |
| 2026-12-10 | +0.304% | +0.133% | +0.012% | +0.020% |
| 2026-12-11 | +0.451% | +0.514% | +0.004% | +0.003% |
| 2026-12-12 | +0.543% | +0.337% | +0.004% | +0.033% |
| 2026-12-13 | +0.453% | +0.308% | +0.003% | +0.029% |
| 2026-12-14 | +0.267% | +0.200% | +0.024% | +0.057% |
| 2026-12-15 | +0.295% | +0.213% | +0.006% | +0.069% |
| 2026-12-16 | +0.397% | +0.535% | +0.005% | +0.010% |
| 2026-12-17 | +0.365% | +0.203% | +0.006% | +0.009% |
| 2026-12-18 | +0.301% | +0.142% | +0.005% | +0.008% |
| 2026-12-19 | +0.235% | +0.160% | +0.005% | +0.049% |
| 2026-12-20 | +0.340% | +0.167% | +0.003% | +0.007% |
| 2026-12-21 | +0.322% | +0.324% | +0.026% | +0.021% |
| 2026-12-22 | +0.094% | +0.110% | +0.007% | +0.009% |

- sul demo, dal 2026-11-07 (46 giorni): funding incassato +108.53 USDT, commissioni pagate 3.97 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-20 12:49 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 55, peso 365 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 175
Dal 2026-12-17 00:00 a 2026-12-22 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 51 monete su 51

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-17 | 270.26 | 0.0658 | 0.0243% | 84% | 16% | 46 |
| 2026-12-18 | 248.68 | 0.0573 | 0.0231% | 82% | 18% | 29 |
| 2026-12-19 | 239.73 | 0.0598 | 0.0250% | 77% | 23% | 41 |
| 2026-12-20 | 150.74 | 0.0328 | 0.0218% | 81% | 19% | 19 |
| 2026-12-21 | 891.29 | 0.2722 | 0.0305% | 63% | 37% | 106 |
| 2026-12-22 | 279.28 | 0.0785 | 0.0281% | 73% | 27% | 25 |
| 6 giorni | 2,079.99 | 0.5665 | 0.0272% | 72% | 28% | 266 |
- controllo: commissioni dagli incassi 0.5665 USDT, dalle esecuzioni 0.5665 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-17 | +3.9167 | +1.1050 | +0.8981 | +0.5402 | +1.3734 | 52/57 |
| 2026-12-18 | +3.2274 | +0.6609 | +0.6849 | +0.6749 | +1.2067 | 50/55 |
| 2026-12-19 | +2.5551 | +0.4699 | +0.4847 | +0.4367 | +1.1637 | 51/55 |
| 2026-12-20 | +3.6603 | +0.6792 | +0.6936 | +0.7547 | +1.5327 | 51/55 |
| 2026-12-21 | +3.4373 | +0.8216 | +0.9020 | +0.8834 | +0.8304 | 51/58 |
| 2026-12-22 (in corso) | +1.2551 | +1.0042 | +0.0000 | +0.0000 | +0.2509 | —/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +4.1780 | +1.0999 | +0.6840 | +0.5434 | +1.8507 | +3.14% |
| ARIAUSDT | +4.0583 | +0.7979 | +0.6463 | +0.6022 | +2.0119 | -5.54% |
| AGTUSDT | +1.3561 | +0.4558 | +0.3616 | +0.5388 | +0.0000 | -3.03% |
| JCTUSDT | +1.2320 | +0.2256 | +0.1605 | +0.1765 | +0.6693 | -3.50% |
| LABUSDT | +0.9355 | +0.1893 | +0.1806 | +0.1239 | +0.4417 | -4.63% |
| PROMUSDT | +0.7305 | +0.3261 | +0.2219 | +0.1825 | +0.0000 | -6.34% |
| SOPHUSDT | +0.6714 | +0.2569 | +0.2049 | +0.2096 | +0.0000 | — |
| INITUSDT | -0.6425 | -0.5045 | -0.0675 | -0.0705 | +0.0000 | +1.54% |
| IDOLUSDT | +0.5993 | +0.0791 | +0.1214 | +0.1155 | +0.2834 | -3.30% |
| ATOMUSDT | +0.4528 | +0.1435 | +0.1533 | +0.1560 | +0.0000 | +7.10% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-17, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-17, LITUSDT mancante sul demo 6 giorni dal 2026-12-17, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-17, MMTUSDT mancante sul demo 4 giorni dal 2026-12-17, BTWUSDT mancante sul demo 2 giorni dal 2026-12-21, FFUSDT mancante sul demo 2 giorni dal 2026-12-21
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-22 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,064.61 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -11.37/-11.85 · ETHFIUSDT -9.59/-9.27 · ASTERUSDT -9.00/-9.54 · LDOUSDT -8.97/-9.08 · AEROUSDT -8.89/-9.05 · AVAXUSDT +8.54/+8.64
- ADAUSDT +7.95/+8.23 · RAYSOLUSDT -7.90/-8.07 · 1000SHIBUSDT +7.66/+7.97 · OPUSDT +7.50/+7.61 · SUIUSDT +7.28/+7.53 · LITUSDT -7.41/+0.00
- ATOMUSDT +7.10/+6.86 · SKYUSDT -7.06/-7.08 · XLMUSDT +6.81/+7.05 · 1000LUNCUSDT +6.98/+6.65 · VVVUSDT -6.72/-6.89 · ZROUSDT -6.55/-6.85
- 1000BONKUSDT +6.44/+6.59 · PROMUSDT -6.34/-6.52 · DOTUSDT +6.25/+6.41 · APTUSDT +6.03/+6.20 · INJUSDT +5.70/+6.07 · BCHUSDT +6.04/+4.71
- SEIUSDT +5.85/+6.03 · 1000PEPEUSDT +5.52/+5.72 · FETUSDT +5.53/+5.71 · ARIAUSDT -5.54/-5.62 · ONDOUSDT +4.91/+5.50 · XPLUSDT -5.46/-5.48
- TRUMPUSDT +5.11/+5.18 · FFUSDT -5.16/+0.00 · USELESSUSDT -5.15/-5.04 · WLDUSDT +4.87/+5.10 · LABUSDT -4.63/-4.78 · PIEVERSEUSDT -4.72/+0.00
- EIGENUSDT +4.40/+4.29 · ELSAUSDT -4.04/+0.00 · ALGOUSDT +3.67/+3.59 · JCTUSDT -3.50/-3.59 · ICNTUSDT -3.37/-3.42 · ACEUSDT +3.39/+3.03
- SKYAIUSDT -2.21/-3.34 · IDOLUSDT -3.30/-3.17 · BARDUSDT +3.14/+2.78 · AGTUSDT -3.03/-2.98 · AKEUSDT -2.79/-2.96 · RIVERUSDT -2.53/-2.65
- WLFIUSDT +2.40/+2.05 · BIGTIMEUSDT +2.39/+2.37 · BULLAUSDT -1.77/-2.04 · MMTUSDT +1.98/+0.00 · CKBUSDT +1.57/+1.47 · INITUSDT +1.54/+1.12
- BTWUSDT +1.46/+0.00 · POWERUSDT -1.32/-1.45 · STRKUSDT +1.40/+1.35 · FIGHTUSDT -0.85/-0.93 · EVAAUSDT -0.85/+0.00 · ATUSDT +0.57/+0.59
- monete: paper 60, demo 53; esposizione lorda paper 300.0%, demo 278.0%; somma delle differenze 38.0% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,064.61 USDT, paper 10,939.51; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-20 00 | +0.0638% | -0.0162% | +0.0800% | 51/55 |
| 2026-12-20 08 | +0.0652% | +0.0091% | +0.0560% | 51/55 |
| 2026-12-20 16 | +0.0709% | +0.0239% | +0.0470% | 51/55 |
| 2026-12-20 altre | +0.1440% | +0.1512% | -0.0073% | 45/132 |
| 2026-12-21 00 | +0.0772% | +0.0336% | +0.0436% | 51/55 |
| 2026-12-21 08 | +0.0847% | +0.0544% | +0.0303% | 51/58 |
| 2026-12-21 16 | +0.0830% | +0.0411% | +0.0419% | 51/58 |
| 2026-12-21 altre | +0.0780% | +0.1957% | -0.1177% | 48/159 |
| 2026-12-22 00 | +0.0943% | +0.0410% | +0.0533% | 51/58 |
| 2026-12-22 altre | +0.0236% | +0.0691% | -0.0455% | 17/47 |

- regolamento 2026-12-22 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT +0.0173/+0.0049 · AGTUSDT +0.0167/+0.0034 · ATOMUSDT +0.0070/+0.0025 · ARIAUSDT +0.0067/— · BIGTIMEUSDT +0.0063/+0.0027 · BARDUSDT +0.0051/+0.0013 · ONDOUSDT +0.0045/+0.0029 · TRUMPUSDT +0.0045/+0.0033 · 1000SHIBUSDT +0.0024/+0.0017 · LABUSDT +0.0023/+0.0013 · MMTUSDT +0.0000/+0.0015

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
