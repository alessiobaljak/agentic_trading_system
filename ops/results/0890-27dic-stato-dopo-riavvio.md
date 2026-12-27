# 0890-27dic-stato-dopo-riavvio.req

_eseguito: 2026-12-27 17:29 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 63.3s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-27 17:28 UTC_
- macchina: disco / libero 59G su 75G (usato 20%) · memoria disponibile 14684 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-27 17:27 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-27 17:00 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,365.58** su $10,000 (+13.66%) · costi $122.92 · funding pagato $-1,304.19
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-27 17:10 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,538.76** su $10,000 (+5.39%) · costi $103.10 · funding pagato $-1,271.13
- posizioni: 34 long, 27 short · ultimo ribilancio 2026-12-27
- ordini limite: 3602 eseguiti su 3686 · tutto a mercato sarebbe costato $197.64 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.8%, ASTERUSDT -10.1%, ONEUSDT -9.4%, VVVUSDT -9.1%, RAYSOLUSDT -8.8%, SKYUSDT -8.3%, PROMUSDT -8.1%, LITUSDT -7.7%, AVAXUSDT +7.5%, ZROUSDT -7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-27 17:15 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,044.73** su $10,000 (+10.45%) · costi $178.55 · funding pagato $-1,323.54
- posizioni: 33 long, 25 short · ultimo ribilancio 2026-12-27
- ordini limite: 3638 eseguiti su 3711 · tutto a mercato sarebbe costato $284.11 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.5%, ONEUSDT -10.7%, VVVUSDT -10.4%, PUMPUSDT -10.0%, SKYUSDT -9.5%, PROMUSDT -9.2%, LITUSDT -8.8%, ARIAUSDT -8.4%, SENTUSDT -7.9%, ELSAUSDT -7.4%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-27 17:19 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,546.41** su $10,000 (+5.46%) · costi $147.13 · funding pagato $-1,273.94
- posizioni: 34 long, 27 short · ultimo ribilancio 2026-12-27
- ordini limite: 3502 eseguiti su 3578 · tutto a mercato sarebbe costato $189.11 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.4%, ASTERUSDT -9.8%, ONEUSDT -9.0%, VVVUSDT -8.8%, RAYSOLUSDT -8.5%, SKYUSDT -8.0%, AVAXUSDT +7.8%, PROMUSDT -7.8%, LITUSDT -7.5%, ZROUSDT -7.3%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $9,664.68 (-3.35%), 14 long e 12 short, ultimo cambio 2026-12-27
- G1 con la tendenza a metà: acceso, equity $9,538.19 (-4.62%), 34 long e 27 short, ultimo cambio 2026-12-27
- F5 con la tendenza: acceso, equity $9,382.60 (-6.17%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,383.34 (-6.17%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,380.34 (-6.20%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-27 16:31 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-27 17:14 UTC)
- equity: **$1,051.93** su $1,000.00 (+5.19%) · posizioni 32 long, 22 short · ordini limite eseguiti 1392 su 1468 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,399.83
- ultima decisione 2026-12-27: 6 ordini, eseguiti a limite 6, a mercato 0; sotto il minimo 48 variazioni (9.3% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.20%, ELSAUSDT -6.48%, EVAAUSDT -0.98%, FFUSDT -5.72%, LITUSDT -7.73%, MMTUSDT +2.60%, PIEVERSEUSDT -5.70%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -5.80% dal massimo
- margine (2026-12-27 17:14 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-27 17:14 UTC): 54 monete, scarto totale 9.5% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-27 17:03 UTC)
- equity: **$968.11** (-3.19%) · posizioni 12 long, 9 short
- avvio: 2026-12-27 17:25 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## Conti paper come il demo (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:25 UTC
- F5 con la tendenza: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:25 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:25 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:25 UTC
- G1: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:26 UTC
- G1 con la tendenza: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:26 UTC
- G1 con la tendenza a metà: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:26 UTC
- G11: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:26 UTC
- G1 neutra: acceso, equity 5,000.00 (+0.00%), 0 long e 0 short, ordini limite eseguiti 0 su 0, aggiornato 2026-12-27 17:26 UTC
- mercato demo, letture pubbliche: regole: 746 voci, 1.0 s; prezzi mark: 746 voci, 1.0 s; miglior prezzo: 609 voci, 1.0 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.7 s; funding delle ultime 9 ore, tutte le monete: 837 voci in 10 ore diverse, 0.8 s

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 35 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.31% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.76% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.37% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.09% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.95% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.13% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | -0.03% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.36% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.32% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.43% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | +0.03% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.63% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.20% |
| 2026-12-27 | +0.07% | -0.35% | +0.42% | +0.00% | -0.04% |

- dal 2026-11-09 (49 giorni): demo +5.70%, paper +0.71%; differenza media al giorno +0.095%, oscillazione 0.697%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.183% (con quelle monete +0.123%), oscillazione 0.404% (con 0.739%); quelle di oggi pesano nel paper G1 il 30.40% lordo del conto (7 monete, elenco nella sezione del demo)

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-14 | +0.267% | +0.200% | +0.024% | +0.057% |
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
| 2026-12-27 | +0.553% | +0.617% | +0.001% | +0.002% |

- sul demo, dal 2026-11-07 (51 giorni): funding incassato +131.88 USDT, commissioni pagate 4.26 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-27 17:25 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 47, peso 325 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 371
Dal 2026-12-22 00:00 a 2026-12-27 17:28 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 43 monete su 43

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-22 | 279.28 | 0.0785 | 0.0281% | 73% | 27% | 25 |
| 2026-12-23 | 368.53 | 0.0789 | 0.0214% | 94% | 6% | 19 |
| 2026-12-24 | 372.66 | 0.1047 | 0.0281% | 57% | 43% | 34 |
| 2026-12-25 | 133.67 | 0.0450 | 0.0337% | 54% | 46% | 21 |
| 2026-12-26 | 172.53 | 0.0480 | 0.0278% | 74% | 26% | 30 |
| 2026-12-27 | 49.39 | 0.0114 | 0.0231% | 90% | 10% | 6 |
| 6 giorni | 1,376.06 | 0.3666 | 0.0266% | 73% | 27% | 135 |
- controllo: commissioni dagli incassi 0.3666 USDT, dalle esecuzioni 0.3666 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-22 | +3.7763 | +1.0042 | +1.0009 | +1.0888 | +0.6825 | 53/60 |
| 2026-12-23 | +2.9555 | +0.7321 | +0.5853 | +0.6425 | +0.9956 | 53/60 |
| 2026-12-24 | +3.7724 | +0.7341 | +0.9968 | +0.8946 | +1.1470 | 51/58 |
| 2026-12-25 | +3.8109 | +0.9166 | +0.9070 | +0.8718 | +1.1154 | 53/60 |
| 2026-12-26 | +4.2211 | +1.0516 | +0.9378 | +0.9566 | +1.2751 | 53/60 |
| 2026-12-27 (in corso) | +5.8183 | +1.1439 | +2.0721 | +1.5893 | +1.0130 | 54/61 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +5.2012 | +0.8160 | +0.8492 | +0.9788 | +2.5572 | -7.42% |
| INITUSDT | +2.9705 | +0.9646 | +1.0047 | +1.0012 | +0.0000 | +1.76% |
| AGTUSDT | +1.2637 | +0.5293 | +0.3718 | +0.3625 | +0.0000 | -3.36% |
| PROMUSDT | +1.2596 | +0.3007 | +0.5526 | +0.4062 | +0.0000 | -8.06% |
| ONEUSDT | +0.8903 | +0.3296 | +0.2378 | +0.3229 | +0.0000 | -9.36% |
| JCTUSDT | +0.8764 | +0.1331 | +0.1736 | +0.1637 | +0.4060 | -3.82% |
| IDOLUSDT | +0.7907 | +0.1197 | +0.0949 | +0.0934 | +0.4826 | -5.07% |
| BARDUSDT | +0.7801 | +0.1457 | +0.0995 | +0.1820 | +0.3529 | +2.81% |
| LABUSDT | +0.5908 | +0.1160 | +0.0697 | +0.1021 | +0.3031 | -5.01% |
| AKEUSDT | +0.5438 | +0.1467 | +0.0963 | +0.0374 | +0.2633 | -3.58% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-22, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-22, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-22, FFUSDT mancante sul demo 6 giorni dal 2026-12-22, LITUSDT mancante sul demo 6 giorni dal 2026-12-22, MMTUSDT mancante sul demo 6 giorni dal 2026-12-22, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-22
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 7 monete su 61, peso lordo 30.40%: LITUSDT -7.73%, ELSAUSDT -6.48%, FFUSDT -5.72%, PIEVERSEUSDT -5.70%, MMTUSDT +2.60%, BTWUSDT +1.20%, EVAAUSDT -0.98%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-27 17:28 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,051.93 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -10.78/-10.59 · ASTERUSDT -10.12/-10.19 · ONEUSDT -9.36/-9.17 · VVVUSDT -9.12/-8.74 · RAYSOLUSDT -8.76/-8.82 · SKYUSDT -8.32/-8.58
- PROMUSDT -8.06/-8.44 · ARIAUSDT -7.42/-7.98 · LITUSDT -7.73/+0.00 · AVAXUSDT +7.55/+7.68 · ZROUSDT -7.54/-7.07 · 1000LUNCUSDT +6.82/+7.25
- ADAUSDT +6.93/+7.23 · SENTUSDT -6.93/-7.10 · 1000SHIBUSDT +6.69/+7.02 · SUIUSDT +6.51/+6.70 · ATOMUSDT +6.54/+6.67 · BIGTIMEUSDT +5.48/+6.53
- ELSAUSDT -6.48/+0.00 · SEIUSDT +6.47/+6.44 · 1000BONKUSDT +5.81/+6.19 · XLMUSDT +6.00/+6.11 · OPUSDT +5.92/+6.04 · USELESSUSDT -5.75/-5.63
- FFUSDT -5.72/+0.00 · APTUSDT +5.46/+5.71 · PIEVERSEUSDT -5.70/+0.00 · DOTUSDT +5.60/+5.63 · INJUSDT +5.25/+5.58 · IDOLUSDT -5.07/-5.48
- BCHUSDT +5.34/+4.93 · FETUSDT +5.31/+4.90 · JUPUSDT +4.93/+5.23 · 1000PEPEUSDT +4.82/+5.11 · LABUSDT -5.01/-5.09 · TRUMPUSDT +4.62/+4.91
- WLDUSDT +4.28/+4.73 · ONDOUSDT +4.22/+4.26 · EIGENUSDT +3.92/+4.17 · MONUSDT +3.94/+4.16 · AKEUSDT -3.58/-3.93 · JCTUSDT -3.82/-3.76
- ALGOUSDT +3.15/+3.46 · AGTUSDT -3.36/-3.38 · ACEUSDT +3.09/+3.01 · BARDUSDT +2.81/+3.06 · RIVERUSDT -2.79/-2.97 · BULLAUSDT -2.68/-2.76
- MMTUSDT +2.60/+0.00 · WLFIUSDT +2.10/+2.18 · ICNTUSDT +1.78/+1.55 · INITUSDT +1.76/+1.28 · CKBUSDT +1.39/+1.53 · SKYAIUSDT -1.45/-1.38
- POWERUSDT -1.44/-1.36 · STRKUSDT +1.22/+1.24 · BTWUSDT +1.20/+0.00 · PORTALUSDT -1.09/-1.09 · EVAAUSDT -0.98/+0.00 · FIGHTUSDT -0.93/-0.68
- ATUSDT +0.50/+0.67
- monete: paper 61, demo 54; esposizione lorda paper 300.0%, demo 275.3%; somma delle differenze 43.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,051.93 USDT, paper 10,538.76; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-25 00 | +0.0871% | +0.0313% | +0.0559% | 51/58 |
| 2026-12-25 08 | +0.0862% | +0.0108% | +0.0754% | 53/60 |
| 2026-12-25 16 | +0.0829% | +0.0150% | +0.0679% | 53/60 |
| 2026-12-25 altre | +0.1060% | +0.1528% | -0.0468% | 54/146 |
| 2026-12-26 00 | +0.1000% | +0.0176% | +0.0823% | 53/60 |
| 2026-12-26 08 | +0.0892% | +0.0263% | +0.0629% | 53/60 |
| 2026-12-26 16 | +0.0909% | +0.0253% | +0.0657% | 53/60 |
| 2026-12-26 altre | +0.1212% | +0.1062% | +0.0150% | 51/144 |
| 2026-12-27 00 | +0.1087% | +0.0346% | +0.0741% | 53/60 |
| 2026-12-27 08 | +0.1970% | +0.0595% | +0.1375% | 54/61 |
| 2026-12-27 16 | +0.1511% | +0.0378% | +0.1132% | 54/61 |
| 2026-12-27 altre | +0.0963% | +0.4850% | -0.3887% | 36/109 |

- regolamento 2026-12-27 16, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BIGTIMEUSDT +0.0734/+0.0091 · ARIAUSDT +0.0225/+0.0050 · INITUSDT +0.0189/— · AGTUSDT +0.0072/— · PIEVERSEUSDT +0.0000/+0.0032 · BARDUSDT +0.0021/+0.0031 · SENTUSDT +0.0029/— · LABUSDT +0.0029/— · 1000PEPEUSDT +0.0017/+0.0025 · IDOLUSDT +0.0017/+0.0022 · ADAUSDT +0.0008/+0.0019 · RIVERUSDT +0.0017/+0.0012 · FETUSDT -0.0005/+0.0013 · WLFIUSDT +0.0006/+0.0011

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
