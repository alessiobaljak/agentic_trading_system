# 0818-8dic-stato-ribilancio-trecento.req

_eseguito: 2026-12-08 04:23 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 71.5s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-08 04:22 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14533 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-08 04:22 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-08 03:28 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,069.69** su $10,000 (+20.70%) · costi $21.38 · funding pagato $-708.50
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-07
- ordini limite: 435 eseguiti su 436 · tutto a mercato sarebbe costato $62.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.7%, HYPEUSDT -10.5%, MEGAUSDT -6.8%, ZROUSDT -6.4%, FARTCOINUSDT -6.0%, ASTERUSDT -6.0%, XMRUSDT -5.6%, XPLUSDT -5.4%, VVVUSDT -5.3%, XLMUSDT +5.3%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-08 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,074.46** su $10,000 (+10.74%) · costi $58.62 · funding pagato $-700.49
- posizioni: 34 long, 23 short · ultimo ribilancio 2026-12-08
- ordini limite: 2523 eseguiti su 2563 · tutto a mercato sarebbe costato $137.97 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -16.3%, AEROUSDT -15.2%, TRXUSDT +15.2%, MEGAUSDT -11.1%, FARTCOINUSDT -9.9%, XMRUSDT -8.9%, VVVUSDT -8.7%, MAGMAUSDT -8.4%, LABUSDT -7.2%, AINUSDT -7.2%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-08 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,191.32** su $10,000 (+11.91%) · costi $66.93 · funding pagato $-679.98
- posizioni: 31 long, 21 short · ultimo ribilancio 2026-12-08
- ordini limite: 2611 eseguiti su 2628 · tutto a mercato sarebbe costato $186.83 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -18.4%, MEGAUSDT -13.4%, XMRUSDT -10.8%, VVVUSDT -10.5%, MAGMAUSDT -10.2%, LABUSDT -8.8%, AINUSDT -8.7%, USELESSUSDT -8.6%, ARIAUSDT -7.8%, ADAUSDT +7.4%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-08 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,099.21** su $10,000 (+10.99%) · costi $72.46 · funding pagato $-705.96
- posizioni: 34 long, 23 short · ultimo ribilancio 2026-12-08
- ordini limite: 2428 eseguiti su 2455 · tutto a mercato sarebbe costato $129.54 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -16.4%, AEROUSDT -15.2%, TRXUSDT +15.1%, MEGAUSDT -11.1%, FARTCOINUSDT -9.9%, XMRUSDT -8.9%, VVVUSDT -8.7%, MAGMAUSDT -8.4%, LABUSDT -7.2%, AINUSDT -7.2%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-08 03:35 UTC)
- equity: **$10,824.07** su $10,000 (+8.24%) · aperte N3 0, E4 1 · chiuse 1, media +62.74% a operazione · E4 in attesa 0
- aperte: E4 BULLAUSDT +99.0% (fino al 2026-12-12)

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-08 03:32 UTC)
- equity: **$1,085.57** su $1,000.00 (+8.56%) · posizioni 32 long, 20 short · ordini limite eseguiti 1065 su 1123 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,433.48
- ultima decisione 2026-12-08: 51 ordini, eseguiti a limite 48, a mercato 3; sotto il minimo 3 variazioni (1.3% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.82%, EVAAUSDT +0.49%, MMTUSDT +1.42%, PIEVERSEUSDT -3.99%, UAIUSDT -4.91%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -2.69% dal massimo
- margine (2026-12-08 03:32 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-08 03:32 UTC): 52 monete, scarto totale 1.9% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 16 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.21% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.48% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.60% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +2.06% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.80% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +1.16% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.42% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.35% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.36% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | +0.09% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -1.10% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | -0.01% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.24% |
| 2026-12-08 | -0.33% | -0.63% | +0.30% | -0.10% | +0.60% |

- dal 2026-11-09 (30 giorni): demo +9.08%, paper +5.83%; differenza media al giorno +0.098%, oscillazione 0.734%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.350% (con quelle monete +0.384%), oscillazione 1.053% (con 0.775%); quelle di oggi pesano nel paper G1 il 16.63% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-07 | +0.321% | +0.216% | +0.020% | +0.037% |
| 2026-12-08 | +0.043% | +0.041% | +0.023% | +0.047% |

- sul demo, dal 2026-11-07 (32 giorni): funding incassato +56.46 USDT, commissioni pagate 2.76 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-07 05:03 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 61, peso 395 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 190
Dal 2026-12-03 00:00 a 2026-12-08 04:22 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 57 monete su 57

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-03 | 36.92 | 0.0100 | 0.0272% | 66% | 34% | 8 |
| 2026-12-04 | 144.93 | 0.0377 | 0.0260% | 67% | 33% | 17 |
| 2026-12-05 | 323.85 | 0.0863 | 0.0267% | 70% | 30% | 57 |
| 2026-12-06 | 277.51 | 0.0779 | 0.0281% | 70% | 30% | 51 |
| 2026-12-07 | 710.69 | 0.2127 | 0.0299% | 58% | 42% | 65 |
| 2026-12-08 | 996.70 | 0.2529 | 0.0254% | 74% | 26% | 145 |
| 6 giorni | 2,490.60 | 0.6776 | 0.0272% | 68% | 32% | 343 |
- controllo: commissioni dagli incassi 0.6776 USDT, dalle esecuzioni 0.6776 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-03 | +2.1962 | +0.4646 | +0.5156 | +0.5526 | +0.6633 | 52/55 |
| 2026-12-04 | +3.5289 | +0.4734 | +0.4826 | +0.7681 | +1.8049 | 54/57 |
| 2026-12-05 | +3.4138 | +1.0254 | +0.6523 | +0.7044 | +1.0318 | 55/58 |
| 2026-12-06 | +3.0625 | +0.5519 | +0.6212 | +0.7010 | +1.1884 | 55/58 |
| 2026-12-07 | +3.5010 | +0.8855 | +0.7734 | +0.7995 | +1.0426 | 53/58 |
| 2026-12-08 (in corso) | +0.9082 | +0.4668 | +0.0000 | +0.0000 | +0.4414 | —/57 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +3.9072 | +0.8966 | +0.3244 | +0.4125 | +2.2736 | -2.41% |
| ERAUSDT | +1.4961 | +0.3560 | +0.1023 | +0.2409 | +0.7969 | +3.21% |
| ARIAUSDT | +1.4507 | +0.2266 | +0.2210 | +0.2476 | +0.7555 | -6.43% |
| XMRUSDT | +1.0104 | +0.3157 | +0.3132 | +0.3814 | +0.0000 | -8.91% |
| QUSDT | +0.7376 | +0.1431 | +0.1003 | +0.1552 | +0.3390 | — |
| ONUSDT | +0.7371 | +0.1178 | +0.1097 | +0.1325 | +0.3771 | -5.61% |
| APRUSDT | +0.6556 | +0.1324 | +0.1031 | +0.1164 | +0.3038 | — |
| AIOTUSDT | +0.6228 | +0.1839 | +0.2654 | +0.1735 | +0.0000 | -4.52% |
| 1000BONKUSDT | +0.4586 | +0.0984 | +0.1805 | +0.1798 | +0.0000 | +5.00% |
| MAGMAUSDT | +0.4086 | +0.0352 | +0.0885 | +0.1138 | +0.1710 | -8.39% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-03, UAIUSDT mancante sul demo 6 giorni dal 2026-12-03, ELSAUSDT mancante sul demo 2 giorni dal 2026-12-07, EVAAUSDT mancante sul demo 2 giorni dal 2026-12-03, MMTUSDT mancante sul demo 2 giorni dal 2026-12-07
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-08 04:23 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,085.57 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -16.34/-16.55 · AEROUSDT -15.19/-15.27 · TRXUSDT +15.18/+15.23 · MEGAUSDT -11.09/-10.74 · FARTCOINUSDT -9.85/-9.93 · XMRUSDT -8.91/-9.19
- VVVUSDT -8.69/-8.72 · MAGMAUSDT -8.39/-8.47 · LABUSDT -7.22/-7.28 · AINUSDT -7.20/-7.20 · USELESSUSDT -7.12/-7.15 · ADAUSDT +6.52/+6.51
- ARIAUSDT -6.43/-6.31 · 1000SHIBUSDT +6.35/+6.37 · XLMUSDT +6.27/+6.19 · AVAXUSDT +5.93/+5.69 · ELSAUSDT -5.82/+0.00 · ATOMUSDT +5.81/+5.81
- ONUSDT -5.61/-5.56 · HUSDT -5.35/-5.55 · DOTUSDT +5.35/+5.36 · SANDUSDT +5.29/+5.30 · BCHUSDT +5.19/+4.66 · WLDUSDT +5.07/+5.14
- 1000BONKUSDT +5.00/+5.01 · NIGHTUSDT +4.97/+4.88 · FETUSDT +4.96/+4.94 · SEIUSDT +4.86/+4.95 · UAIUSDT -4.91/+0.00 · STXUSDT +4.90/+4.89
- APTUSDT +4.77/+4.81 · AIOTUSDT -4.52/-4.48 · CYBERUSDT +4.41/+4.51 · IDOLUSDT -4.31/-4.34 · TIAUSDT +4.29/+4.26 · TRUMPUSDT +4.27/+4.27
- INJUSDT +4.26/+4.20 · 1000PEPEUSDT +4.25/+4.24 · JUPUSDT +4.19/+4.23 · MONUSDT +4.17/+4.16 · PIEVERSEUSDT -3.99/+0.00 · ALGOUSDT +3.73/+3.70
- ERAUSDT +3.21/+3.12 · ONEUSDT +2.84/+2.91 · BLESSUSDT -2.78/-2.71 · BULLAUSDT -2.41/-2.47 · WLFIUSDT +2.29/+2.37 · BARDUSDT +2.29/+2.30
- KAVAUSDT +2.18/+2.19 · HUMAUSDT +2.09/+2.09 · SOPHUSDT +1.87/+1.50 · AGTUSDT -1.69/-1.76 · STRKUSDT +1.34/+1.51 · MMTUSDT +1.42/+0.00
- JCTUSDT -1.16/-1.17 · AKEUSDT -1.01/-1.06 · EVAAUSDT +0.49/+0.00
- monete: paper 57, demo 52; esposizione lorda paper 300.0%, demo 283.2%; somma delle differenze 20.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,085.57 USDT, paper 11,074.46; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-06 00 | +0.0508% | +0.0259% | +0.0250% | 55/58 |
| 2026-12-06 08 | +0.0572% | +0.0281% | +0.0291% | 55/58 |
| 2026-12-06 16 | +0.0646% | +0.0338% | +0.0308% | 55/58 |
| 2026-12-06 altre | +0.1095% | +0.1005% | +0.0090% | 60/156 |
| 2026-12-07 00 | +0.0816% | +0.0621% | +0.0195% | 55/58 |
| 2026-12-07 08 | +0.0712% | +0.0408% | +0.0304% | 53/58 |
| 2026-12-07 16 | +0.0736% | +0.0435% | +0.0302% | 53/58 |
| 2026-12-07 altre | +0.0960% | +0.0713% | +0.0247% | 60/149 |
| 2026-12-08 00 | +0.0430% | +0.0214% | +0.0216% | 53/58 |
| 2026-12-08 altre | +0.0407% | +0.0198% | +0.0208% | 18/39 |

- regolamento 2026-12-08 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BLESSUSDT +0.0057/+0.0010 · ARIAUSDT +0.0046/— · HUSDT +0.0036/— · KAVAUSDT +0.0034/— · 1000BONKUSDT +0.0031/+0.0011 · ATOMUSDT +0.0030/+0.0010 · ERAUSDT +0.0022/+0.0029 · XLMUSDT +0.0005/+0.0017 · WLDUSDT +0.0008/+0.0016 · CYBERUSDT -0.0003/+0.0011 · ALGOUSDT +0.0008/+0.0011 · TRXUSDT -0.0010/-0.0010 · DOTUSDT -0.0000/+0.0009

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
| consistency | 17 | 1.3% |
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |
| recovery | 64 | 4.8% |
| regime | 22 | 1.7% |
| total_return | 1207 | 91.4% |
| pf_ex_top | 3 | 0.2% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| consistency | 589 | 1.7% |
| trades | 936 | 2.8% |
| holdout | 153 | 0.5% |
| total_return | 26463 | 78.0% |
| regime | 2815 | 8.3% |
| recovery | 2737 | 8.1% |
| pf_ex_top | 242 | 0.7% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-08 04:02 UTC · coppie validate: **278** · GATE 1 pronto: True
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
