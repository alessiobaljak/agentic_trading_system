# 0887-27dic-mercato-demo.req

_eseguito: 2026-12-27 09:41 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 63.6s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-27 09:40 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14485 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-27 09:39 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-27 08:57 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,521.52** su $10,000 (+15.22%) · costi $122.92 · funding pagato $-1,285.88
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-27 09:07 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,700.91** su $10,000 (+7.01%) · costi $103.10 · funding pagato $-1,250.19
- posizioni: 34 long, 27 short · ultimo ribilancio 2026-12-27
- ordini limite: 3602 eseguiti su 3686 · tutto a mercato sarebbe costato $197.64 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.8%, ASTERUSDT -10.1%, ONEUSDT -9.4%, VVVUSDT -9.1%, RAYSOLUSDT -8.8%, SKYUSDT -8.3%, PROMUSDT -8.1%, LITUSDT -7.7%, AVAXUSDT +7.5%, ZROUSDT -7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-27 09:12 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,311.67** su $10,000 (+13.12%) · costi $178.55 · funding pagato $-1,300.15
- posizioni: 33 long, 25 short · ultimo ribilancio 2026-12-27
- ordini limite: 3638 eseguiti su 3711 · tutto a mercato sarebbe costato $284.11 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.5%, ONEUSDT -10.7%, VVVUSDT -10.4%, PUMPUSDT -10.0%, SKYUSDT -9.5%, PROMUSDT -9.2%, LITUSDT -8.8%, ARIAUSDT -8.4%, SENTUSDT -7.9%, ELSAUSDT -7.4%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-27 09:17 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,734.28** su $10,000 (+7.34%) · costi $147.13 · funding pagato $-1,252.72
- posizioni: 34 long, 27 short · ultimo ribilancio 2026-12-27
- ordini limite: 3502 eseguiti su 3578 · tutto a mercato sarebbe costato $189.11 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.4%, ASTERUSDT -9.8%, ONEUSDT -9.0%, VVVUSDT -8.8%, RAYSOLUSDT -8.5%, SKYUSDT -8.0%, AVAXUSDT +7.8%, PROMUSDT -7.8%, LITUSDT -7.5%, ZROUSDT -7.3%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $9,930.66 (-0.69%), 14 long e 12 short, ultimo cambio 2026-12-27
- G1 con la tendenza a metà: acceso, equity $9,725.78 (-2.74%), 34 long e 27 short, ultimo cambio 2026-12-27
- F5 con la tendenza: acceso, equity $9,605.97 (-3.94%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,612.01 (-3.88%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,598.93 (-4.01%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-27 09:29 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-27 09:12 UTC)
- equity: **$1,066.72** su $1,000.00 (+6.67%) · posizioni 32 long, 22 short · ordini limite eseguiti 1392 su 1468 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,414.62
- ultima decisione 2026-12-27: 6 ordini, eseguiti a limite 6, a mercato 0; sotto il minimo 48 variazioni (9.3% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.20%, ELSAUSDT -6.48%, EVAAUSDT -0.98%, FFUSDT -5.72%, LITUSDT -7.73%, MMTUSDT +2.60%, PIEVERSEUSDT -5.70%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.48% dal massimo
- margine (2026-12-27 09:12 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-27 09:12 UTC): 54 monete, scarto totale 9.4% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-27 09:01 UTC)
- equity: **$993.36** (-0.66%) · posizioni 12 long, 9 short
- avvio: 2026-12-25 18:36 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## Conti paper come il demo (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- mercato demo, letture pubbliche: regole: 746 voci, 1.1 s; prezzi mark: 746 voci, 1.0 s; miglior prezzo: 609 voci, 1.0 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.7 s; funding delle ultime 9 ore, tutte le monete: 837 voci in 9 ore diverse, 0.8 s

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
| 2026-12-27 | +1.48% | +1.18% | +0.30% | +0.00% | +0.27% |

- dal 2026-11-09 (49 giorni): demo +7.19%, paper +2.26%; differenza media al giorno +0.093%, oscillazione 0.696%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.206% (con quelle monete +0.114%), oscillazione 0.399% (con 0.736%); quelle di oggi pesano nel paper G1 il 30.40% lordo del conto (7 monete, elenco nella sezione del demo)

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
| 2026-12-27 | +0.350% | +0.412% | +0.001% | +0.002% |

- sul demo, dal 2026-11-07 (51 giorni): funding incassato +129.80 USDT, commissioni pagate 4.26 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-25 18:36 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 47, peso 325 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 60
Dal 2026-12-22 00:00 a 2026-12-27 09:40 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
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
| 2026-12-27 (in corso) | +3.7369 | +1.1439 | +2.0721 | +0.0000 | +0.5209 | 54/61 |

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
Letto il 2026-12-27 09:41 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,066.72 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -10.78/-10.44 · ASTERUSDT -10.12/-10.06 · ONEUSDT -9.36/-9.09 · VVVUSDT -9.12/-8.91 · RAYSOLUSDT -8.76/-8.72 · SKYUSDT -8.32/-8.45
- PROMUSDT -8.06/-8.06 · ARIAUSDT -7.42/-7.86 · LITUSDT -7.73/+0.00 · AVAXUSDT +7.55/+7.60 · ZROUSDT -7.54/-7.02 · ADAUSDT +6.93/+7.23
- 1000LUNCUSDT +6.82/+7.20 · SENTUSDT -6.93/-7.11 · BIGTIMEUSDT +5.48/+7.09 · 1000SHIBUSDT +6.69/+6.84 · SUIUSDT +6.51/+6.63 · ATOMUSDT +6.54/+6.60
- ELSAUSDT -6.48/+0.00 · SEIUSDT +6.47/+6.38 · 1000BONKUSDT +5.81/+6.14 · XLMUSDT +6.00/+6.12 · OPUSDT +5.92/+6.00 · USELESSUSDT -5.75/-5.70
- FFUSDT -5.72/+0.00 · PIEVERSEUSDT -5.70/+0.00 · APTUSDT +5.46/+5.68 · DOTUSDT +5.60/+5.63 · INJUSDT +5.25/+5.56 · IDOLUSDT -5.07/-5.47
- BCHUSDT +5.34/+4.82 · FETUSDT +5.31/+4.85 · LABUSDT -5.01/-5.18 · JUPUSDT +4.93/+5.18 · 1000PEPEUSDT +4.82/+5.04 · TRUMPUSDT +4.62/+4.87
- WLDUSDT +4.28/+4.68 · ONDOUSDT +4.22/+4.22 · EIGENUSDT +3.92/+4.15 · MONUSDT +3.94/+4.13 · AKEUSDT -3.58/-3.89 · JCTUSDT -3.82/-3.67
- ALGOUSDT +3.15/+3.50 · AGTUSDT -3.36/-3.29 · ACEUSDT +3.09/+2.99 · BARDUSDT +2.81/+3.06 · RIVERUSDT -2.79/-2.77 · BULLAUSDT -2.68/-2.70
- MMTUSDT +2.60/+0.00 · WLFIUSDT +2.10/+2.13 · ICNTUSDT +1.78/+1.64 · INITUSDT +1.76/+1.28 · CKBUSDT +1.39/+1.52 · SKYAIUSDT -1.45/-1.48
- POWERUSDT -1.44/-1.36 · STRKUSDT +1.22/+1.28 · BTWUSDT +1.20/+0.00 · PORTALUSDT -1.09/-1.08 · EVAAUSDT -0.98/+0.00 · FIGHTUSDT -0.93/-0.69
- ATUSDT +0.50/+0.69
- monete: paper 61, demo 54; esposizione lorda paper 300.0%, demo 273.7%; somma delle differenze 42.3% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,066.72 USDT, paper 10,700.91; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-25 00 | +0.0859% | +0.0308% | +0.0551% | 51/58 |
| 2026-12-25 08 | +0.0850% | +0.0106% | +0.0744% | 53/60 |
| 2026-12-25 16 | +0.0817% | +0.0148% | +0.0669% | 53/60 |
| 2026-12-25 altre | +0.1046% | +0.1505% | -0.0459% | 54/146 |
| 2026-12-26 00 | +0.0986% | +0.0174% | +0.0812% | 53/60 |
| 2026-12-26 08 | +0.0879% | +0.0259% | +0.0620% | 53/60 |
| 2026-12-26 16 | +0.0897% | +0.0249% | +0.0648% | 53/60 |
| 2026-12-26 altre | +0.1195% | +0.1046% | +0.0150% | 51/144 |
| 2026-12-27 00 | +0.1072% | +0.0341% | +0.0731% | 53/60 |
| 2026-12-27 08 | +0.1942% | +0.0586% | +0.1356% | 54/61 |
| 2026-12-27 altre | +0.0488% | +0.3192% | -0.2704% | 18/54 |

- regolamento 2026-12-27 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BIGTIMEUSDT +0.0790/+0.0213 · ARIAUSDT +0.0261/+0.0023 · INITUSDT +0.0194/— · PROMUSDT +0.0173/+0.0070 · AGTUSDT +0.0085/+0.0013 · BARDUSDT +0.0051/+0.0044 · FETUSDT +0.0002/+0.0030 · 1000PEPEUSDT +0.0026/+0.0024 · ADAUSDT +0.0021/+0.0022 · IDOLUSDT +0.0003/+0.0017 · DOTUSDT +0.0010/+0.0013

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
