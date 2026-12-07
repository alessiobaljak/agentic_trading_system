# 0817-7dic-stato-dopo-il-riavvio.req

_eseguito: 2026-12-07 05:05 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 66.8s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-07 05:04 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14605 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-07 05:03 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-07 04:20 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,306.71** su $10,000 (+23.07%) · costi $21.38 · funding pagato $-688.00
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-07
- ordini limite: 435 eseguiti su 436 · tutto a mercato sarebbe costato $62.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.7%, HYPEUSDT -10.5%, MEGAUSDT -6.8%, ZROUSDT -6.4%, FARTCOINUSDT -6.0%, ASTERUSDT -6.0%, XMRUSDT -5.6%, XPLUSDT -5.4%, VVVUSDT -5.3%, XLMUSDT +5.3%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-07 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,337.05** su $10,000 (+13.37%) · costi $53.39 · funding pagato $-681.43
- posizioni: 34 long, 24 short · ultimo ribilancio 2026-12-07
- ordini limite: 2468 eseguiti su 2504 · tutto a mercato sarebbe costato $129.51 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -10.8%, TRXUSDT +10.3%, AEROUSDT -9.5%, MEGAUSDT -7.0%, FARTCOINUSDT -6.2%, XMRUSDT -5.7%, XPLUSDT -5.6%, VVVUSDT -5.5%, MAGMAUSDT -5.3%, LABUSDT -4.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-07 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,506.42** su $10,000 (+15.06%) · costi $63.71 · funding pagato $-659.74
- posizioni: 33 long, 22 short · ultimo ribilancio 2026-12-07
- ordini limite: 2555 eseguiti su 2572 · tutto a mercato sarebbe costato $175.56 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.2%, AEROUSDT -10.8%, TRXUSDT +10.1%, MEGAUSDT -8.0%, XMRUSDT -6.5%, VVVUSDT -6.2%, MAGMAUSDT -6.0%, LABUSDT -5.2%, USELESSUSDT -5.1%, ARIAUSDT -4.6%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-07 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,356.40** su $10,000 (+13.56%) · costi $69.47 · funding pagato $-686.71
- posizioni: 34 long, 24 short · ultimo ribilancio 2026-12-07
- ordini limite: 2370 eseguiti su 2396 · tutto a mercato sarebbe costato $121.16 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -10.7%, TRXUSDT +10.4%, AEROUSDT -9.4%, MEGAUSDT -6.9%, FARTCOINUSDT -6.2%, XMRUSDT -5.7%, XPLUSDT -5.5%, VVVUSDT -5.4%, MAGMAUSDT -5.2%, LABUSDT -4.5%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-07 04:27 UTC)
- equity: **$10,824.66** su $10,000 (+8.25%) · aperte N3 0, E4 1 · chiuse 1, media +62.74% a operazione · E4 in attesa 0
- aperte: E4 BULLAUSDT +99.1% (fino al 2026-12-12)

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-07 04:24 UTC)
- equity: **$1,098.79** su $1,000.00 (+9.88%) · posizioni 32 long, 21 short · ordini limite eseguiti 1017 su 1072 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,446.70
- ultima decisione 2026-12-07: 32 ordini, eseguiti a limite 32, a mercato 0; sotto il minimo 30 variazioni (5.9% del conto); monete che sul demo non ci sono: ELSAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -3.70%, MMTUSDT +0.96%, PIEVERSEUSDT -2.55%, UAIUSDT -3.09%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -1.50% dal massimo
- **ALLARME** filtri veri (2026-12-07 00:09 UTC): i filtri del conto vero (filtri_conto_vero.json) sono del 2026-11-06, 31 giorni fa (oltre 30): vanno riscaricati dal conto vero
- margine (2026-12-07 04:24 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-07 04:24 UTC): 53 monete, scarto totale 5.7% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 15 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.23% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.39% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.36% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.57% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +1.76% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.52% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +0.99% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.25% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.31% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.66% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | +0.03% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -0.44% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | +0.15% |
| 2026-12-07 | +0.43% | +0.00% | +0.43% | +0.21% | +0.08% |

- dal 2026-11-09 (29 giorni): demo +10.41%, paper +8.33%; differenza media al giorno +0.063%, oscillazione 0.716%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.301% (con quelle monete +0.246%), oscillazione 0.903% (con 0.796%); quelle di oggi pesano nel paper G1 il 10.29% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-11-24 | +0.143% | +0.107% | +0.001% | +0.002% |
| 2026-11-25 | +0.113% | +0.104% | +0.004% | +0.003% |
| 2026-11-26 | +0.115% | +0.094% | +0.001% | +0.003% |
| 2026-11-27 | +0.138% | +0.089% | +0.002% | +0.003% |
| 2026-11-28 | +0.070% | +0.059% | +0.005% | +0.018% |
| 2026-11-29 | +0.098% | +0.120% | +0.004% | +0.027% |
| 2026-11-30 | +0.161% | +0.134% | +0.010% | +0.013% |
| 2026-12-01 | +0.160% | +0.105% | +0.008% | +0.024% |
| 2026-12-02 | +0.157% | +0.102% | +0.003% | +0.008% |
| 2026-12-03 | +0.206% | +0.119% | +0.001% | +0.004% |
| 2026-12-04 | +0.331% | +0.233% | +0.004% | +0.015% |
| 2026-12-05 | +0.309% | +0.200% | +0.008% | +0.008% |
| 2026-12-06 | +0.280% | +0.184% | +0.007% | +0.008% |
| 2026-12-07 | +0.113% | +0.085% | +0.019% | +0.036% |

- sul demo, dal 2026-11-07 (31 giorni): funding incassato +53.74 USDT, commissioni pagate 2.51 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-07 05:03 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 56, peso 370 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 75
Dal 2026-12-02 00:00 a 2026-12-07 05:04 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 52 monete su 52

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-02 | 130.17 | 0.0326 | 0.0250% | 62% | 38% | 24 |
| 2026-12-03 | 36.92 | 0.0100 | 0.0272% | 66% | 34% | 8 |
| 2026-12-04 | 144.93 | 0.0377 | 0.0260% | 67% | 33% | 17 |
| 2026-12-05 | 311.33 | 0.0863 | 0.0277% | 69% | 31% | 54 |
| 2026-12-06 | 277.51 | 0.0779 | 0.0281% | 70% | 30% | 51 |
| 2026-12-07 | 692.11 | 0.2127 | 0.0307% | 57% | 43% | 61 |
| 6 giorni | 1,592.98 | 0.4573 | 0.0287% | 63% | 37% | 215 |
- controllo: commissioni dagli incassi 0.4573 USDT, dalle esecuzioni 0.4573 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-02 | +1.6418 | +0.2711 | +0.3880 | +0.3653 | +0.6174 | 52/55 |
| 2026-12-03 | +2.1962 | +0.4646 | +0.5156 | +0.5526 | +0.6633 | 52/55 |
| 2026-12-04 | +3.5289 | +0.4734 | +0.4826 | +0.7681 | +1.8049 | 54/57 |
| 2026-12-05 | +3.4138 | +1.0254 | +0.6523 | +0.7044 | +1.0318 | 55/58 |
| 2026-12-06 | +3.0625 | +0.5519 | +0.6212 | +0.7010 | +1.1884 | 55/58 |
| 2026-12-07 (in corso) | +1.2461 | +0.8855 | +0.0000 | +0.0000 | +0.3606 | —/58 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +4.2195 | +0.9187 | +0.3565 | +0.4731 | +2.4711 | -1.52% |
| ARIAUSDT | +1.2717 | +0.1974 | +0.2031 | +0.2379 | +0.6334 | -4.06% |
| XMRUSDT | +0.9570 | +0.2750 | +0.2942 | +0.3878 | +0.0000 | -5.74% |
| APRUSDT | +0.7934 | +0.1210 | +0.1412 | +0.1426 | +0.3885 | — |
| QUSDT | +0.7707 | +0.0924 | +0.1041 | +0.1737 | +0.4006 | — |
| AIOTUSDT | +0.6448 | +0.2008 | +0.2185 | +0.2255 | +0.0000 | -2.84% |
| ERAUSDT | +0.6300 | +0.0128 | +0.0142 | +0.0279 | +0.5750 | +2.16% |
| ONUSDT | +0.5998 | +0.0825 | +0.0885 | +0.0929 | +0.3359 | -3.57% |
| 1000PEPEUSDT | +0.3972 | +0.0914 | +0.1518 | +0.1541 | +0.0000 | +2.88% |
| 1000BONKUSDT | +0.3695 | +0.0695 | +0.1380 | +0.1620 | +0.0000 | +3.41% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-02, UAIUSDT mancante sul demo 6 giorni dal 2026-12-02, EVAAUSDT mancante sul demo 2 giorni dal 2026-12-02, ELSAUSDT mancante sul demo 1 giorni dal 2026-12-07, IRYSUSDT mancante sul demo 1 giorni dal 2026-12-02, MMTUSDT mancante sul demo 1 giorni dal 2026-12-07
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-07 05:05 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,098.79 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -10.80/-10.82 · TRXUSDT +10.28/+10.31 · AEROUSDT -9.53/-9.73 · MEGAUSDT -7.04/-7.06 · FARTCOINUSDT -6.23/-6.38 · XMRUSDT -5.74/-6.28
- XPLUSDT -5.61/-5.74 · VVVUSDT -5.49/-5.57 · MAGMAUSDT -5.26/-5.23 · LABUSDT -4.60/-5.13 · ADAUSDT +4.41/+4.71 · BCHUSDT +3.50/+4.56
- USELESSUSDT -4.48/-4.27 · 1000SHIBUSDT +4.32/+4.36 · XLMUSDT +4.29/+4.24 · AVAXUSDT +4.01/+4.20 · ATOMUSDT +3.93/+4.16 · ARIAUSDT -4.06/-3.91
- SANDUSDT +3.57/+3.86 · 1000BONKUSDT +3.41/+3.72 · ELSAUSDT -3.70/+0.00 · WLDUSDT +3.42/+3.67 · ONUSDT -3.57/-3.64 · DOTUSDT +3.63/+3.58
- AINUSDT -3.59/-3.60 · STXUSDT +3.36/+3.59 · HUSDT -3.56/-3.47 · NIGHTUSDT +3.34/+3.52 · FETUSDT +3.36/+3.18 · SEIUSDT +3.28/+3.32
- APTUSDT +3.22/+3.22 · JUPUSDT +2.86/+3.19 · UAIUSDT -3.09/+0.00 · TRUMPUSDT +2.90/+2.98 · CYBERUSDT +2.98/+2.96 · 1000PEPEUSDT +2.88/+2.89
- INJUSDT +2.88/+2.89 · MONUSDT +2.88/+2.49 · AIOTUSDT -2.84/-2.66 · ALGOUSDT +2.63/+2.65 · PIEVERSEUSDT -2.55/+0.00 · IDOLUSDT -2.53/-2.48
- ERAUSDT +2.16/+2.19 · ONEUSDT +1.81/+1.90 · BLESSUSDT -1.78/-1.79 · BARDUSDT +1.55/+1.56 · WLFIUSDT +1.54/+1.26 · BULLAUSDT -1.52/-1.42
- KAVAUSDT +1.48/+1.48 · HUMAUSDT +1.41/+1.42 · SOPHUSDT +1.28/+1.36 · RIVERUSDT +1.23/+1.33 · AGTUSDT -1.07/-0.74 · MMTUSDT +0.96/+0.00
- STRKUSDT +0.91/+0.82 · JCTUSDT -0.73/-0.69 · AKEUSDT -0.64/-0.28 · EVAAUSDT +0.33/+0.00
- monete: paper 58, demo 53; esposizione lorda paper 200.0%, demo 192.4%; somma delle differenze 18.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,098.79 USDT, paper 11,337.05; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-05 00 | +0.0933% | +0.0340% | +0.0593% | 54/57 |
| 2026-12-05 08 | +0.0594% | +0.0324% | +0.0269% | 55/58 |
| 2026-12-05 16 | +0.0641% | +0.0380% | +0.0261% | 55/58 |
| 2026-12-05 altre | +0.0939% | +0.0980% | -0.0041% | 57/159 |
| 2026-12-06 00 | +0.0502% | +0.0253% | +0.0250% | 55/58 |
| 2026-12-06 08 | +0.0565% | +0.0275% | +0.0291% | 55/58 |
| 2026-12-06 16 | +0.0638% | +0.0330% | +0.0308% | 55/58 |
| 2026-12-06 altre | +0.1082% | +0.0981% | +0.0100% | 60/156 |
| 2026-12-07 00 | +0.0806% | +0.0606% | +0.0199% | 55/58 |
| 2026-12-07 altre | +0.0328% | +0.0242% | +0.0086% | 20/46 |

- regolamento 2026-12-07 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ERAUSDT +0.0317/+0.0365 · XMRUSDT +0.0065/+0.0063 · QUSDT +0.0053/+0.0021 · AINUSDT +0.0044/— · ARIAUSDT +0.0041/— · ICNTUSDT -0.0040/-0.0017 · FETUSDT +0.0023/+0.0023 · AGTUSDT +0.0022/+0.0008 · WLDUSDT +0.0013/+0.0020 · CYBERUSDT +0.0006/+0.0019 · WLFIUSDT +0.0006/+0.0012 · 1000PEPEUSDT +0.0010/+0.0011

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

## Ultima decisione
- esito: **🟢 APERTA** (2026-10-21 07:02 UTC)
- motivo: aperta SYRUPUSDT long (gen_4c6df481), ordine limite riempito a 0.20076
- asset valutati: 80 · segnali: 1 · miglior segnale SYRUPUSDT gen_4c6df481 (conf. 55.6/soglia 30)

## Ultimo run di ottimizzazione
_aggiornato: 2026-09-21 12:43 UTC · 1320 coppie valutate, 0 passate in questo run_

_Nessuna coppia ha passato in questo run._

## Dove muoiono le candidate (autopsia del GATE 1)

**strategie base** — 1320 valutazioni, 0 passate (0.00%) · 2026-09-21 12:43 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| pf_ex_top | 3 | 0.2% |
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |
| total_return | 1207 | 91.4% |
| holdout | 1 | 0.1% |
| regime | 22 | 1.7% |
| consistency | 17 | 1.3% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| pf_ex_top | 242 | 0.7% |
| recovery | 2737 | 8.1% |
| trades | 936 | 2.8% |
| total_return | 26463 | 78.0% |
| holdout | 153 | 0.5% |
| regime | 2815 | 8.3% |
| consistency | 589 | 1.7% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-07 05:00 UTC · coppie validate: **278** · GATE 1 pronto: True
- tasso di passaggio misurato: **0.320%**

**Parametri modificati rispetto ai default:**

| Parametro | Valore |
|---|---|
| GATE_WIN_RATE_FLOOR | 0.396614 |

**Ultime decisioni:**

- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma
- `none` — GATE 1 superato: il paper opera, la taratura si ferma

## Trade chiusi — perché usciamo
- totale: **784** · vinti: 433 (55%) · PnL realizzato: **-182.75**
- confronto col mercato: noi -18.28% vs BTC buy&hold +7.54% nello stesso periodo → **sotto** il mercato

- costi: **92.60 USDT** su 784 trade (0.12/trade) _(stimati dal modello del gate, non misurati dai fill)_
  - commissioni 52.35 · spread 39.87 · funding +0.38
  - lordo -90.15 → netto -182.75 · **break-even 11.33%** dell'equity
  - piu' costose: UBUSDT 4.45 · DEXEUSDT 4.26 · SYRUPUSDT 3.79 · HEMIUSDT 2.92 · XPINUSDT 2.90
  - ⚠️ Costi operativi elevati: servono 11.33% solo per pareggiare (soglia 1.5%)

| Uscita | Trade | % | PnL |
|---|---|---|---|
| Stop loss (prima di qualsiasi TP) | 344 | 44% | -645.04 |
| Trailing stop | 339 | 43% | +254.72 |
| Scale-out (>=1 TP incassato, residuo a BE) | 74 | 9% | +133.32 |
| Time exit (orizzonte scaduto) | 16 | 2% | +37.10 |
| Take profit (fino all'ultimo gradino) | 7 | 1% | +36.61 |
| Kill switch | 4 | 1% | +0.55 |

- gradini raggiunti (su 784 trade): 0 TP: 695 (89%) · 1 TP: 69 (9%) · 2 TP: 13 (2%) · 3 TP: 7 (1%)

- **drawdown di portafoglio: 192.12 USDT** (ritorno -182.75 · recovery -0.95) · max 15 posizioni aperte insieme
  - il gate prometteva recovery ≥ 2.0 per ogni coppia (peggiore in registro: 0.00); il PORTAFOGLIO realizza -0.95
  _uscite in ordine di TEMPO: e' la buca vera, quella che il gate non vede perche' valida una coppia alla volta._

- escursione favorevole (mfe_r, 784 trade): mediana **0.76R** · ≥1R: 33% · ≥1.5R: 13% · ≥3R: 3% · ≥5R: 0%
  _quanto lontano arriva il prezzo, in unità di R: dice se la scala di TP è raggiungibile. Dettaglio: `python -m scripts.mfe_report`_

## Deriva paper vs gate
_nessun verdetto ancora: servono trade chiusi su coppie validate._

## Calibrazione della confidenza
_la confidenza del segnale modula size e leva: qui si verifica che predica davvero l'esito, invece di darlo per scontato._

- verdetto: **insufficient** · 0 trade · correlazione None · influenza applicata **x1.0**
- servono 30 trade, ce ne sono 0
```
