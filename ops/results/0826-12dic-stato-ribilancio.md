# 0826-12dic-stato-ribilancio.req

_eseguito: 2026-12-12 04:19 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 74.4s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-12 04:18 UTC_
- macchina: disco / libero 61G su 75G (usato 16%) · memoria disponibile 14647 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-12 04:18 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-12 03:58 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,416.00** su $10,000 (+24.16%) · costi $21.38 · funding pagato $-789.84
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-07
- ordini limite: 435 eseguiti su 436 · tutto a mercato sarebbe costato $62.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.7%, HYPEUSDT -10.5%, MEGAUSDT -6.8%, ZROUSDT -6.4%, FARTCOINUSDT -6.0%, ASTERUSDT -6.0%, XMRUSDT -5.6%, XPLUSDT -5.4%, VVVUSDT -5.3%, XLMUSDT +5.3%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-12 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,069.37** su $10,000 (+10.69%) · costi $66.43 · funding pagato $-808.63
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-12
- ordini limite: 2727 eseguiti su 2787 · tutto a mercato sarebbe costato $146.12 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.0%, AEROUSDT -12.8%, MEGAUSDT -10.1%, FARTCOINUSDT -8.8%, AINUSDT -8.5%, MAGMAUSDT -8.0%, VVVUSDT -7.7%, XMRUSDT -7.5%, UAIUSDT -7.4%, AVAXUSDT +7.1%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-12 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,162.91** su $10,000 (+11.63%) · costi $78.90 · funding pagato $-794.26
- posizioni: 30 long, 22 short · ultimo ribilancio 2026-12-12
- ordini limite: 2821 eseguiti su 2845 · tutto a mercato sarebbe costato $198.01 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -15.7%, MEGAUSDT -12.5%, AINUSDT -10.4%, MAGMAUSDT -9.8%, PROMUSDT -9.7%, VVVUSDT -9.5%, UAIUSDT -9.1%, ONUSDT -8.2%, LABUSDT -7.6%, ARIAUSDT -7.4%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-12 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,189.38** su $10,000 (+11.89%) · costi $77.52 · funding pagato $-811.71
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-12
- ordini limite: 2647 eseguiti su 2679 · tutto a mercato sarebbe costato $137.13 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.8%, AEROUSDT -13.6%, MEGAUSDT -10.7%, FARTCOINUSDT -9.4%, AINUSDT -9.0%, MAGMAUSDT -8.4%, VVVUSDT -8.2%, XMRUSDT -8.0%, UAIUSDT -7.8%, ONUSDT -7.1%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-12 03:19 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-12 04:03 UTC)
- equity: **$1,091.30** su $1,000.00 (+9.13%) · posizioni 30 long, 21 short · ordini limite eseguiti 1123 su 1182 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,439.21
- ultima decisione 2026-12-12: 11 ordini, eseguiti a limite 11, a mercato 0; sotto il minimo 40 variazioni (7.8% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.11%, EVAAUSDT -1.10%, MMTUSDT +1.56%, PIEVERSEUSDT -3.89%, UAIUSDT -7.37%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -2.17% dal massimo
- margine (2026-12-12 04:03 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-12 04:03 UTC): 51 monete, scarto totale 7.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 20 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | -0.23% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | -0.77% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.48% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | -0.11% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | +0.19% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | +0.34% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -1.79% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | +0.08% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.09% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.02% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.27% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.82% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.57% |
| 2026-12-12 | +0.31% | -0.46% | +0.77% | +0.05% | +0.38% |

- dal 2026-11-09 (34 giorni): demo +9.66%, paper +5.78%; differenza media al giorno +0.103%, oscillazione 0.711%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.180% (con quelle monete +0.336%), oscillazione 0.742% (con 0.749%); quelle di oggi pesano nel paper G1 il 19.02% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-11-29 | +0.098% | +0.120% | +0.004% | +0.027% |
| 2026-11-30 | +0.161% | +0.134% | +0.010% | +0.013% |
| 2026-12-01 | +0.160% | +0.105% | +0.008% | +0.024% |
| 2026-12-02 | +0.157% | +0.102% | +0.003% | +0.008% |
| 2026-12-03 | +0.206% | +0.119% | +0.001% | +0.004% |
| 2026-12-04 | +0.331% | +0.233% | +0.004% | +0.015% |
| 2026-12-05 | +0.309% | +0.200% | +0.008% | +0.008% |
| 2026-12-06 | +0.280% | +0.184% | +0.007% | +0.008% |
| 2026-12-07 | +0.321% | +0.216% | +0.020% | +0.037% |
| 2026-12-08 | +0.278% | +0.133% | +0.024% | +0.048% |
| 2026-12-09 | +0.273% | +0.167% | +0.003% | +0.016% |
| 2026-12-10 | +0.304% | +0.133% | +0.012% | +0.020% |
| 2026-12-11 | +0.451% | +0.514% | +0.004% | +0.003% |
| 2026-12-12 | +0.170% | +0.078% | +0.004% | +0.033% |

- sul demo, dal 2026-11-07 (36 giorni): funding incassato +71.82 USDT, commissioni pagate 3.01 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-10 06:16 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 58, peso 380 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 195
Dal 2026-12-07 00:00 a 2026-12-12 04:18 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 54 monete su 54

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-07 | 667.22 | 0.2127 | 0.0319% | 55% | 45% | 56 |
| 2026-12-08 | 973.02 | 0.2529 | 0.0260% | 73% | 27% | 142 |
| 2026-12-09 | 118.94 | 0.0279 | 0.0235% | 63% | 37% | 23 |
| 2026-12-10 | 425.49 | 0.1303 | 0.0306% | 50% | 50% | 48 |
| 2026-12-11 | 111.86 | 0.0470 | 0.0420% | 19% | 81% | 10 |
| 2026-12-12 | 153.76 | 0.0447 | 0.0291% | 63% | 37% | 24 |
| 6 giorni | 2,450.29 | 0.7155 | 0.0292% | 61% | 39% | 303 |
- controllo: commissioni dagli incassi 0.7155 USDT, dalle esecuzioni 0.7155 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-07 | +3.5010 | +0.8855 | +0.7734 | +0.7995 | +1.0426 | 53/58 |
| 2026-12-08 | +2.9435 | +0.4668 | +0.7094 | +0.5468 | +1.2204 | 52/57 |
| 2026-12-09 | +2.8896 | +0.6713 | +0.7936 | +0.5941 | +0.8307 | 50/55 |
| 2026-12-10 | +3.2305 | +0.8428 | +0.6562 | +0.7108 | +1.0207 | 49/54 |
| 2026-12-11 | +4.9043 | +0.5276 | +0.8434 | +1.2019 | +2.3314 | 50/55 |
| 2026-12-12 (in corso) | +1.8570 | +1.1496 | +0.0000 | +0.0000 | +0.7073 | —/56 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ONUSDT | +2.3968 | +0.3336 | +0.3871 | +0.4410 | +1.2352 | -6.67% |
| ARIAUSDT | +2.3377 | +0.3292 | +0.3502 | +0.3653 | +1.2929 | -6.05% |
| HUSDT | +1.4821 | +0.2222 | +0.2849 | +0.2665 | +0.7085 | -4.98% |
| BARDUSDT | +1.4635 | +0.0052 | +0.0098 | +0.4539 | +0.9946 | +2.29% |
| ERAUSDT | +1.2208 | +0.3685 | +0.1041 | +0.4127 | +0.3355 | +3.81% |
| AINUSDT | +0.8437 | +0.0982 | +0.1792 | +0.1284 | +0.4378 | -8.47% |
| AIOTUSDT | +0.7114 | +0.3282 | +0.3673 | +0.0159 | +0.0000 | -4.64% |
| KAVAUSDT | +0.7084 | +0.1797 | +0.2761 | +0.2526 | +0.0000 | +2.38% |
| ATOMUSDT | +0.6956 | +0.2050 | +0.2662 | +0.2244 | +0.0000 | +6.67% |
| AEROUSDT | -0.6606 | -0.2589 | -0.1730 | -0.2287 | +0.0000 | -12.80% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-07, MMTUSDT mancante sul demo 6 giorni dal 2026-12-07, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-07, UAIUSDT mancante sul demo 6 giorni dal 2026-12-07, EVAAUSDT mancante sul demo 5 giorni dal 2026-12-08
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-12 04:19 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,091.30 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -13.05/-13.00 · AEROUSDT -12.80/-12.81 · MEGAUSDT -10.12/-9.77 · FARTCOINUSDT -8.83/-9.18 · AINUSDT -8.47/-8.44 · MAGMAUSDT -7.97/-7.73
- VVVUSDT -7.72/-7.79 · XMRUSDT -7.54/-7.66 · AVAXUSDT +7.08/+7.44 · UAIUSDT -7.37/+0.00 · ADAUSDT +7.06/+7.00 · 1000SHIBUSDT +7.01/+6.97
- XLMUSDT +6.63/+7.00 · ONUSDT -6.67/-6.75 · ATOMUSDT +6.67/+6.66 · USELESSUSDT -6.58/-6.34 · LABUSDT -6.16/-5.94 · ARIAUSDT -6.05/-5.95
- DOTUSDT +5.78/+6.01 · NIGHTUSDT +5.89/+5.78 · SANDUSDT +5.89/+5.82 · 1000BONKUSDT +5.59/+5.74 · BCHUSDT +5.66/+4.67 · FETUSDT +5.64/+5.63
- CYBERUSDT +5.61/+5.12 · WLDUSDT +5.58/+5.54 · STXUSDT +5.43/+5.11 · 1000PEPEUSDT +5.33/+5.37 · SEIUSDT +5.36/+5.20 · APTUSDT +5.30/+5.10
- ELSAUSDT -5.11/+0.00 · HUSDT -4.98/-5.01 · RAYSOLUSDT +4.94/+4.96 · TRUMPUSDT +4.65/+4.83 · TIAUSDT +4.83/+4.73 · JUPUSDT +4.77/+4.70
- ONEUSDT +4.75/+4.68 · SOPHUSDT -4.27/-4.71 · AIOTUSDT -4.64/-4.45 · INJUSDT +4.60/+4.58 · ALGOUSDT +3.87/+4.21 · IDOLUSDT -3.89/-4.01
- PIEVERSEUSDT -3.89/+0.00 · ERAUSDT +3.81/+3.53 · JCTUSDT -3.70/-3.54 · AGTUSDT -3.68/-3.67 · WLFIUSDT +2.48/+2.19 · BLESSUSDT -2.40/-2.08
- KAVAUSDT +2.38/+2.24 · BULLAUSDT -2.11/-2.36 · BARDUSDT +2.29/+2.27 · ICNTUSDT +2.10/+1.88 · MMTUSDT +1.56/+0.00 · STRKUSDT +1.46/+1.01
- AKEUSDT -0.90/-1.12 · EVAAUSDT -1.10/+0.00
- monete: paper 56, demo 51; esposizione lorda paper 300.0%, demo 278.3%; somma delle differenze 28.5% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,091.30 USDT, paper 11,069.37; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-10 00 | +0.0772% | +0.0326% | +0.0446% | 50/55 |
| 2026-12-10 08 | +0.0601% | +0.0270% | +0.0332% | 49/54 |
| 2026-12-10 16 | +0.0651% | +0.0298% | +0.0353% | 49/54 |
| 2026-12-10 altre | +0.0935% | +0.0411% | +0.0524% | 54/111 |
| 2026-12-11 00 | +0.0483% | +0.0272% | +0.0212% | 49/54 |
| 2026-12-11 08 | +0.0773% | +0.0326% | +0.0447% | 50/55 |
| 2026-12-11 16 | +0.1101% | +0.0614% | +0.0487% | 50/55 |
| 2026-12-11 altre | +0.2136% | +0.3951% | -0.1814% | 54/123 |
| 2026-12-12 00 | +0.1053% | +0.0252% | +0.0801% | 50/55 |
| 2026-12-12 altre | +0.0648% | +0.0530% | +0.0118% | 18/42 |

- regolamento 2026-12-12 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BARDUSDT +0.0357/+0.0106 · AIOTUSDT +0.0280/+0.0014 · XMRUSDT -0.0198/-0.0044 · ARIAUSDT +0.0118/— · ONUSDT +0.0084/— · AINUSDT +0.0072/— · 1000BONKUSDT +0.0054/+0.0016 · ERAUSDT +0.0004/+0.0022 · PIEVERSEUSDT +0.0000/+0.0016 · SEIUSDT -0.0005/+0.0013 · FETUSDT -0.0004/+0.0012 · WLFIUSDT -0.0001/+0.0010 · CYBERUSDT -0.0000/+0.0010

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
| total_return | 1207 | 91.4% |
| holdout | 1 | 0.1% |
| consistency | 17 | 1.3% |
| pf_ex_top | 3 | 0.2% |
| regime | 22 | 1.7% |
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| total_return | 26463 | 78.0% |
| trades | 936 | 2.8% |
| consistency | 589 | 1.7% |
| pf_ex_top | 242 | 0.7% |
| holdout | 153 | 0.5% |
| recovery | 2737 | 8.1% |
| regime | 2815 | 8.3% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-12 04:00 UTC · coppie validate: **278** · GATE 1 pronto: True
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
