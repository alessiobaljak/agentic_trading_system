# 0832-15dic-stato-ribilancio.req

_eseguito: 2026-12-15 04:19 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 69.0s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-15 04:18 UTC_
- macchina: disco / libero 60G su 75G (usato 17%) · memoria disponibile 14662 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-15 04:18 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-15 03:19 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,318.90** su $10,000 (+23.19%) · costi $51.14 · funding pagato $-876.57
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-14
- ordini limite: 495 eseguiti su 500 · tutto a mercato sarebbe costato $80.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, SKYUSDT -9.9%, LITUSDT -9.7%, ZROUSDT -9.2%, FARTCOINUSDT -9.1%, ASTERUSDT -9.1%, PROMUSDT -8.3%, VVVUSDT -8.0%, ATOMUSDT +8.0%, XLMUSDT +7.8%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-15 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,994.17** su $10,000 (+9.94%) · costi $83.37 · funding pagato $-898.53
- posizioni: 33 long, 24 short · ultimo ribilancio 2026-12-15
- ordini limite: 2903 eseguiti su 2970 · tutto a mercato sarebbe costato $162.06 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.4%, AEROUSDT -14.4%, ASTERUSDT -11.0%, SKYUSDT -10.0%, LITUSDT -10.0%, PROMUSDT -8.2%, VVVUSDT -8.0%, XMRUSDT -7.9%, AVAXUSDT +7.5%, USELESSUSDT -7.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-15 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,344.01** su $10,000 (+13.44%) · costi $108.38 · funding pagato $-893.24
- posizioni: 30 long, 20 short · ultimo ribilancio 2026-12-15
- ordini limite: 2974 eseguiti su 3011 · tutto a mercato sarebbe costato $218.27 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -18.5%, ASTERUSDT -14.1%, SKYUSDT -12.9%, LITUSDT -12.8%, PROMUSDT -10.6%, VVVUSDT -10.3%, LABUSDT -8.2%, ARIAUSDT -8.1%, AVAXUSDT +7.7%, ADAUSDT +7.3%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-15 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,135.38** su $10,000 (+11.35%) · costi $92.83 · funding pagato $-899.35
- posizioni: 33 long, 24 short · ultimo ribilancio 2026-12-15
- ordini limite: 2824 eseguiti su 2862 · tutto a mercato sarebbe costato $153.07 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -15.0%, AEROUSDT -15.0%, ASTERUSDT -11.4%, SKYUSDT -10.4%, LITUSDT -10.4%, PROMUSDT -8.6%, VVVUSDT -8.3%, XMRUSDT -8.2%, USELESSUSDT -7.7%, AVAXUSDT +7.2%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-15 03:42 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-15 03:35 UTC)
- equity: **$1,068.03** su $1,000.00 (+6.80%) · posizioni 32 long, 20 short · ordini limite eseguiti 1195 su 1263 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,415.94
- ultima decisione 2026-12-15: 21 ordini, eseguiti a limite 20, a mercato 1; sotto il minimo 34 variazioni (8.3% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.41%, EVAAUSDT -1.12%, LITUSDT -9.95%, MMTUSDT +1.38%, PIEVERSEUSDT -3.95%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -4.26% dal massimo
- margine (2026-12-15 03:35 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-15 03:35 UTC): 52 monete, scarto totale 8.5% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 23 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | -0.22% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.44% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | -0.37% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | +0.30% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | -0.13% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.21% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.16% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.52% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.67% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.54% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.23% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.19% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.18% |
| 2026-12-15 | +0.21% | +0.16% | +0.05% | +0.00% | +0.24% |

- dal 2026-11-09 (37 giorni): demo +7.32%, paper +5.06%; differenza media al giorno +0.055%, oscillazione 0.694%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.159% (con quelle monete +0.054%), oscillazione 0.518% (con 0.632%); quelle di oggi pesano nel paper G1 il 21.81% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-12 | +0.543% | +0.337% | +0.004% | +0.033% |
| 2026-12-13 | +0.453% | +0.308% | +0.003% | +0.029% |
| 2026-12-14 | +0.267% | +0.200% | +0.024% | +0.057% |
| 2026-12-15 | +0.046% | +0.060% | +0.006% | +0.069% |

- sul demo, dal 2026-11-07 (39 giorni): funding incassato +83.90 USDT, commissioni pagate 3.36 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-13 06:27 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 58, peso 380 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 230
Dal 2026-12-10 00:00 a 2026-12-15 04:18 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 54 monete su 54

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-10 | 425.49 | 0.1303 | 0.0306% | 50% | 50% | 48 |
| 2026-12-11 | 111.86 | 0.0470 | 0.0420% | 19% | 81% | 10 |
| 2026-12-12 | 140.26 | 0.0447 | 0.0319% | 59% | 41% | 21 |
| 2026-12-13 | 115.85 | 0.0304 | 0.0262% | 63% | 37% | 22 |
| 2026-12-14 | 975.64 | 0.2510 | 0.0257% | 72% | 28% | 102 |
| 2026-12-15 | 317.64 | 0.0674 | 0.0212% | 81% | 19% | 40 |
| 6 giorni | 2,086.74 | 0.5707 | 0.0274% | 65% | 35% | 243 |
- controllo: commissioni dagli incassi 0.5707 USDT, dalle esecuzioni 0.5707 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-10 | +3.2305 | +0.8428 | +0.6562 | +0.7108 | +1.0207 | 49/54 |
| 2026-12-11 | +4.9043 | +0.5276 | +0.8434 | +1.2019 | +2.3314 | 50/55 |
| 2026-12-12 | +5.7468 | +1.1496 | +1.2040 | +1.2197 | +2.1735 | 51/56 |
| 2026-12-13 | +4.8547 | +0.8733 | +1.1475 | +0.8950 | +1.9388 | 51/56 |
| 2026-12-14 | +2.8501 | +0.6954 | +0.5437 | +0.5051 | +1.1059 | 54/59 |
| 2026-12-15 (in corso) | +0.8350 | +0.4902 | +0.0000 | +0.0000 | +0.3449 | —/57 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +6.1248 | +0.8512 | +1.1577 | +1.1882 | +2.9278 | +3.00% |
| ARIAUSDT | +2.8271 | +0.4789 | +0.4211 | +0.4859 | +1.4412 | -6.26% |
| ONUSDT | +2.5719 | +0.4197 | +0.3404 | +0.4258 | +1.3860 | — |
| HUSDT | +1.6106 | +0.2835 | +0.2657 | +0.2819 | +0.7794 | — |
| AIOTUSDT | +1.2680 | +0.7167 | +0.2730 | +0.2783 | +0.0000 | — |
| XMRUSDT | -1.1441 | -0.6160 | -0.1850 | -0.3431 | +0.0000 | -7.89% |
| JCTUSDT | +0.7607 | +0.1159 | +0.1386 | +0.1460 | +0.3603 | -4.63% |
| ATOMUSDT | +0.7048 | +0.2279 | +0.2429 | +0.2340 | +0.0000 | +6.28% |
| LABUSDT | +0.6954 | +0.1431 | +0.1427 | +0.0848 | +0.3248 | -6.37% |
| AINUSDT | +0.6899 | +0.1669 | +0.1756 | +0.0478 | +0.2996 | — |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-10, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-10, MMTUSDT mancante sul demo 6 giorni dal 2026-12-10, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-10, UAIUSDT mancante sul demo 4 giorni dal 2026-12-10, LITUSDT mancante sul demo 2 giorni dal 2026-12-14
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-15 04:19 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,068.03 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -14.44/-14.23 · AEROUSDT -14.37/-14.09 · ASTERUSDT -10.96/-10.85 · SKYUSDT -9.98/-9.74 · LITUSDT -9.95/+0.00 · PROMUSDT -8.22/-7.93
- VVVUSDT -7.96/-7.92 · XMRUSDT -7.89/-7.67 · AVAXUSDT +7.49/+7.21 · USELESSUSDT -7.41/-7.01 · ADAUSDT +7.14/+7.12 · 1000SHIBUSDT +6.69/+6.62
- LABUSDT -6.37/-6.07 · ATOMUSDT +6.28/+5.87 · ARIAUSDT -6.26/-6.27 · XLMUSDT +6.04/+5.72 · SANDUSDT +5.72/+5.64 · 1000BONKUSDT +5.63/+5.56
- DOTUSDT +5.63/+5.60 · FETUSDT +5.48/+5.56 · SOPHUSDT -5.51/-5.10 · ELSAUSDT -5.41/+0.00 · WLDUSDT +5.35/+5.24 · APTUSDT +5.33/+4.92
- BCHUSDT +5.22/+4.64 · 1000PEPEUSDT +5.02/+4.57 · SEIUSDT +5.01/+4.58 · STXUSDT +4.95/+4.88 · BERAUSDT +4.86/+4.83 · TIAUSDT +4.80/+4.62
- 1000LUNCUSDT +4.70/+4.40 · JCTUSDT -4.63/-4.38 · INJUSDT +4.63/+4.49 · EIGENUSDT +4.60/+4.13 · RAYSOLUSDT +4.57/+4.59 · ONEUSDT +4.42/+4.35
- TRUMPUSDT +4.41/+4.10 · INITUSDT -3.96/-4.39 · KAVAUSDT +4.19/+4.18 · AGTUSDT -4.13/-4.16 · IDOLUSDT -4.12/-4.02 · PIEVERSEUSDT -3.95/+0.00
- AKEUSDT -3.93/-3.57 · RIVERUSDT -3.55/-3.24 · ERAUSDT +3.46/+3.54 · ALGOUSDT +3.40/+3.40 · BARDUSDT +3.00/+2.77 · ACEUSDT +2.99/+2.82
- BLESSUSDT -2.45/-2.52 · BLURUSDT +2.46/+2.29 · BULLAUSDT -2.27/-1.79 · WLFIUSDT +2.18/+2.00 · ICNTUSDT +1.71/+1.77 · STRKUSDT +1.28/+1.50
- MMTUSDT +1.38/+0.00 · FIGHTUSDT -1.18/-1.33 · EVAAUSDT -1.12/+0.00
- monete: paper 57, demo 52; esposizione lorda paper 300.0%, demo 269.8%; somma delle differenze 32.5% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,068.03 USDT, paper 10,994.17; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-13 00 | +0.0818% | +0.0289% | +0.0528% | 51/56 |
| 2026-12-13 08 | +0.1074% | +0.0403% | +0.0672% | 51/56 |
| 2026-12-13 16 | +0.0838% | +0.0313% | +0.0525% | 51/56 |
| 2026-12-13 altre | +0.1815% | +0.2052% | -0.0237% | 54/135 |
| 2026-12-14 00 | +0.0651% | +0.0345% | +0.0306% | 51/56 |
| 2026-12-14 08 | +0.0509% | +0.0295% | +0.0214% | 54/59 |
| 2026-12-14 16 | +0.0473% | +0.0235% | +0.0238% | 54/59 |
| 2026-12-14 altre | +0.1035% | +0.1118% | -0.0082% | 48/141 |
| 2026-12-15 00 | +0.0459% | +0.0234% | +0.0225% | 54/59 |
| 2026-12-15 altre | +0.0323% | +0.0370% | -0.0047% | 16/42 |

- regolamento 2026-12-15 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): XMRUSDT -0.0137/-0.0043 · ARIAUSDT +0.0128/— · SOPHUSDT +0.0117/+0.0030 · KAVAUSDT +0.0036/— · TRUMPUSDT +0.0031/+0.0014 · BARDUSDT +0.0031/+0.0011 · INJUSDT +0.0003/+0.0023 · PIEVERSEUSDT +0.0000/+0.0021 · ADAUSDT +0.0002/+0.0017 · STRKUSDT +0.0016/+0.0010 · WLDUSDT +0.0007/+0.0012 · ERAUSDT +0.0012/+0.0012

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
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |
| total_return | 1207 | 91.4% |
| pf_ex_top | 3 | 0.2% |
| regime | 22 | 1.7% |
| consistency | 17 | 1.3% |
| recovery | 64 | 4.8% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| recovery | 2737 | 8.1% |
| holdout | 153 | 0.5% |
| trades | 936 | 2.8% |
| pf_ex_top | 242 | 0.7% |
| regime | 2815 | 8.3% |
| consistency | 589 | 1.7% |
| total_return | 26463 | 78.0% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-15 04:04 UTC · coppie validate: **278** · GATE 1 pronto: True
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
