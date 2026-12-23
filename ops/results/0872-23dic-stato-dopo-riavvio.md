# 0872-23dic-stato-dopo-riavvio.req

_eseguito: 2026-12-23 09:39 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 68.6s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-23 09:38 UTC_
- macchina: disco / libero 60G su 75G (usato 18%) · memoria disponibile 14680 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-23 09:37 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-23 09:28 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,966.01** su $10,000 (+19.66%) · costi $122.92 · funding pagato $-1,176.05
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-23 09:08 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,113.40** su $10,000 (+11.13%) · costi $96.99 · funding pagato $-1,132.58
- posizioni: 32 long, 28 short · ultimo ribilancio 2026-12-23
- ordini limite: 3368 eseguiti su 3444 · tutto a mercato sarebbe costato $189.48 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.3%, AEROUSDT -9.7%, LDOUSDT -9.4%, ASTERUSDT -9.4%, AVAXUSDT +8.5%, RAYSOLUSDT -8.3%, LITUSDT -7.8%, ADAUSDT +7.7%, ONEUSDT -7.7%, SKYUSDT -7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-23 09:13 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,863.20** su $10,000 (+18.63%) · costi $165.14 · funding pagato $-1,163.50
- posizioni: 30 long, 29 short · ultimo ribilancio 2026-12-23
- ordini limite: 3411 eseguiti su 3475 · tutto a mercato sarebbe costato $264.82 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.4%, ASTERUSDT -9.6%, PUMPUSDT -9.4%, RAYSOLUSDT -8.4%, 1000SHIBUSDT +8.1%, LITUSDT -7.9%, ONEUSDT -7.8%, SUIUSDT +7.8%, SKYUSDT -7.6%, 1000LUNCUSDT +7.5%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-23 09:18 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,109.59** su $10,000 (+11.10%) · costi $134.54 · funding pagato $-1,133.99
- posizioni: 32 long, 28 short · ultimo ribilancio 2026-12-23
- ordini limite: 3267 eseguiti su 3336 · tutto a mercato sarebbe costato $181.13 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.0%, AEROUSDT -9.4%, LDOUSDT -9.2%, ASTERUSDT -9.1%, AVAXUSDT +8.7%, RAYSOLUSDT -8.0%, ADAUSDT +8.0%, 1000SHIBUSDT +7.7%, LITUSDT -7.5%, ONEUSDT -7.5%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,321.92 (+3.22%), 21 long e 13 short, ultimo cambio 2026-12-23
- G1 con la tendenza a metà: acceso, equity $10,084.00 (+0.84%), 32 long e 28 short, ultimo cambio 2026-12-23
- F5 con la tendenza: acceso, equity $9,728.08 (-2.72%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,728.70 (-2.71%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,727.75 (-2.72%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-23 08:51 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 1

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-23 08:39 UTC)
- equity: **$1,071.34** su $1,000.00 (+7.13%) · posizioni 30 long, 23 short · ordini limite eseguiti 1332 su 1406 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,419.25
- ultima decisione 2026-12-23: 20 ordini, eseguiti a limite 20, a mercato 0; sotto il minimo 35 variazioni (8.6% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.39%, ELSAUSDT -4.52%, EVAAUSDT -0.92%, FFUSDT -5.46%, LITUSDT -7.78%, MMTUSDT +1.96%, PIEVERSEUSDT -5.00%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.06% dal massimo
- margine (2026-12-23 08:39 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-23 08:39 UTC): 53 monete, scarto totale 8.7% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-23 09:31 UTC)
- equity: **$964.48** (-3.55%) · posizioni 12 long, 9 short
- avvio: 2026-12-23 09:37 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 31 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.62% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.36% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.31% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.38% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.40% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.68% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.41% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.25% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.90% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | -0.03% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | +0.03% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.21% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.09% |
| 2026-12-23 | -0.75% | +0.11% | -0.85% | +0.00% | -0.16% |

- dal 2026-11-09 (45 giorni): demo +7.65%, paper +6.20%; differenza media al giorno +0.027%, oscillazione 0.703%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.009% (con quelle monete -0.097%), oscillazione 0.571% (con 0.668%); quelle di oggi pesano nel paper G1 il 27.02% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-22 | +0.350% | +0.354% | +0.007% | +0.009% |
| 2026-12-23 | +0.146% | +0.102% | +0.007% | +0.011% |

- sul demo, dal 2026-11-07 (47 giorni): funding incassato +112.86 USDT, commissioni pagate 4.05 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-23 09:37 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 55, peso 365 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 30
Dal 2026-12-18 00:00 a 2026-12-23 09:38 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 51 monete su 51

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-18 | 248.68 | 0.0573 | 0.0231% | 82% | 18% | 29 |
| 2026-12-19 | 239.73 | 0.0598 | 0.0250% | 77% | 23% | 41 |
| 2026-12-20 | 150.74 | 0.0328 | 0.0218% | 81% | 19% | 19 |
| 2026-12-21 | 891.29 | 0.2722 | 0.0305% | 63% | 37% | 106 |
| 2026-12-22 | 279.28 | 0.0785 | 0.0281% | 73% | 27% | 25 |
| 2026-12-23 | 363.09 | 0.0789 | 0.0217% | 94% | 6% | 18 |
| 6 giorni | 2,172.81 | 0.5797 | 0.0267% | 74% | 26% | 238 |
- controllo: commissioni dagli incassi 0.5797 USDT, dalle esecuzioni 0.5797 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-18 | +3.2274 | +0.6609 | +0.6849 | +0.6749 | +1.2067 | 50/55 |
| 2026-12-19 | +2.5551 | +0.4699 | +0.4847 | +0.4367 | +1.1637 | 51/55 |
| 2026-12-20 | +3.6603 | +0.6792 | +0.6936 | +0.7547 | +1.5327 | 51/55 |
| 2026-12-21 | +3.4373 | +0.8216 | +0.9020 | +0.8834 | +0.8304 | 51/58 |
| 2026-12-22 | +3.7763 | +1.0042 | +1.0009 | +1.0888 | +0.6825 | 53/60 |
| 2026-12-23 (in corso) | +1.5605 | +0.7321 | +0.5853 | +0.0000 | +0.2431 | 53/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +3.8767 | +0.7472 | +0.6114 | +0.6094 | +1.9086 | -6.14% |
| BARDUSDT | +3.1546 | +0.8511 | +0.3661 | +0.4992 | +1.4383 | +3.14% |
| AGTUSDT | +1.4844 | +0.5420 | +0.3678 | +0.5746 | +0.0000 | -3.16% |
| JCTUSDT | +1.1283 | +0.2164 | +0.1712 | +0.1391 | +0.6016 | -3.67% |
| LABUSDT | +0.8182 | +0.1721 | +0.1659 | +0.1169 | +0.3633 | -4.83% |
| PROMUSDT | +0.6691 | +0.1590 | +0.2454 | +0.2646 | +0.0000 | -6.71% |
| ATOMUSDT | +0.5873 | +0.1662 | +0.2041 | +0.2170 | +0.0000 | +6.63% |
| IDOLUSDT | +0.5848 | +0.0916 | +0.1025 | +0.1126 | +0.2780 | -4.93% |
| SOPHUSDT | +0.5163 | +0.2418 | +0.1445 | +0.1300 | +0.0000 | — |
| BIGTIMEUSDT | +0.4423 | +0.0674 | +0.2694 | +0.1055 | +0.0000 | +2.37% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-18, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-18, LITUSDT mancante sul demo 6 giorni dal 2026-12-18, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-18, MMTUSDT mancante sul demo 4 giorni dal 2026-12-18, BTWUSDT mancante sul demo 3 giorni dal 2026-12-21, FFUSDT mancante sul demo 3 giorni dal 2026-12-21
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 7 monete su 60, peso lordo 27.02%: LITUSDT -7.78%, FFUSDT -5.46%, PIEVERSEUSDT -5.00%, ELSAUSDT -4.52%, MMTUSDT +1.96%, BTWUSDT +1.39%, EVAAUSDT -0.92%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-23 09:39 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,071.34 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -10.30/-9.78 · AEROUSDT -9.66/-9.34 · ASTERUSDT -9.42/-9.57 · LDOUSDT -9.45/-9.35 · AVAXUSDT +8.48/+8.53 · RAYSOLUSDT -8.27/-7.91
- ONEUSDT -7.74/-7.90 · LITUSDT -7.78/+0.00 · ADAUSDT +7.75/+7.69 · SUIUSDT +7.14/+7.55 · SKYUSDT -7.50/-7.12 · 1000SHIBUSDT +7.44/+7.44
- VVVUSDT -7.14/-6.82 · XLMUSDT +6.67/+7.12 · ZROUSDT -6.86/-6.43 · 1000LUNCUSDT +6.86/+6.63 · PROMUSDT -6.71/-6.56 · ATOMUSDT +6.63/+6.67
- OPUSDT +6.63/+6.52 · 1000BONKUSDT +6.35/+6.58 · DOTUSDT +6.20/+6.30 · ARIAUSDT -6.14/-6.24 · APTUSDT +6.00/+6.11 · INJUSDT +5.70/+5.96
- BCHUSDT +5.90/+4.66 · SEIUSDT +5.65/+5.60 · FETUSDT +5.42/+5.58 · 1000PEPEUSDT +5.47/+5.56 · FFUSDT -5.46/+0.00 · TRUMPUSDT +5.00/+5.45
- USELESSUSDT -5.37/-5.19 · WLDUSDT +4.83/+5.16 · LABUSDT -4.83/-5.05 · PIEVERSEUSDT -5.00/+0.00 · IDOLUSDT -4.93/-4.71 · ONDOUSDT +4.72/+4.80
- ELSAUSDT -4.52/+0.00 · EIGENUSDT +4.37/+4.28 · MONUSDT +3.61/+3.77 · JCTUSDT -3.67/-3.63 · ICNTUSDT -3.48/-3.51 · ALGOUSDT +3.49/+3.47
- ACEUSDT +3.44/+3.02 · AKEUSDT -3.32/-3.24 · AGTUSDT -3.16/-3.10 · BARDUSDT +3.14/+2.78 · RIVERUSDT -2.65/-2.79 · BIGTIMEUSDT +2.37/+2.34
- WLFIUSDT +2.36/+2.13 · BULLAUSDT -2.05/-2.09 · MMTUSDT +1.96/+0.00 · POWERUSDT -1.38/-1.60 · CKBUSDT +1.56/+1.51 · INITUSDT +1.53/+1.21
- STRKUSDT +1.38/+1.51 · SKYAIUSDT -1.42/-1.31 · BTWUSDT +1.39/+0.00 · EVAAUSDT -0.92/+0.00 · FIGHTUSDT -0.89/-0.83 · ATUSDT +0.56/+0.57
- monete: paper 60, demo 53; esposizione lorda paper 300.0%, demo 270.6%; somma delle differenze 37.7% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,071.34 USDT, paper 11,113.40; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-21 00 | +0.0767% | +0.0330% | +0.0437% | 51/55 |
| 2026-12-21 08 | +0.0842% | +0.0536% | +0.0306% | 51/58 |
| 2026-12-21 16 | +0.0825% | +0.0404% | +0.0420% | 51/58 |
| 2026-12-21 altre | +0.0775% | +0.1927% | -0.1152% | 48/159 |
| 2026-12-22 00 | +0.0937% | +0.0404% | +0.0533% | 51/58 |
| 2026-12-22 08 | +0.0934% | +0.0689% | +0.0245% | 53/60 |
| 2026-12-22 16 | +0.1016% | +0.0383% | +0.0633% | 53/60 |
| 2026-12-22 altre | +0.0637% | +0.2058% | -0.1421% | 51/161 |
| 2026-12-23 00 | +0.0683% | +0.0203% | +0.0480% | 53/60 |
| 2026-12-23 08 | +0.0546% | +0.0282% | +0.0265% | 53/60 |
| 2026-12-23 altre | +0.0227% | +0.0532% | -0.0305% | 17/55 |

- regolamento 2026-12-23 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT +0.0190/— · PROMUSDT +0.0089/+0.0015 · AEROUSDT -0.0084/— · ARIAUSDT +0.0080/— · BTWUSDT +0.0000/+0.0060 · JCTUSDT +0.0060/+0.0018 · AGTUSDT +0.0059/— · 1000PEPEUSDT +0.0019/+0.0026 · BULLAUSDT +0.0022/+0.0009 · WLDUSDT +0.0009/+0.0019 · ADAUSDT -0.0008/+0.0015 · SUIUSDT -0.0007/+0.0014 · FETUSDT +0.0002/+0.0012 · PIEVERSEUSDT +0.0000/+0.0008

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
