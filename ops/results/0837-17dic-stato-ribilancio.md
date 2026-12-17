# 0837-17dic-stato-ribilancio.req

_eseguito: 2026-12-17 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 64.2s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-17 04:21 UTC_
- macchina: disco / libero 60G su 75G (usato 17%) · memoria disponibile 14649 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-17 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-17 03:34 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,821.75** su $10,000 (+18.22%) · costi $51.14 · funding pagato $-981.69
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-14
- ordini limite: 495 eseguiti su 500 · tutto a mercato sarebbe costato $80.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, SKYUSDT -9.9%, LITUSDT -9.7%, ZROUSDT -9.2%, FARTCOINUSDT -9.1%, ASTERUSDT -9.1%, PROMUSDT -8.3%, VVVUSDT -8.0%, ATOMUSDT +8.0%, XLMUSDT +7.8%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-17 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,770.60** su $10,000 (+7.71%) · costi $85.42 · funding pagato $-980.37
- posizioni: 32 long, 25 short · ultimo ribilancio 2026-12-17
- ordini limite: 3015 eseguiti su 3086 · tutto a mercato sarebbe costato $167.18 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.8%, AEROUSDT -13.4%, ASTERUSDT -10.9%, SKYUSDT -9.4%, LITUSDT -8.8%, ZROUSDT -8.3%, SOPHUSDT -7.9%, VVVUSDT -7.9%, PROMUSDT -7.7%, AVAXUSDT +7.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-17 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,397.10** su $10,000 (+13.97%) · costi $111.49 · funding pagato $-979.34
- posizioni: 28 long, 22 short · ultimo ribilancio 2026-12-17
- ordini limite: 3082 eseguiti su 3120 · tutto a mercato sarebbe costato $229.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -16.0%, ASTERUSDT -13.0%, SKYUSDT -11.3%, LITUSDT -10.5%, ZROUSDT -9.9%, SOPHUSDT -9.5%, VVVUSDT -9.4%, PROMUSDT -9.2%, ADAUSDT +8.4%, SUIUSDT +7.8%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-17 04:14 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,827.20** su $10,000 (+8.27%) · costi $95.90 · funding pagato $-981.01
- posizioni: 32 long, 25 short · ultimo ribilancio 2026-12-17
- ordini limite: 2937 eseguiti su 2978 · tutto a mercato sarebbe costato $158.55 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.2%, AEROUSDT -13.8%, ASTERUSDT -11.2%, SKYUSDT -9.7%, LITUSDT -9.1%, ZROUSDT -8.6%, SOPHUSDT -8.2%, VVVUSDT -8.1%, PROMUSDT -7.9%, AVAXUSDT +7.2%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-17 03:57 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-17 03:49 UTC)
- equity: **$1,059.50** su $1,000.00 (+5.95%) · posizioni 31 long, 21 short · ordini limite eseguiti 1218 su 1287 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,407.41
- ultima decisione 2026-12-17: 15 ordini, eseguiti a limite 14, a mercato 1; sotto il minimo 38 variazioni (7.3% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.00%, EVAAUSDT -1.07%, LITUSDT -8.79%, MMTUSDT +1.37%, PIEVERSEUSDT -3.61%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -5.03% dal massimo
- margine (2026-12-17 03:49 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-17 03:49 UTC): 52 monete, scarto totale 7.4% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 25 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | -0.35% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | +0.34% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | -0.08% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.09% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.15% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.48% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.67% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.48% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.21% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.15% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.26% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.46% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.40% |
| 2026-12-17 | +0.89% | +0.57% | +0.32% | +0.00% | -0.22% |

- dal 2026-11-09 (39 giorni): demo +6.46%, paper +2.92%; differenza media al giorno +0.084%, oscillazione 0.687%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.121% (con quelle monete +0.210%), oscillazione 0.517% (con 0.553%); quelle di oggi pesano nel paper G1 il 19.84% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-04 | +0.331% | +0.233% | +0.004% | +0.015% |
| 2026-12-05 | +0.309% | +0.200% | +0.008% | +0.008% |
| 2026-12-06 | +0.280% | +0.184% | +0.007% | +0.008% |
| 2026-12-07 | +0.321% | +0.216% | +0.020% | +0.037% |
| 2026-12-08 | +0.278% | +0.133% | +0.024% | +0.048% |
| 2026-12-09 | +0.273% | +0.167% | +0.003% | +0.016% |
| 2026-12-10 | +0.304% | +0.133% | +0.012% | +0.020% |
| 2026-12-11 | +0.451% | +0.514% | +0.004% | +0.003% |
| 2026-12-12 | +0.543% | +0.337% | +0.004% | +0.033% |
| 2026-12-13 | +0.453% | +0.308% | +0.003% | +0.029% |
| 2026-12-14 | +0.267% | +0.200% | +0.024% | +0.057% |
| 2026-12-15 | +0.295% | +0.213% | +0.006% | +0.069% |
| 2026-12-16 | +0.397% | +0.535% | +0.005% | +0.010% |
| 2026-12-17 | +0.104% | +0.074% | +0.006% | +0.010% |

- sul demo, dal 2026-11-07 (41 giorni): funding incassato +91.83 USDT, commissioni pagate 3.47 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-13 06:27 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 54, peso 360 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 120
Dal 2026-12-12 00:00 a 2026-12-17 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 50 monete su 50

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-12 | 140.26 | 0.0447 | 0.0319% | 59% | 41% | 21 |
| 2026-12-13 | 115.85 | 0.0304 | 0.0262% | 63% | 37% | 22 |
| 2026-12-14 | 970.14 | 0.2510 | 0.0259% | 72% | 28% | 100 |
| 2026-12-15 | 317.64 | 0.0674 | 0.0212% | 81% | 19% | 40 |
| 2026-12-16 | 240.11 | 0.0492 | 0.0205% | 97% | 3% | 45 |
| 2026-12-17 | 265.12 | 0.0658 | 0.0248% | 83% | 17% | 45 |
| 6 giorni | 2,049.12 | 0.5085 | 0.0248% | 76% | 24% | 273 |
- controllo: commissioni dagli incassi 0.5085 USDT, dalle esecuzioni 0.5085 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-12 | +5.7468 | +1.1496 | +1.2040 | +1.2197 | +2.1735 | 51/56 |
| 2026-12-13 | +4.8547 | +0.8733 | +1.1475 | +0.8950 | +1.9388 | 51/56 |
| 2026-12-14 | +2.8501 | +0.6954 | +0.5437 | +0.5051 | +1.1059 | 54/59 |
| 2026-12-15 | +3.1442 | +0.4902 | +0.6531 | +0.6824 | +1.3185 | 52/57 |
| 2026-12-16 | +4.1712 | +0.5550 | +0.9113 | +1.0736 | +1.6313 | 51/56 |
| 2026-12-17 (in corso) | +1.6632 | +1.1050 | +0.0000 | +0.0000 | +0.5582 | —/57 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +6.6382 | +0.9489 | +1.3250 | +1.3186 | +3.0458 | +2.82% |
| ARIAUSDT | +3.6452 | +0.6709 | +0.6096 | +0.5932 | +1.7715 | -6.40% |
| ONUSDT | +1.3946 | +0.2624 | +0.1740 | +0.1854 | +0.7729 | — |
| XMRUSDT | -1.3048 | -0.7890 | -0.2542 | -0.2616 | +0.0000 | — |
| AIOTUSDT | +0.9179 | +0.4671 | +0.1870 | +0.2639 | +0.0000 | — |
| HUSDT | +0.8936 | +0.1549 | +0.1527 | +0.1421 | +0.4439 | — |
| SOPHUSDT | +0.8907 | +0.2573 | +0.3718 | +0.2615 | +0.0000 | -7.94% |
| ERAUSDT | +0.8879 | +0.0908 | +0.1031 | +0.1192 | +0.5749 | +3.41% |
| JCTUSDT | +0.8636 | +0.1222 | +0.2051 | +0.1322 | +0.4041 | -4.34% |
| LABUSDT | +0.6996 | +0.1207 | +0.1192 | +0.1184 | +0.3412 | -5.90% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-12, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-12, MMTUSDT mancante sul demo 6 giorni dal 2026-12-12, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-12, LITUSDT mancante sul demo 4 giorni dal 2026-12-14, UAIUSDT mancante sul demo 2 giorni dal 2026-12-12
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-17 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,059.50 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -13.79/-14.22 · AEROUSDT -13.39/-13.63 · ASTERUSDT -10.87/-10.58 · SKYUSDT -9.44/-9.46 · LITUSDT -8.79/+0.00 · ZROUSDT -8.33/-8.32
- VVVUSDT -7.87/-7.97 · SOPHUSDT -7.94/-7.96 · PROMUSDT -7.69/-7.49 · AVAXUSDT +7.40/+7.68 · ADAUSDT +7.34/+7.45 · USELESSUSDT -6.76/-7.33
- SUIUSDT +6.80/+6.86 · 1000SHIBUSDT +6.74/+6.70 · ATOMUSDT +6.42/+6.47 · ARIAUSDT -6.40/-6.20 · LABUSDT -5.90/-6.31 · XLMUSDT +6.09/+6.11
- SANDUSDT +5.67/+5.93 · 1000BONKUSDT +5.60/+5.86 · DOTUSDT +5.68/+5.71 · FETUSDT +5.53/+5.59 · WLDUSDT +5.39/+5.33 · SEIUSDT +5.09/+5.31
- APTUSDT +5.29/+5.10 · BCHUSDT +5.24/+4.68 · RAYSOLUSDT +4.56/+5.01 · ELSAUSDT -5.00/+0.00 · 1000PEPEUSDT +4.88/+4.98 · BERAUSDT +4.84/+4.91
- TIAUSDT +4.83/+4.82 · 1000LUNCUSDT +4.70/+4.51 · INJUSDT +4.58/+4.66 · TRUMPUSDT +4.28/+4.65 · JCTUSDT -4.34/-4.52 · EIGENUSDT +4.51/+4.46
- ONEUSDT +4.46/+4.36 · KAVAUSDT +4.40/+4.27 · IDOLUSDT -3.88/-3.99 · AGTUSDT -3.80/-3.85 · ICNTUSDT -3.84/-3.74 · INITUSDT -3.63/-3.82
- ERAUSDT +3.41/+3.64 · PIEVERSEUSDT -3.61/+0.00 · AKEUSDT -3.61/-3.58 · BLESSUSDT -3.55/-3.40 · ALGOUSDT +3.29/+3.55 · RIVERUSDT -3.26/-3.37
- BARDUSDT +2.82/+3.27 · ACEUSDT +2.96/+2.78 · BLURUSDT +2.44/+2.18 · BULLAUSDT -2.16/-2.13 · WLFIUSDT +2.15/+2.05 · STRKUSDT +1.25/+1.47
- MMTUSDT +1.37/+0.00 · FIGHTUSDT -1.09/-1.28 · EVAAUSDT -1.07/+0.00
- monete: paper 57, demo 52; esposizione lorda paper 300.0%, demo 283.5%; somma delle differenze 28.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,059.50 USDT, paper 10,770.60; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-15 00 | +0.0463% | +0.0238% | +0.0224% | 54/59 |
| 2026-12-15 08 | +0.0616% | +0.0252% | +0.0364% | 52/57 |
| 2026-12-15 16 | +0.0644% | +0.0282% | +0.0362% | 52/57 |
| 2026-12-15 altre | +0.1244% | +0.1383% | -0.0138% | 48/135 |
| 2026-12-16 00 | +0.0524% | +0.0275% | +0.0248% | 52/57 |
| 2026-12-16 08 | +0.0860% | +0.0332% | +0.0528% | 51/56 |
| 2026-12-16 16 | +0.1013% | +0.0430% | +0.0583% | 51/56 |
| 2026-12-16 altre | +0.1540% | +0.4284% | -0.2745% | 45/135 |
| 2026-12-17 00 | +0.1043% | +0.0318% | +0.0725% | 51/56 |
| 2026-12-17 altre | +0.0527% | +0.0417% | +0.0110% | 16/43 |

- regolamento 2026-12-17 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BARDUSDT +0.0286/+0.0073 · PROMUSDT +0.0171/+0.0019 · ARIAUSDT +0.0115/— · AGTUSDT +0.0086/— · KAVAUSDT +0.0076/— · ATOMUSDT +0.0049/+0.0025 · 1000LUNCUSDT +0.0031/+0.0029 · ELSAUSDT +0.0000/+0.0020 · WLDUSDT +0.0011/+0.0017 · WLFIUSDT +0.0001/+0.0017 · IDOLUSDT +0.0015/+0.0012 · ERAUSDT +0.0004/+0.0014 · PIEVERSEUSDT +0.0000/+0.0014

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
| total_return | 1207 | 91.4% |
| holdout | 1 | 0.1% |
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |
| pf_ex_top | 3 | 0.2% |
| regime | 22 | 1.7% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| regime | 2815 | 8.3% |
| consistency | 589 | 1.7% |
| holdout | 153 | 0.5% |
| pf_ex_top | 242 | 0.7% |
| trades | 936 | 2.8% |
| recovery | 2737 | 8.1% |
| total_return | 26463 | 78.0% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-17 04:03 UTC · coppie validate: **278** · GATE 1 pronto: True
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
