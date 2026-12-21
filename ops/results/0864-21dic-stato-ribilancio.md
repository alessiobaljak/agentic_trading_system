# 0864-21dic-stato-ribilancio.req

_eseguito: 2026-12-21 04:23 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 66.9s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-21 04:22 UTC_
- macchina: disco / libero 60G su 75G (usato 18%) · memoria disponibile 14636 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-21 04:22 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-21 04:06 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,028.33** su $10,000 (+20.28%) · costi $122.92 · funding pagato $-1,083.45
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-21 04:10 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,138.55** su $10,000 (+11.39%) · costi $94.84 · funding pagato $-1,054.59
- posizioni: 30 long, 28 short · ultimo ribilancio 2026-12-21
- ordini limite: 3246 eseguiti su 3321 · tutto a mercato sarebbe costato $182.90 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.0%, ETHFIUSDT -9.8%, AEROUSDT -9.5%, LDOUSDT -9.5%, ASTERUSDT -9.3%, AVAXUSDT +9.1%, ADAUSDT +8.5%, RAYSOLUSDT -8.2%, 1000SHIBUSDT +8.0%, LITUSDT -7.8%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-21 04:16 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,883.69** su $10,000 (+18.84%) · costi $144.92 · funding pagato $-1,074.47
- posizioni: 30 long, 28 short · ultimo ribilancio 2026-12-21
- ordini limite: 3305 eseguiti su 3351 · tutto a mercato sarebbe costato $256.49 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.0%, LDOUSDT -9.6%, ASTERUSDT -9.5%, PUMPUSDT -9.0%, RAYSOLUSDT -8.4%, VIRTUALUSDT -8.3%, OPUSDT +8.2%, SUIUSDT +8.1%, LITUSDT -7.9%, ATOMUSDT +7.7%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-21 04:20 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,101.48** su $10,000 (+11.01%) · costi $109.01 · funding pagato $-1,055.19
- posizioni: 30 long, 28 short · ultimo ribilancio 2026-12-21
- ordini limite: 3165 eseguiti su 3213 · tutto a mercato sarebbe costato $174.77 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -11.9%, ETHFIUSDT -9.7%, AEROUSDT -9.4%, LDOUSDT -9.4%, ASTERUSDT -9.3%, AVAXUSDT +9.1%, ADAUSDT +8.5%, RAYSOLUSDT -8.2%, 1000SHIBUSDT +8.0%, SUIUSDT +7.8%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,447.41 (+4.47%), 15 long e 12 short, ultimo cambio 2026-12-21
- G1 con la tendenza a metà: acceso, equity $10,126.12 (+1.26%), 30 long e 28 short, ultimo cambio 2026-12-21
- F5 con la tendenza: acceso, equity $10,145.89 (+1.46%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $10,147.37 (+1.47%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $10,152.29 (+1.52%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-21 03:37 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-21 03:25 UTC)
- equity: **$1,091.78** su $1,000.00 (+9.18%) · posizioni 28 long, 23 short · ordini limite eseguiti 1305 su 1378 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,439.69
- ultima decisione 2026-12-21: 42 ordini, eseguiti a limite 40, a mercato 2; sotto il minimo 17 variazioni (5.7% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.53%, ELSAUSDT -4.26%, EVAAUSDT -0.88%, FFUSDT -5.37%, LITUSDT -7.76%, MMTUSDT +1.99%, PIEVERSEUSDT -4.78%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -2.23% dal massimo
- margine (2026-12-21 03:25 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-21 03:25 UTC): 51 monete, scarto totale 5.9% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-21 04:16 UTC)
- equity: **$1,013.32** (+1.33%) · posizioni 12 long, 9 short
- avvio: 2026-12-20 13:01 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 29 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.09% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.46% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.62% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.31% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.30% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.36% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.42% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.66% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.41% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.26% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.92% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | -0.06% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | +0.04% |
| 2026-12-21 | +1.37% | +1.16% | +0.21% | +0.00% | +0.60% |

- dal 2026-11-09 (43 giorni): demo +9.70%, paper +6.44%; differenza media al giorno +0.067%, oscillazione 0.702%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.003% (con quelle monete +0.017%), oscillazione 0.596% (con 0.624%); quelle di oggi pesano nel paper G1 il 26.58% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-08 | +0.278% | +0.133% | +0.024% | +0.048% |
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
| 2026-12-21 | +0.075% | +0.073% | +0.025% | +0.021% |

- sul demo, dal 2026-11-07 (45 giorni): funding incassato +104.91 USDT, commissioni pagate 3.90 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-20 12:49 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 55, peso 365 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 180
Dal 2026-12-16 00:00 a 2026-12-21 04:22 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 51 monete su 51

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-16 | 254.47 | 0.0492 | 0.0193% | 98% | 2% | 49 |
| 2026-12-17 | 270.26 | 0.0658 | 0.0243% | 84% | 16% | 46 |
| 2026-12-18 | 248.68 | 0.0573 | 0.0231% | 82% | 18% | 29 |
| 2026-12-19 | 239.73 | 0.0598 | 0.0250% | 77% | 23% | 41 |
| 2026-12-20 | 150.74 | 0.0328 | 0.0218% | 81% | 19% | 19 |
| 2026-12-21 | 891.29 | 0.2722 | 0.0305% | 63% | 37% | 106 |
| 6 giorni | 2,055.17 | 0.5373 | 0.0261% | 75% | 25% | 290 |
- controllo: commissioni dagli incassi 0.5373 USDT, dalle esecuzioni 0.5373 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-16 | +4.1712 | +0.5550 | +0.9113 | +1.0736 | +1.6313 | 51/56 |
| 2026-12-17 | +3.9167 | +1.1050 | +0.8981 | +0.5402 | +1.3734 | 52/57 |
| 2026-12-18 | +3.2274 | +0.6609 | +0.6849 | +0.6749 | +1.2067 | 50/55 |
| 2026-12-19 | +2.5551 | +0.4699 | +0.4847 | +0.4367 | +1.1637 | 51/55 |
| 2026-12-20 | +3.6603 | +0.6792 | +0.6936 | +0.7547 | +1.5327 | 51/55 |
| 2026-12-21 (in corso) | +1.1250 | +0.8216 | +0.0000 | +0.0000 | +0.3035 | —/58 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +5.5535 | +1.1221 | +0.7396 | +1.0509 | +2.6409 | +3.28% |
| ARIAUSDT | +4.2731 | +0.8443 | +0.7157 | +0.6577 | +2.0554 | -5.62% |
| JCTUSDT | +1.2897 | +0.1987 | +0.2348 | +0.1926 | +0.6636 | -3.64% |
| AGTUSDT | +1.0988 | +0.3825 | +0.2957 | +0.4206 | +0.0000 | -3.14% |
| PROMUSDT | +0.8762 | +0.2596 | +0.3775 | +0.2390 | +0.0000 | -6.37% |
| INITUSDT | -0.8620 | -0.5261 | -0.0778 | -0.2581 | +0.0000 | +1.80% |
| SOPHUSDT | +0.8362 | +0.2294 | +0.3807 | +0.2261 | +0.0000 | — |
| LABUSDT | +0.8223 | +0.1079 | +0.1683 | +0.1443 | +0.4018 | -4.81% |
| IDOLUSDT | +0.6396 | +0.0940 | +0.1204 | +0.1104 | +0.3147 | -3.20% |
| KAVAUSDT | +0.5653 | +0.2343 | +0.1399 | +0.1911 | +0.0000 | — |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-16, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-16, LITUSDT mancante sul demo 6 giorni dal 2026-12-16, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-16, MMTUSDT mancante sul demo 4 giorni dal 2026-12-16, BTWUSDT mancante sul demo 1 giorni dal 2026-12-21, FFUSDT mancante sul demo 1 giorni dal 2026-12-21
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-21 04:23 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,091.78 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -11.97/-11.92 · ETHFIUSDT -9.78/-9.60 · AEROUSDT -9.48/-9.16 · LDOUSDT -9.46/-9.27 · ASTERUSDT -9.33/-9.15 · AVAXUSDT +9.06/+8.69
- ADAUSDT +8.50/+8.31 · RAYSOLUSDT -8.23/-8.13 · 1000SHIBUSDT +7.96/+7.84 · LITUSDT -7.76/+0.00 · SKYUSDT -7.37/-7.72 · SUIUSDT +7.71/+7.61
- ATOMUSDT +7.36/+6.88 · XLMUSDT +7.15/+7.01 · ZROUSDT -6.84/-7.02 · 1000LUNCUSDT +6.82/+6.67 · 1000BONKUSDT +6.73/+6.65 · DOTUSDT +6.63/+6.53
- ONDOUSDT +6.55/+6.56 · PROMUSDT -6.37/-6.44 · APTUSDT +6.33/+6.24 · VVVUSDT -6.31/-6.24 · BCHUSDT +6.29/+4.55 · SEIUSDT +6.12/+6.00
- INJUSDT +5.81/+5.81 · 1000PEPEUSDT +5.76/+5.69 · XPLUSDT -5.71/-5.64 · ARIAUSDT -5.62/-5.50 · TIAUSDT +5.42/+5.35 · FFUSDT -5.37/+0.00
- TRUMPUSDT +5.29/+5.19 · WLDUSDT +5.08/+5.03 · LABUSDT -4.81/-4.75 · PIEVERSEUSDT -4.78/+0.00 · EIGENUSDT +4.66/+4.55 · ELSAUSDT -4.26/+0.00
- ALGOUSDT +3.93/+3.82 · JCTUSDT -3.64/-3.74 · ACEUSDT +3.54/+3.06 · ICNTUSDT -3.45/-3.30 · AGTUSDT -3.14/-3.41 · BARDUSDT +3.28/+2.82
- IDOLUSDT -3.20/-3.14 · RIVERUSDT -2.65/-2.99 · AKEUSDT -2.90/-2.86 · SKYAIUSDT -2.60/-2.43 · BIGTIMEUSDT +2.50/+2.55 · WLFIUSDT +2.49/+2.12
- MMTUSDT +1.99/+0.00 · BULLAUSDT -1.84/-1.96 · INITUSDT +1.80/+1.96 · CKBUSDT +1.65/+1.69 · BTWUSDT +1.53/+0.00 · STRKUSDT +1.47/+1.48
- POWERUSDT -1.37/-1.35 · FIGHTUSDT -0.89/-1.11 · EVAAUSDT -0.88/+0.00 · ATUSDT +0.59/+0.58
- monete: paper 58, demo 51; esposizione lorda paper 300.0%, demo 268.1%; somma delle differenze 35.8% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,091.78 USDT, paper 11,138.55; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-19 00 | +0.0430% | +0.0135% | +0.0296% | 50/55 |
| 2026-12-19 08 | +0.0444% | +0.0099% | +0.0345% | 51/55 |
| 2026-12-19 16 | +0.0400% | +0.0086% | +0.0314% | 51/55 |
| 2026-12-19 altre | +0.1066% | +0.1279% | -0.0213% | 48/132 |
| 2026-12-20 00 | +0.0622% | -0.0159% | +0.0781% | 51/55 |
| 2026-12-20 08 | +0.0635% | +0.0089% | +0.0546% | 51/55 |
| 2026-12-20 16 | +0.0691% | +0.0235% | +0.0456% | 51/55 |
| 2026-12-20 altre | +0.1404% | +0.1485% | -0.0082% | 45/132 |
| 2026-12-21 00 | +0.0752% | +0.0330% | +0.0423% | 51/55 |
| 2026-12-21 altre | +0.0278% | +0.0399% | -0.0121% | 16/47 |

- regolamento 2026-12-21 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ARIAUSDT +0.0128/— · AGTUSDT +0.0101/+0.0012 · LABUSDT +0.0080/+0.0037 · PROMUSDT +0.0069/— · 1000LUNCUSDT +0.0063/+0.0069 · SOPHUSDT +0.0044/— · BARDUSDT +0.0042/+0.0012 · 1000SHIBUSDT +0.0030/+0.0022 · VVVUSDT +0.0029/+0.0025 · PIEVERSEUSDT +0.0000/+0.0028 · ATOMUSDT +0.0025/+0.0012 · TRUMPUSDT +0.0018/+0.0016 · WLFIUSDT -0.0001/+0.0011

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
