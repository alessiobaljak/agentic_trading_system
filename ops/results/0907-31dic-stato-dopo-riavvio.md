# 0907-31dic-stato-dopo-riavvio.req

_eseguito: 2026-12-31 09:27 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 66.2s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-31 09:26 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14641 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-31 09:26 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-31 08:39 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,210.86** su $10,000 (+22.11%) · costi $132.84 · funding pagato $-1,434.62
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-31 09:08 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,553.54** su $10,000 (+15.54%) · costi $133.89 · funding pagato $-1,384.22
- posizioni: 33 long, 27 short · ultimo ribilancio 2026-12-31
- ordini limite: 3848 eseguiti su 3936 · tutto a mercato sarebbe costato $214.45 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.1%, ASTERUSDT -9.9%, SKYUSDT -9.2%, AVAXUSDT +8.2%, VVVUSDT -8.2%, PROMUSDT -7.5%, 1000SHIBUSDT +7.5%, FARTCOINUSDT -7.5%, ADAUSDT +7.4%, LITUSDT -7.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-31 09:14 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,612.84** su $10,000 (+16.13%) · costi $198.43 · funding pagato $-1,454.97
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-31
- ordini limite: 3876 eseguiti su 3953 · tutto a mercato sarebbe costato $304.88 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.2%, SKYUSDT -10.4%, PUMPUSDT -9.5%, 1000SHIBUSDT +8.5%, PROMUSDT -8.5%, ADAUSDT +8.5%, FARTCOINUSDT -8.4%, LITUSDT -8.3%, ATOMUSDT +8.2%, SUIUSDT +8.1%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-31 09:17 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,513.34** su $10,000 (+15.13%) · costi $164.97 · funding pagato $-1,387.67
- posizioni: 33 long, 27 short · ultimo ribilancio 2026-12-31
- ordini limite: 3747 eseguiti su 3828 · tutto a mercato sarebbe costato $205.86 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -9.7%, ASTERUSDT -9.5%, SKYUSDT -8.8%, AVAXUSDT +8.6%, 1000SHIBUSDT +7.9%, VVVUSDT -7.8%, ADAUSDT +7.8%, ATOMUSDT +7.6%, SUIUSDT +7.5%, SEIUSDT +7.4%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $11,091.36 (+10.91%), 13 long e 13 short, ultimo cambio 2026-12-31
- G1 con la tendenza a metà: acceso, equity $10,543.47 (+5.43%), 33 long e 27 short, ultimo cambio 2026-12-31
- F5 con la tendenza: acceso, equity $10,921.81 (+9.22%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $10,959.08 (+9.59%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $10,943.52 (+9.44%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: acceso, equity $11,468.24 (+14.68%), 9 long e 24 short, ultimo cambio 2026-12-28

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-31 08:56 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-31 08:49 UTC)
- equity: **$1,112.23** su $1,000.00 (+11.22%) · posizioni 31 long, 22 short · ordini limite eseguiti 1469 su 1548 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,460.14
- ultima decisione 2026-12-31: 22 ordini, eseguiti a limite 21, a mercato 1; sotto il minimo 32 variazioni (6.9% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -4.53%, BTWUSDT +1.36%, EDENUSDT +0.96%, ELSAUSDT -7.06%, EVAAUSDT -2.02%, LITUSDT -7.40%, PIEVERSEUSDT -5.42%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -0.40% dal massimo
- margine (2026-12-31 08:49 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-31 08:49 UTC): 53 monete, scarto totale 6.9% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-29 03:02 UTC): `GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-31 08:40 UTC)
- equity: **$1,035.48** (+3.55%) · posizioni 8 long, 5 short
- avvio: 2026-12-31 09:22 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- ultimo errore (2026-12-29 15:47 UTC): `GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}`
- allarmi accesi: nessuno

## Conti paper come il demo, con i dati del mercato vero (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 1,083.67 (+8.37%), 31 long e 25 short, ordini limite eseguiti 54 su 56, aggiornato 2026-12-31 08:40 UTC
- F5 con la tendenza: acceso, equity 1,150.93 (+15.09%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-31 08:40 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 1,154.34 (+15.43%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-31 08:40 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 1,150.93 (+15.09%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2026-12-31 08:40 UTC
- F5 con la tendenza solo sulle comprate: acceso, equity 1,147.09 (+14.71%), 9 long e 24 short, ordini limite eseguiti 32 su 33, aggiornato 2026-12-31 08:40 UTC
- G1: acceso, equity 1,099.68 (+9.97%), 33 long e 27 short, ordini limite eseguiti 124 su 127, aggiornato 2026-12-31 08:40 UTC
- G1 con la tendenza: acceso, equity 1,109.24 (+10.92%), 13 long e 13 short, ordini limite eseguiti 90 su 94, aggiornato 2026-12-31 08:40 UTC
- G1 con la tendenza a metà: acceso, equity 1,097.57 (+9.76%), 32 long e 27 short, ordini limite eseguiti 169 su 172, aggiornato 2026-12-31 08:40 UTC
- G11: acceso, equity 1,061.13 (+6.11%), 29 long e 25 short, ordini limite eseguiti 124 su 124, aggiornato 2026-12-31 08:40 UTC
- G1 neutra: acceso, equity 1,098.15 (+9.81%), 33 long e 27 short, ordini limite eseguiti 127 su 130, aggiornato 2026-12-31 08:39 UTC
- Ordini sotto il prezzo, 4 ore: tolta dal paper; valore finale 1,000.00 USDT, 0 monete rimaste in mano, fermo dal 2026-12-29 20:26 UTC
- Ordini sotto il prezzo, 24 ore: tolta dal paper; valore finale 994.37 USDT, 4 monete rimaste in mano, fermo dal 2026-12-29 20:50 UTC
- Gemello sui dati del demo, F5 con la tendenza e il tetto al 50%: acceso, equity 1,062.81 (+6.28%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2026-12-31 08:40 UTC
- Gemello sui dati del demo, G1: acceso, equity 1,064.65 (+6.46%), 31 long e 22 short, ordini limite eseguiti 102 su 109, aggiornato 2026-12-31 08:40 UTC
- mercato demo, letture pubbliche: regole: 746 voci, 1.1 s; prezzi mark: 746 voci, 1.1 s; miglior prezzo: 609 voci, 1.0 s; candele a 1 minuto di BTCUSDT, 30 minuti: 30 voci, 0.8 s; funding delle ultime 9 ore, tutte le monete: 837 voci in 11 ore diverse, 0.8 s

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 39 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.57% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.17% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | +0.05% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.22% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | -0.15% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.22% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.17% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.72% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.34% |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | -0.66% |
| 2026-12-28 | -0.94% | -0.76% | -0.18% | +0.00% | -0.52% |
| 2026-12-29 | +2.89% | +4.64% | -1.76% | +0.00% | -1.55% |
| 2026-12-30 | +0.92% | +1.45% | -0.53% | +0.00% | -0.52% |
| 2026-12-31 | +2.92% | +3.15% | -0.23% | +0.00% | -0.02% |

- dal 2026-11-09 (53 giorni): demo +11.76%, paper +10.40%; differenza media al giorno +0.019%, oscillazione 0.725%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.141% (con quelle monete -0.080%), oscillazione 0.571% (con 0.806%); quelle di oggi pesano nel paper G1 il 28.76% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: FFUSDT, MMTUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-30 | +0.272% | +0.159% | +0.005% | +0.008% |
| 2026-12-31 | +0.052% | +0.076% | +0.007% | +0.161% |

- sul demo, dal 2026-11-07 (55 giorni): funding incassato +145.30 USDT, commissioni pagate 4.58 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-31 09:22 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 48, peso 330 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 335
Dal 2026-12-26 00:00 a 2026-12-31 09:27 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 44 monete su 44

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-26 | 178.02 | 0.0480 | 0.0270% | 75% | 25% | 32 |
| 2026-12-27 | 49.39 | 0.0114 | 0.0231% | 90% | 10% | 6 |
| 2026-12-28 | 608.82 | 0.1589 | 0.0261% | 68% | 32% | 63 |
| 2026-12-29 | 131.98 | 0.0300 | 0.0227% | 91% | 9% | 24 |
| 2026-12-30 | 247.15 | 0.0590 | 0.0239% | 84% | 16% | 35 |
| 2026-12-31 | 408.89 | 0.0751 | 0.0184% | 92% | 8% | 48 |
| 6 giorni | 1,624.25 | 0.3824 | 0.0235% | 80% | 20% | 208 |
- controllo: commissioni dagli incassi 0.3824 USDT, dalle esecuzioni 0.3824 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-26 | +4.2211 | +1.0516 | +0.9378 | +0.9566 | +1.2751 | 53/60 |
| 2026-12-27 | +6.3289 | +1.1439 | +2.0721 | +1.5893 | +1.5236 | 54/61 |
| 2026-12-28 | +4.4713 | +1.7757 | +1.0301 | +1.1721 | +0.4934 | 51/60 |
| 2026-12-29 | +4.9123 | +0.9960 | +1.4212 | +1.3471 | +1.1480 | 51/60 |
| 2026-12-30 | +2.9358 | +1.0588 | +0.7209 | +0.2633 | +0.8928 | 49/57 |
| 2026-12-31 (in corso) | +0.5839 | +0.5052 | -0.0526 | +0.0000 | +0.1312 | 53/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +3.6875 | +0.9196 | +0.5316 | +0.5348 | +1.7015 | — |
| INITUSDT | +3.2622 | +1.1937 | +1.0579 | +1.0106 | +0.0000 | -3.82% |
| BIGTIMEUSDT | +2.9613 | +0.9565 | +1.0848 | +0.9199 | +0.0000 | +5.29% |
| PROMUSDT | +1.7273 | +0.7114 | +0.5213 | +0.4946 | +0.0000 | -7.50% |
| ICNTUSDT | +1.4331 | +0.0968 | +0.4683 | +0.2267 | +0.6413 | +1.84% |
| AGTUSDT | +1.1784 | +0.3983 | +0.4349 | +0.3452 | +0.0000 | -3.14% |
| BARDUSDT | +1.0219 | +0.1554 | +0.1317 | +0.1386 | +0.5962 | +3.03% |
| LABUSDT | +0.9769 | +0.1082 | +0.1648 | +0.1347 | +0.5693 | -5.06% |
| JELLYJELLYUSDT | +0.7378 | +0.2532 | +0.3741 | +0.1105 | +0.0000 | -2.84% |
| IDOLUSDT | +0.6841 | +0.0882 | +0.1059 | +0.1192 | +0.3708 | -5.51% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-26, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-26, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-26, LITUSDT mancante sul demo 6 giorni dal 2026-12-26, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-26, FFUSDT mancante sul demo 5 giorni dal 2026-12-26, ALLOUSDT mancante sul demo 4 giorni dal 2026-12-28, EDENUSDT mancante sul demo 4 giorni dal 2026-12-28, MMTUSDT mancante sul demo 4 giorni dal 2026-12-26
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 7 monete su 60, peso lordo 28.76%: LITUSDT -7.40%, ELSAUSDT -7.06%, PIEVERSEUSDT -5.42%, ALLOUSDT -4.53%, EVAAUSDT -2.02%, BTWUSDT +1.36%, EDENUSDT +0.96%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-31 09:27 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,112.23 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -10.14/-9.77 · ASTERUSDT -9.95/-9.82 · SKYUSDT -9.22/-9.04 · AVAXUSDT +8.22/+7.66 · VVVUSDT -8.21/-8.01 · ATOMUSDT +7.22/+7.68
- PROMUSDT -7.50/-7.39 · 1000SHIBUSDT +7.50/+6.99 · ADAUSDT +7.43/+7.50 · FARTCOINUSDT -7.47/-7.02 · LITUSDT -7.40/+0.00 · SEIUSDT +7.02/+7.22
- ZROUSDT -7.07/-7.19 · SUIUSDT +7.12/+6.91 · ELSAUSDT -7.06/+0.00 · SENTUSDT -6.99/-6.47 · XLMUSDT +6.52/+6.11 · 1000BONKUSDT +6.49/+5.99
- DOTUSDT +6.16/+6.13 · APTUSDT +6.00/+5.81 · FETUSDT +5.93/+5.79 · TRUMPUSDT +5.83/+5.49 · BCHUSDT +5.73/+4.69 · USELESSUSDT -5.67/-5.49
- INJUSDT +5.64/+5.38 · ZECUSDT -5.41/-5.60 · JUPUSDT +5.54/+5.59 · IDOLUSDT -5.51/-5.29 · PIEVERSEUSDT -5.42/+0.00 · BIGTIMEUSDT +5.29/+5.12
- 1000PEPEUSDT +5.26/+4.94 · BLESSUSDT -5.09/-4.56 · LABUSDT -5.06/-4.83 · ONDOUSDT +4.58/+4.28 · ALLOUSDT -4.53/+0.00 · WLDUSDT +4.50/+4.49
- FIGHTUSDT -4.34/-4.08 · EIGENUSDT +4.29/+3.93 · GALAUSDT +4.15/+3.60 · EULUSDT +4.05/+3.96 · INITUSDT -3.82/-3.60 · PORTALUSDT -3.82/-3.60
- AKEUSDT -3.77/-3.63 · ZETAUSDT -3.72/-3.66 · WLFIUSDT +3.62/+3.13 · RIVERUSDT -3.42/-3.16 · APEUSDT +3.24/+2.82 · AGTUSDT -3.14/-2.90
- BARDUSDT +3.03/+2.88 · JELLYJELLYUSDT -2.84/-2.74 · EVAAUSDT -2.02/+0.00 · ICNTUSDT +1.84/+1.22 · CKBUSDT +1.50/+1.40 · STRKUSDT +1.29/+1.49
- MEMEUSDT +1.43/+1.33 · POWERUSDT -1.40/-1.11 · BTWUSDT +1.36/+0.00 · EDENUSDT +0.96/+0.00 · SKYAIUSDT +0.73/+0.57 · ATUSDT +0.54/+0.58
- monete: paper 60, demo 53; esposizione lorda paper 300.0%, demo 259.6%; somma delle differenze 43.0% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,112.23 USDT, paper 11,553.54; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-29 00 | +0.0895% | +0.0307% | +0.0589% | 51/60 |
| 2026-12-29 08 | +0.1278% | +0.0828% | +0.0450% | 51/60 |
| 2026-12-29 16 | +0.1211% | +0.0343% | +0.0868% | 51/60 |
| 2026-12-29 altre | +0.1032% | +0.2372% | -0.1340% | 48/173 |
| 2026-12-30 00 | +0.0952% | +0.0275% | +0.0677% | 51/60 |
| 2026-12-30 08 | +0.0648% | +0.0209% | +0.0439% | 49/57 |
| 2026-12-30 16 | +0.0237% | +0.0080% | +0.0157% | 49/57 |
| 2026-12-30 altre | +0.0803% | +0.0982% | -0.0179% | 48/156 |
| 2026-12-31 00 | +0.0454% | +0.0203% | +0.0251% | 49/57 |
| 2026-12-31 08 | -0.0047% | +0.0111% | -0.0158% | 53/60 |
| 2026-12-31 altre | +0.0118% | +0.0450% | -0.0332% | 16/56 |

- regolamento 2026-12-31 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT -0.0508/— · PROMUSDT +0.0161/— · AGTUSDT +0.0071/+0.0009 · JELLYJELLYUSDT +0.0064/+0.0016 · PORTALUSDT +0.0045/— · IDOLUSDT +0.0027/— · BTWUSDT +0.0000/+0.0027 · CKBUSDT +0.0023/+0.0017 · BIGTIMEUSDT -0.0004/+0.0020 · BARDUSDT +0.0012/+0.0008 · APEUSDT +0.0002/+0.0011 · AVAXUSDT -0.0008/-0.0007 · ADAUSDT -0.0008/-0.0007 · 1000SHIBUSDT -0.0007/-0.0007

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
