# 0921-1gen-stato-con-i-giorni.req

_eseguito: 2027-01-01 13:40 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 66.5s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2027-01-01 13:39 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14633 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2027-01-01 13:39 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2027-01-01 12:45 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,067.54** su $10,000 (+20.68%) · costi $132.84 · funding pagato $-1,448.30
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2027-01-01 13:08 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,548.58** su $10,000 (+15.49%) · costi $135.79 · funding pagato $-1,398.95
- posizioni: 33 long, 27 short · ultimo ribilancio 2027-01-01
- ordini limite: 3905 eseguiti su 3996 · tutto a mercato sarebbe costato $215.63 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.3%, ASTERUSDT -9.9%, SKYUSDT -9.2%, AVAXUSDT +8.2%, VVVUSDT -8.0%, 1000SHIBUSDT +7.5%, ELSAUSDT -7.5%, PROMUSDT -7.5%, ADAUSDT +7.5%, LITUSDT -7.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2027-01-01 13:14 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,609.38** su $10,000 (+16.09%) · costi $210.66 · funding pagato $-1,471.02
- posizioni: 30 long, 25 short · ultimo ribilancio 2027-01-01
- ordini limite: 3924 eseguiti su 4009 · tutto a mercato sarebbe costato $307.40 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.2%, SKYUSDT -10.3%, PUMPUSDT -9.4%, ELSAUSDT -8.4%, PROMUSDT -8.4%, 1000SHIBUSDT +8.3%, LITUSDT -8.3%, FARTCOINUSDT -8.1%, SUIUSDT +7.9%, ATOMUSDT +7.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2027-01-01 13:17 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,519.79** su $10,000 (+15.20%) · costi $166.90 · funding pagato $-1,402.18
- posizioni: 33 long, 27 short · ultimo ribilancio 2027-01-01
- ordini limite: 3805 eseguiti su 3888 · tutto a mercato sarebbe costato $207.01 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -9.8%, ASTERUSDT -9.5%, SKYUSDT -8.7%, AVAXUSDT +8.6%, 1000SHIBUSDT +7.9%, ADAUSDT +7.8%, VVVUSDT -7.7%, SUIUSDT +7.5%, ATOMUSDT +7.4%, SEIUSDT +7.4%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,487.02 (+4.87%), 6 long e 18 short, ultimo cambio 2027-01-01
- G1 con la tendenza a metà: acceso, equity $10,431.68 (+4.32%), 33 long e 27 short, ultimo cambio 2027-01-01
- F5 con la tendenza: acceso, equity $10,572.74 (+5.73%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $10,618.47 (+6.18%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $10,603.38 (+6.03%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: acceso, equity $11,084.34 (+10.84%), 9 long e 24 short, ultimo cambio 2026-12-28

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2027-01-01 13:03 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2027-01-01 12:55 UTC)
- equity: **$1,109.95** su $1,000.00 (+11.00%) · posizioni 31 long, 22 short · ordini limite eseguiti 1479 su 1560 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,457.86
- ultima decisione 2027-01-01: 12 ordini, eseguiti a limite 10, a mercato 2; sotto il minimo 40 variazioni (9.1% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -4.51%, BTWUSDT +1.37%, EDENUSDT +0.96%, ELSAUSDT -7.49%, EVAAUSDT -2.03%, LITUSDT -7.38%, PIEVERSEUSDT -6.05%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -0.60% dal massimo
- margine (2027-01-01 12:55 UTC): unico su tutte le monete
- posizioni vere contro volute (2027-01-01 12:55 UTC): 53 monete, scarto totale 9.1% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-29 03:02 UTC): `GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2027-01-01 12:46 UTC)
- equity: **$998.52** (-0.15%) · posizioni 8 long, 5 short
- ordini limite eseguiti 47 su 47, finiti a mercato 0
- ultima decisione 2026-12-28: 26 ordini, a limite 26, a mercato 0; sotto il minimo 0 variazioni (0.0% del conto); rifiutati 0; non disponibili: ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT
- posizioni vere contro volute (2027-01-01 12:46 UTC): 13 monete, scarto totale 0.1% del conto
- avvio: 2027-01-01 12:27 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- ultimo errore (2026-12-29 15:47 UTC): `GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}`
- allarmi accesi: nessuno

## Conti paper come il demo, con i dati del mercato vero (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 1,068.29 (+6.83%), 31 long e 25 short, ordini limite eseguiti 54 su 56, aggiornato 2027-01-01 12:46 UTC
- F5 con la tendenza: acceso, equity 1,114.45 (+11.44%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2027-01-01 12:46 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 1,118.36 (+11.84%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2027-01-01 12:46 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 1,114.45 (+11.44%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2027-01-01 12:46 UTC
- F5 con la tendenza solo sulle comprate: acceso, equity 1,107.51 (+10.75%), 9 long e 24 short, ordini limite eseguiti 32 su 33, aggiornato 2027-01-01 12:46 UTC
- G1: acceso, equity 1,096.46 (+9.65%), 33 long e 27 short, ordini limite eseguiti 135 su 138, aggiornato 2027-01-01 12:46 UTC
- G1 con la tendenza: acceso, equity 1,047.81 (+4.78%), 6 long e 18 short, ordini limite eseguiti 123 su 127, aggiornato 2027-01-01 12:46 UTC
- G1 con la tendenza a metà: acceso, equity 1,079.12 (+7.91%), 32 long e 27 short, ordini limite eseguiti 212 su 216, aggiornato 2027-01-01 12:46 UTC
- G11: acceso, equity 1,056.36 (+5.64%), 30 long e 25 short, ordini limite eseguiti 136 su 138, aggiornato 2027-01-01 12:46 UTC
- G1 neutra: acceso, equity 1,094.47 (+9.45%), 33 long e 27 short, ordini limite eseguiti 138 su 141, aggiornato 2027-01-01 12:45 UTC
- Ordini sotto il prezzo, 4 ore: tolta dal paper; valore finale 1,000.00 USDT, 0 monete rimaste in mano, fermo dal 2026-12-29 20:26 UTC
- Ordini sotto il prezzo, 24 ore: tolta dal paper; valore finale 994.37 USDT, 4 monete rimaste in mano, fermo dal 2026-12-29 20:50 UTC
- Gemello sui dati del demo, F5 con la tendenza e il tetto al 50%: acceso, equity 1,024.92 (+2.49%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2027-01-01 12:46 UTC
- Gemello sui dati del demo, G1: acceso, equity 1,060.77 (+6.08%), 31 long e 22 short, ordini limite eseguiti 110 su 119, aggiornato 2027-01-01 12:46 UTC
- Monete di tendenza: acceso, equity 996.17 (-0.38%), 4 casi aperti, 0 in attesa, 0 chiusi, 0 stop; non fatti: {'senza perpetuo': 4}; lista letta fino alle 2027-01-01 12:20 UTC, aggiornato 2027-01-01 12:59 UTC
  - 20270101-0421-08 aperto | 1000LUNC:0.03322 EDEN:0.04625 ARKM:0.05928 ATOM:0.946 BLUR:0.002828 SOMI:0.1843 POWER:0.09141 SAND:0.02756 AKE:0.0003598 FIL:0.4529 YB:0.0656
  - 20270101-0614-15 aperto | VIRTUAL:0.2889 PROVE:0.1045 OP:0.06431 POWER:0.09687 CETUS:0.01548 AGT:0.03769 AIOT:0.05574 AVAX:5.541 MIRA:0.02619 WLD:0.237 TRX:0.28613
  - 20270101-0820-11 aperto | ADA:0.1262 BIGTIME:0.004207 KGEN:0.07231 SEI:0.03005 AVAX:5.571 TIA:0.2566 COLLECT:0.0416 AT:0.04476 ZK:0.006661 FIGHT:0.015049 SOMI:0.1844
  - 20270101-0820-13 aperto | TURBO:0.000533 JELLYJELLY:0.03294 ATOM:0.952 AT:0.04476 SEI:0.03005 XAI:0.004482 WIF:0.1173 AKE:0.0003566 TST:0.00977 ZKP:0.02539 AVNT:0.04228
- Comprare i crolli: acceso, equity 1,000.00 (+0.00%), minimo 1,000.00, 0 aperti, 0 chiusi; non fatti: nessuno; candele fino alle 2027-01-01 13:25 UTC, aggiornato 2027-01-01 13:28 UTC
- mercato demo, letture pubbliche: 

[... 2698 caratteri omessi (testa e coda conservate) ...]

| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | -0.15% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.22% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.17% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.72% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.38% |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | -0.68% |
| 2026-12-28 | -0.94% | -0.76% | -0.18% | +0.00% | -0.56% |
| 2026-12-29 | +2.89% | +4.64% | -1.76% | +0.00% | -1.61% |
| 2026-12-30 | +0.92% | +1.45% | -0.53% | +0.00% | -0.44% |
| 2026-12-31 | +1.43% | +1.83% | -0.40% | +0.00% | -0.23% |
| 2027-01-01 | +1.26% | +1.26% | +0.01% | +0.00% | +0.13% |

- dal 2026-11-09 (54 giorni): demo +11.53%, paper +10.36%; differenza media al giorno +0.015%, oscillazione 0.720%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.188% (con quelle monete -0.183%), oscillazione 0.556% (con 0.709%); quelle di oggi pesano nel paper G1 il 29.80% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: FFUSDT, MMTUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-30 | +0.272% | +0.159% | +0.005% | +0.008% |
| 2026-12-31 | +0.082% | +0.126% | +0.007% | +0.163% |
| 2027-01-01 | +0.031% | +0.079% | +0.001% | +0.016% |

- sul demo, dal 2026-11-07 (56 giorni): funding incassato +145.95 USDT, commissioni pagate 4.60 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2027-01-01 12:27 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 48, peso 330 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 130
Dal 2026-12-27 00:00 a 2027-01-01 13:39 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 44 monete su 44

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-27 | 49.39 | 0.0114 | 0.0231% | 90% | 10% | 6 |
| 2026-12-28 | 608.82 | 0.1589 | 0.0261% | 68% | 32% | 63 |
| 2026-12-29 | 131.98 | 0.0300 | 0.0227% | 91% | 9% | 24 |
| 2026-12-30 | 247.15 | 0.0590 | 0.0239% | 84% | 16% | 35 |
| 2026-12-31 | 408.89 | 0.0751 | 0.0184% | 92% | 8% | 48 |
| 2027-01-01 | 58.83 | 0.0166 | 0.0282% | 70% | 30% | 11 |
| 6 giorni | 1,505.06 | 0.3509 | 0.0233% | 80% | 20% | 187 |
- controllo: commissioni dagli incassi 0.3509 USDT, dalle esecuzioni 0.3509 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-27 | +6.3289 | +1.1439 | +2.0721 | +1.5893 | +1.5236 | 54/61 |
| 2026-12-28 | +4.4713 | +1.7757 | +1.0301 | +1.1721 | +0.4934 | 51/60 |
| 2026-12-29 | +4.9123 | +0.9960 | +1.4212 | +1.3471 | +1.1480 | 51/60 |
| 2026-12-30 | +2.9358 | +1.0588 | +0.7209 | +0.2633 | +0.8928 | 49/57 |
| 2026-12-31 | +0.8942 | +0.5052 | -0.0526 | +0.0815 | +0.3600 | 53/60 |
| 2027-01-01 (in corso) | +0.3434 | +0.0014 | +0.1685 | +0.0000 | +0.1735 | 53/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BIGTIMEUSDT | +2.8863 | +0.9539 | +1.0862 | +0.8463 | +0.0000 | +5.29% |
| ARIAUSDT | +2.0584 | +0.6278 | +0.2787 | +0.2370 | +0.9150 | — |
| PROMUSDT | +2.0053 | +0.6594 | +0.6239 | +0.7220 | +0.0000 | -7.49% |
| ICNTUSDT | +1.5385 | +0.1307 | +0.4881 | +0.2403 | +0.6794 | +1.82% |
| INITUSDT | +1.5350 | +0.9866 | +0.2870 | +0.2613 | +0.0000 | -3.79% |
| AGTUSDT | +1.1960 | +0.3548 | +0.4330 | +0.4082 | +0.0000 | -3.14% |
| LABUSDT | +1.0165 | +0.1320 | +0.1767 | +0.1221 | +0.5858 | -5.05% |
| BARDUSDT | +0.9994 | +0.1440 | +0.1404 | +0.1387 | +0.5763 | +3.04% |
| JELLYJELLYUSDT | +0.9041 | +0.2571 | +0.4454 | +0.2015 | +0.0000 | -2.83% |
| IDOLUSDT | +0.7058 | +0.0974 | +0.1051 | +0.1189 | +0.3843 | -5.55% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-27, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-27, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-27, LITUSDT mancante sul demo 6 giorni dal 2026-12-27, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-27, ALLOUSDT mancante sul demo 5 giorni dal 2026-12-28, EDENUSDT mancante sul demo 5 giorni dal 2026-12-28, FFUSDT mancante sul demo 4 giorni dal 2026-12-27, MMTUSDT mancante sul demo 3 giorni dal 2026-12-27
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 7 monete su 60, peso lordo 29.80%: ELSAUSDT -7.49%, LITUSDT -7.38%, PIEVERSEUSDT -6.05%, ALLOUSDT -4.51%, EVAAUSDT -2.03%, BTWUSDT +1.37%, EDENUSDT +0.96%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2027-01-01 13:40 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,109.95 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -10.28/-10.48 · ASTERUSDT -9.93/-9.76 · SKYUSDT -9.17/-9.13 · FARTCOINUSDT -7.17/-8.57 · AVAXUSDT +8.21/+8.19 · VVVUSDT -8.04/-8.08
- 1000SHIBUSDT +7.50/+7.63 · ADAUSDT +7.45/+7.55 · ELSAUSDT -7.49/+0.00 · PROMUSDT -7.49/-7.08 · LITUSDT -7.38/+0.00 · ZROUSDT -7.05/-7.34
- ATOMUSDT +7.08/+7.34 · SEIUSDT +7.04/+7.17 · SUIUSDT +7.13/+6.95 · SENTUSDT -6.71/-6.37 · XLMUSDT +6.52/+6.09 · 1000BONKUSDT +6.48/+6.51
- TRUMPUSDT +6.24/+6.25 · DOTUSDT +6.15/+6.13 · PIEVERSEUSDT -6.05/+0.00 · APTUSDT +5.98/+5.84 · FETUSDT +5.94/+5.74 · USELESSUSDT -5.53/-5.90
- BCHUSDT +5.74/+4.60 · JUPUSDT +5.55/+5.64 · INJUSDT +5.63/+5.28 · IDOLUSDT -5.55/-4.96 · ZECUSDT -5.40/-5.54 · BIGTIMEUSDT +5.29/+5.21
- 1000PEPEUSDT +5.18/+4.76 · LABUSDT -5.05/-5.11 · BLESSUSDT -5.04/-4.26 · ALLOUSDT -4.51/+0.00 · ONDOUSDT +4.49/+4.16 · FIGHTUSDT -4.48/-3.71
- EIGENUSDT +4.30/+3.91 · WLDUSDT +4.19/+4.18 · GALAUSDT +4.13/+4.14 · EULUSDT +4.09/+3.97 · WLFIUSDT +3.75/+3.88 · INITUSDT -3.79/-3.56
- PORTALUSDT -3.78/-3.43 · AKEUSDT -3.77/-3.64 · ZETAUSDT -3.71/-3.73 · AGTUSDT -3.14/-3.41 · APEUSDT +3.25/+2.81 · RIVERUSDT -3.23/-2.89
- BARDUSDT +3.04/+2.71 · JELLYJELLYUSDT -2.83/-2.75 · EVAAUSDT -2.03/+0.00 · ICNTUSDT +1.82/+1.65 · STRKUSDT +1.30/+1.54 · CKBUSDT +1.51/+1.47
- MEMEUSDT +1.43/+1.32 · POWERUSDT -1.39/-0.89 · BTWUSDT +1.37/+0.00 · EDENUSDT +0.96/+0.00 · SKYAIUSDT +0.73/+0.48 · ATUSDT +0.54/+0.57
- monete: paper 60, demo 53; esposizione lorda paper 300.0%, demo 264.3%; somma delle differenze 43.7% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,109.95 USDT, paper 11,548.58; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-30 00 | +0.0954% | +0.0276% | +0.0678% | 51/60 |
| 2026-12-30 08 | +0.0649% | +0.0209% | +0.0441% | 49/57 |
| 2026-12-30 16 | +0.0237% | +0.0080% | +0.0158% | 49/57 |
| 2026-12-30 altre | +0.0804% | +0.0982% | -0.0178% | 48/156 |
| 2026-12-31 00 | +0.0455% | +0.0203% | +0.0252% | 49/57 |
| 2026-12-31 08 | -0.0047% | +0.0111% | -0.0158% | 53/60 |
| 2026-12-31 16 | +0.0073% | +0.0168% | -0.0094% | 53/60 |
| 2026-12-31 altre | +0.0324% | +0.0767% | -0.0443% | 48/161 |
| 2027-01-01 00 | +0.0001% | +0.0277% | -0.0276% | 53/60 |
| 2027-01-01 08 | +0.0152% | +0.0262% | -0.0110% | 53/60 |
| 2027-01-01 altre | +0.0156% | +0.0251% | -0.0095% | 32/94 |

- regolamento 2027-01-01 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT -0.0534/— · PROMUSDT +0.0128/— · JELLYJELLYUSDT +0.0112/+0.0022 · BIGTIMEUSDT +0.0090/+0.0110 · AGTUSDT +0.0105/+0.0018 · VVVUSDT +0.0081/— · WLDUSDT +0.0015/+0.0025 · 1000SHIBUSDT +0.0024/+0.0011 · 1000PEPEUSDT +0.0017/+0.0020 · GALAUSDT +0.0019/+0.0009 · ADAUSDT -0.0007/-0.0007 · SEIUSDT -0.0007/+0.0006 · ATOMUSDT +0.0000/-0.0007

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
