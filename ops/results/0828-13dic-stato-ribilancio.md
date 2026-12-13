# 0828-13dic-stato-ribilancio.req

_eseguito: 2026-12-13 04:20 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 65.4s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-13 04:19 UTC_
- macchina: disco / libero 61G su 75G (usato 17%) · memoria disponibile 14625 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-13 04:18 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-13 04:05 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,312.69** su $10,000 (+23.13%) · costi $21.38 · funding pagato $-823.38
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-07
- ordini limite: 435 eseguiti su 436 · tutto a mercato sarebbe costato $62.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.7%, HYPEUSDT -10.5%, MEGAUSDT -6.8%, ZROUSDT -6.4%, FARTCOINUSDT -6.0%, ASTERUSDT -6.0%, XMRUSDT -5.6%, XPLUSDT -5.4%, VVVUSDT -5.3%, XLMUSDT +5.3%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-13 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,760.15** su $10,000 (+7.60%) · costi $69.58 · funding pagato $-842.90
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-13
- ordini limite: 2780 eseguiti su 2843 · tutto a mercato sarebbe costato $147.25 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.8%, AEROUSDT -12.4%, MEGAUSDT -9.9%, MAGMAUSDT -9.6%, AINUSDT -9.2%, FARTCOINUSDT -8.5%, VVVUSDT -7.6%, XMRUSDT -7.4%, UAIUSDT -7.2%, ADAUSDT +7.0%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-13 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$10,848.40** su $10,000 (+8.48%) · costi $82.69 · funding pagato $-830.80
- posizioni: 28 long, 24 short · ultimo ribilancio 2026-12-13
- ordini limite: 2871 eseguiti su 2900 · tutto a mercato sarebbe costato $202.56 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -14.0%, MEGAUSDT -11.1%, MAGMAUSDT -10.7%, AINUSDT -10.3%, PROMUSDT -8.8%, VVVUSDT -8.5%, XMRUSDT -8.3%, UAIUSDT -8.1%, ADAUSDT +7.5%, AVAXUSDT +7.5%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-13 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,811.15** su $10,000 (+8.11%) · costi $78.31 · funding pagato $-844.96
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-13
- ordini limite: 2702 eseguiti su 2735 · tutto a mercato sarebbe costato $138.43 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.6%, AEROUSDT -13.2%, MEGAUSDT -10.6%, MAGMAUSDT -10.2%, AINUSDT -9.8%, FARTCOINUSDT -9.1%, VVVUSDT -8.1%, XMRUSDT -7.9%, UAIUSDT -7.7%, ONUSDT -6.9%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-13 03:26 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-13 03:19 UTC)
- equity: **$1,058.61** su $1,000.00 (+5.86%) · posizioni 30 long, 21 short · ordini limite eseguiti 1138 su 1199 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,406.52
- ultima decisione 2026-12-13: 17 ordini, eseguiti a limite 15, a mercato 2; sotto il minimo 34 variazioni (5.6% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.00%, EVAAUSDT -1.07%, MMTUSDT +1.54%, PIEVERSEUSDT -3.76%, UAIUSDT -7.23%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -5.11% dal massimo
- margine (2026-12-13 03:19 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-13 03:19 UTC): 51 monete, scarto totale 5.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 21 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | -0.74% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.46% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | -0.10% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | +0.16% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | +0.34% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -1.74% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | +0.09% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.06% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.03% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.27% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.82% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.54% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.26% |
| 2026-12-13 | -0.03% | -0.52% | +0.49% | +0.00% | +0.47% |

- dal 2026-11-09 (35 giorni): demo +6.37%, paper +2.82%; differenza media al giorno +0.094%, oscillazione 0.694%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.130% (con quelle monete +0.184%), oscillazione 0.739% (con 0.581%); quelle di oggi pesano nel paper G1 il 18.61% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-12 | +0.543% | +0.337% | +0.004% | +0.033% |
| 2026-12-13 | +0.082% | +0.061% | +0.003% | +0.029% |

- sul demo, dal 2026-11-07 (37 giorni): funding incassato +76.58 USDT, commissioni pagate 3.04 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-10 06:16 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 53, peso 355 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 175
Dal 2026-12-08 00:00 a 2026-12-13 04:19 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 49 monete su 49

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-08 | 973.02 | 0.2529 | 0.0260% | 73% | 27% | 142 |
| 2026-12-09 | 118.94 | 0.0279 | 0.0235% | 63% | 37% | 23 |
| 2026-12-10 | 425.49 | 0.1303 | 0.0306% | 50% | 50% | 48 |
| 2026-12-11 | 111.86 | 0.0470 | 0.0420% | 19% | 81% | 10 |
| 2026-12-12 | 153.76 | 0.0447 | 0.0291% | 63% | 37% | 24 |
| 2026-12-13 | 115.85 | 0.0304 | 0.0262% | 63% | 37% | 22 |
| 6 giorni | 1,898.92 | 0.5331 | 0.0281% | 63% | 37% | 269 |
- controllo: commissioni dagli incassi 0.5331 USDT, dalle esecuzioni 0.5331 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-08 | +2.9435 | +0.4668 | +0.7094 | +0.5468 | +1.2204 | 52/57 |
| 2026-12-09 | +2.8896 | +0.6713 | +0.7936 | +0.5941 | +0.8307 | 50/55 |
| 2026-12-10 | +3.2305 | +0.8428 | +0.6562 | +0.7108 | +1.0207 | 49/54 |
| 2026-12-11 | +4.9043 | +0.5276 | +0.8434 | +1.2019 | +2.3314 | 50/55 |
| 2026-12-12 | +5.7468 | +1.1496 | +1.2040 | +1.2197 | +2.1735 | 51/56 |
| 2026-12-13 (in corso) | +1.5111 | +0.8733 | +0.0000 | +0.0000 | +0.6378 | —/56 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +3.6199 | +0.3944 | +0.4757 | +0.8147 | +1.9350 | +3.19% |
| ONUSDT | +2.7181 | +0.3900 | +0.4377 | +0.4417 | +1.4486 | -6.51% |
| ARIAUSDT | +2.6591 | +0.4134 | +0.3861 | +0.4461 | +1.4135 | -5.96% |
| HUSDT | +1.7161 | +0.2669 | +0.3396 | +0.3037 | +0.8058 | -4.89% |
| AIOTUSDT | +1.1346 | +0.6266 | +0.3981 | +0.1099 | +0.0000 | -4.53% |
| AINUSDT | +0.8252 | +0.1286 | +0.2008 | +0.0969 | +0.3989 | -9.18% |
| AEROUSDT | -0.7729 | -0.2713 | -0.2291 | -0.2725 | +0.0000 | -12.41% |
| ATOMUSDT | +0.7370 | +0.2065 | +0.2550 | +0.2754 | +0.0000 | +6.72% |
| KAVAUSDT | +0.6741 | +0.2254 | +0.2364 | +0.2124 | +0.0000 | +2.36% |
| 1000BONKUSDT | +0.5898 | +0.1715 | +0.2072 | +0.2112 | +0.0000 | +5.54% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-08, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-08, MMTUSDT mancante sul demo 6 giorni dal 2026-12-08, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-08, UAIUSDT mancante sul demo 6 giorni dal 2026-12-08
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-13 04:20 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,056.17 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -12.76/-13.09 · AEROUSDT -12.41/-12.62 · MEGAUSDT -9.90/-9.91 · MAGMAUSDT -9.56/-9.57 · AINUSDT -9.18/-9.07 · FARTCOINUSDT -8.54/-8.56
- VVVUSDT -7.57/-7.83 · XMRUSDT -7.37/-7.45 · UAIUSDT -7.23/+0.00 · 1000SHIBUSDT +6.96/+7.19 · AVAXUSDT +7.00/+7.13 · ADAUSDT +7.01/+7.13
- ATOMUSDT +6.72/+6.89 · XLMUSDT +6.59/+6.69 · USELESSUSDT -6.45/-6.62 · ONUSDT -6.51/-6.48 · DOTUSDT +5.74/+6.20 · LABUSDT -6.01/-6.12
- ARIAUSDT -5.96/-5.94 · SANDUSDT +5.85/+5.92 · NIGHTUSDT +5.85/+5.89 · 1000BONKUSDT +5.54/+5.80 · WLDUSDT +5.54/+5.70 · FETUSDT +5.61/+5.70
- BCHUSDT +5.62/+4.88 · CYBERUSDT +5.52/+5.03 · STXUSDT +5.50/+5.28 · 1000PEPEUSDT +5.29/+5.44 · SEIUSDT +5.31/+5.35 · HUSDT -4.89/-5.27
- APTUSDT +5.24/+5.25 · ELSAUSDT -5.00/+0.00 · RAYSOLUSDT +4.89/+4.94 · JUPUSDT +4.75/+4.93 · TIAUSDT +4.91/+4.82 · ONEUSDT +4.76/+4.86
- TRUMPUSDT +4.61/+4.85 · INJUSDT +4.56/+4.63 · AIOTUSDT -4.53/-4.46 · JCTUSDT -4.37/-4.38 · SOPHUSDT -4.16/-4.20 · ALGOUSDT +3.74/+3.97
- ERAUSDT +3.82/+3.54 · IDOLUSDT -3.81/-3.72 · PIEVERSEUSDT -3.76/+0.00 · AGTUSDT -3.66/-3.72 · BARDUSDT +3.19/+3.16 · WLFIUSDT +2.46/+2.08
- KAVAUSDT +2.36/+2.29 · BLESSUSDT -2.34/-2.35 · ICNTUSDT +2.07/+2.07 · BULLAUSDT -2.06/-2.03 · MMTUSDT +1.54/+0.00 · STRKUSDT +1.44/+1.42
- EVAAUSDT -1.07/+0.00 · AKEUSDT -0.88/-1.07
- monete: paper 56, demo 51; esposizione lorda paper 300.0%, demo 283.5%; somma delle differenze 26.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,056.17 USDT, paper 10,760.15; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-11 00 | +0.0500% | +0.0280% | +0.0220% | 49/54 |
| 2026-12-11 08 | +0.0799% | +0.0335% | +0.0463% | 50/55 |
| 2026-12-11 16 | +0.1138% | +0.0632% | +0.0506% | 50/55 |
| 2026-12-11 altre | +0.2207% | +0.4064% | -0.1857% | 54/123 |
| 2026-12-12 00 | +0.1088% | +0.0259% | +0.0829% | 50/55 |
| 2026-12-12 08 | +0.1140% | +0.0479% | +0.0661% | 51/56 |
| 2026-12-12 16 | +0.1155% | +0.0485% | +0.0669% | 51/56 |
| 2026-12-12 altre | +0.2058% | +0.2159% | -0.0101% | 54/135 |
| 2026-12-13 00 | +0.0827% | +0.0296% | +0.0531% | 51/56 |
| 2026-12-13 altre | +0.0604% | +0.0311% | +0.0293% | 18/42 |

- regolamento 2026-12-13 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BARDUSDT +0.0192/+0.0048 · AIOTUSDT +0.0149/+0.0029 · ARIAUSDT +0.0123/— · XMRUSDT -0.0106/— · ONUSDT +0.0091/— · ATOMUSDT +0.0064/+0.0032 · FARTCOINUSDT -0.0042/-0.0036 · 1000BONKUSDT +0.0041/+0.0013 · 1000SHIBUSDT +0.0021/+0.0013 · UAIUSDT +0.0000/+0.0021 · ERAUSDT +0.0002/+0.0014 · 1000PEPEUSDT +0.0013/+0.0014 · ADAUSDT +0.0006/+0.0012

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
| regime | 22 | 1.7% |
| recovery | 64 | 4.8% |
| pf_ex_top | 3 | 0.2% |
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| consistency | 589 | 1.7% |
| total_return | 26463 | 78.0% |
| regime | 2815 | 8.3% |
| recovery | 2737 | 8.1% |
| pf_ex_top | 242 | 0.7% |
| trades | 936 | 2.8% |
| holdout | 153 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-13 04:02 UTC · coppie validate: **278** · GATE 1 pronto: True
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
