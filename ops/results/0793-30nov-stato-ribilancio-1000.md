# 0793-30nov-stato-ribilancio-1000.req

_eseguito: 2026-11-30 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 54.4s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-11-30 04:21 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14591 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-11-30 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-11-30 04:05 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,322.61** su $10,000 (+13.23%) · costi $15.03 · funding pagato $-572.54
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-11-30 04:10 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,816.11** su $10,000 (+8.16%) · costi $41.82 · funding pagato $-556.67
- posizioni: 26 long, 26 short · ultimo ribilancio 2026-11-30
- ordini limite: 2078 eseguiti su 2097 · tutto a mercato sarebbe costato $109.54 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.4%, HYPEUSDT -8.4%, AEROUSDT -8.2%, FARTCOINUSDT -7.0%, XPLUSDT -6.9%, 1000SHIBUSDT +6.6%, XMRUSDT -6.5%, GRASSUSDT -6.2%, BCHUSDT +6.2%, XLMUSDT +6.2%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-11-30 04:15 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$10,829.97** su $10,000 (+8.30%) · costi $50.63 · funding pagato $-530.15
- posizioni: 27 long, 26 short · ultimo ribilancio 2026-11-30
- ordini limite: 2161 eseguiti su 2170 · tutto a mercato sarebbe costato $148.46 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +9.9%, HYPEUSDT -8.9%, AEROUSDT -8.7%, FARTCOINUSDT -7.4%, XPLUSDT -7.3%, XMRUSDT -6.9%, GRASSUSDT -6.6%, MEGAUSDT -6.3%, BCHUSDT +5.9%, XLMUSDT +5.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-11-30 04:19 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,107.64** su $10,000 (+11.08%) · costi $41.44 · funding pagato $-561.31
- posizioni: 26 long, 26 short · ultimo ribilancio 2026-11-30
- ordini limite: 1974 eseguiti su 1989 · tutto a mercato sarebbe costato $100.95 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.4%, HYPEUSDT -8.4%, AEROUSDT -8.1%, FARTCOINUSDT -7.0%, XPLUSDT -6.9%, 1000SHIBUSDT +6.7%, XMRUSDT -6.5%, BCHUSDT +6.2%, XLMUSDT +6.2%, GRASSUSDT -6.2%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-11-30 03:27 UTC)
- equity: **$10,313.71** su $10,000 (+3.14%) · aperte N3 0, E4 0 · chiuse 1, media +62.74% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-11-30 03:24 UTC)
- equity: **$1,045.03** su $1,000.00 (+4.50%) · posizioni 26 long, 23 short · ordini limite eseguiti 879 su 933 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,392.94
- ultima decisione 2026-11-30: 31 ordini, eseguiti a limite 30, a mercato 1; sotto il minimo 24 variazioni (6.0% del conto); monete che sul demo non ci sono: EVAAUSDT, IRYSUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): EVAAUSDT -0.70%, IRYSUSDT +2.26%, PIEVERSEUSDT -2.05%, UAIUSDT -1.68%
- stop sul conto: si chiude tutto sotto $699.67 (il più alto fra −35% dal massimo, $1,076.42, e il 65% del capitale di partenza); ora -2.92% dal massimo
- margine (2026-11-30 03:24 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-11-30 03:24 UTC): 49 monete, scarto totale 6.2% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 8 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-17 | -0.79% | -0.17% | -0.62% | +0.00% | -0.55% |
| 2026-11-18 | -0.99% | -1.50% | +0.51% | +0.00% | +0.36% |
| 2026-11-19 | -1.11% | -1.13% | +0.02% | +0.00% | +0.32% |
| 2026-11-20 | +1.88% | +1.16% | +0.72% | +0.00% | +0.74% |
| 2026-11-21 | -3.13% | -3.07% | -0.06% | +0.00% | -0.41% |
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.20% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.20% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.21% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.08% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.27% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.11% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +0.39% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +0.51% |
| 2026-11-30 | -1.30% | -2.10% | +0.80% | +0.00% | +0.47% |

- dal 2026-11-09 (22 giorni): demo +5.01%, paper +3.36%; differenza media al giorno +0.069%, oscillazione 0.767%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.095% (con quelle monete +0.264%), oscillazione 0.389% (con 0.803%); quelle di oggi pesano nel paper G1 il 6.69% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-11-17 | +0.140% | +0.139% | +0.009% | +0.008% |
| 2026-11-18 | +0.073% | +0.108% | +0.001% | +0.002% |
| 2026-11-19 | +0.160% | +0.157% | +0.006% | +0.006% |
| 2026-11-20 | +0.162% | +0.180% | +0.002% | +0.004% |
| 2026-11-21 | +0.149% | +0.142% | +0.004% | +0.005% |
| 2026-11-22 | +0.157% | +0.126% | +0.001% | +0.004% |
| 2026-11-23 | +0.205% | +0.135% | +0.012% | +0.010% |
| 2026-11-24 | +0.143% | +0.107% | +0.001% | +0.002% |
| 2026-11-25 | +0.113% | +0.104% | +0.004% | +0.003% |
| 2026-11-26 | +0.115% | +0.094% | +0.001% | +0.003% |
| 2026-11-27 | +0.138% | +0.089% | +0.002% | +0.003% |
| 2026-11-28 | +0.070% | +0.059% | +0.005% | +0.018% |
| 2026-11-29 | +0.098% | +0.120% | +0.004% | +0.027% |
| 2026-11-30 | +0.029% | +0.047% | +0.010% | +0.013% |

- sul demo, dal 2026-11-07 (24 giorni): funding incassato +35.57 USDT, commissioni pagate 1.96 USDT

## G1 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-11-28 06:33 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 44, peso 310 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 170
Dal 2026-11-25 00:00 a 2026-11-30 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 40 monete su 40

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-25 | 75.67 | 0.0350 | 0.0462% | 0% | 100% | 16 |
| 2026-11-26 | 22.67 | 0.0098 | 0.0430% | 23% | 77% | 4 |
| 2026-11-27 | 61.95 | 0.0211 | 0.0340% | 53% | 47% | 8 |
| 2026-11-28 | 126.34 | 0.0547 | 0.0433% | 8% | 92% | 7 |
| 2026-11-29 | 168.27 | 0.0440 | 0.0262% | 73% | 27% | 35 |
| 2026-11-30 | 393.98 | 0.1089 | 0.0276% | 72% | 28% | 56 |
| 6 giorni | 848.88 | 0.2734 | 0.0322% | 53% | 47% | 126 |
- controllo: commissioni dagli incassi 0.2734 USDT, dalle esecuzioni 0.2734 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-25 | +1.1032 | +0.2652 | +0.2787 | +0.2331 | +0.3262 | 53/59 |
| 2026-11-26 | +1.1537 | +0.2842 | +0.1818 | +0.3731 | +0.3146 | 52/58 |
| 2026-11-27 | +1.4250 | +0.3193 | +0.3491 | +0.2410 | +0.5156 | 52/58 |
| 2026-11-28 | +0.7519 | +0.1854 | +0.0282 | +0.1947 | +0.3436 | 52/58 |
| 2026-11-29 | +1.0405 | +0.1535 | +0.2335 | +0.2485 | +0.4050 | 53/57 |
| 2026-11-30 (in corso) | +0.4501 | +0.3015 | +0.0000 | +0.0000 | +0.1486 | —/52 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +1.4673 | +0.3290 | +0.2124 | +0.2192 | +0.7068 | -1.44% |
| ARIAUSDT | +0.8128 | +0.1294 | +0.1400 | +0.1427 | +0.4007 | -3.05% |
| APRUSDT | +0.5150 | +0.0854 | +0.0938 | +0.0821 | +0.2536 | -3.97% |
| GTCUSDT | +0.4347 | +0.1159 | +0.2204 | +0.0983 | +0.0000 | — |
| ONEUSDT | +0.4043 | +0.0987 | +0.1418 | +0.1638 | +0.0000 | +1.14% |
| ERAUSDT | +0.3665 | +0.0327 | +0.0676 | +0.0722 | +0.1941 | +3.32% |
| BLESSUSDT | +0.3353 | +0.0447 | +0.0680 | +0.0686 | +0.1539 | -1.36% |
| XMRUSDT | -0.2624 | -0.1254 | -0.1361 | -0.0009 | +0.0000 | -6.54% |
| BMTUSDT | +0.2045 | +0.0886 | +0.0545 | +0.0614 | +0.0000 | +2.62% |
| JUPUSDT | +0.2023 | +0.0688 | +0.0501 | +0.0834 | +0.0000 | +3.45% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): IRYSUSDT mancante sul demo 6 giorni dal 2026-11-25, EVAAUSDT mancante sul demo 3 giorni dal 2026-11-28, EVAAUSDT rifiutata 3 giorni dal 2026-11-25, LITUSDT rifiutata 3 giorni dal 2026-11-25, PIEVERSEUSDT mancante sul demo 3 giorni dal 2026-11-28, PIEVERSEUSDT rifiutata 3 giorni dal 2026-11-25, UAIUSDT mancante sul demo 3 giorni dal 2026-11-28, UAIUSDT rifiutata 3 giorni dal 2026-11-25, LITUSDT mancante sul demo 1 giorni dal 2026-11-28
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-11-30 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,045.03 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +10.36/+10.41 · HYPEUSDT -8.45/-8.38 · AEROUSDT -8.21/-8.37 · FARTCOINUSDT -7.01/-7.18 · XPLUSDT -6.91/-6.90 · 1000SHIBUSDT +6.62/+6.51
- XMRUSDT -6.54/-6.51 · GRASSUSDT -6.22/-6.40 · XLMUSDT +6.17/+6.21 · BCHUSDT +6.18/+5.56 · MEGAUSDT -5.96/-6.02 · ASTERUSDT -6.01/-5.97
- BEAMXUSDT -5.58/-5.58 · ADAUSDT +5.29/+5.35 · OPUSDT +4.89/+4.85 · SANDUSDT +4.86/+4.47 · APRUSDT -3.97/-4.39 · WLDUSDT +4.33/+4.36
- 1000PEPEUSDT +4.24/+4.24 · 1000BONKUSDT +4.19/+4.24 · VVVUSDT -4.21/-4.22 · APTUSDT +4.17/+4.20 · QUSDT -4.04/-4.03 · USELESSUSDT -3.89/-3.71
- SEIUSDT +3.74/+3.27 · FETUSDT +3.73/+3.61 · JUPUSDT +3.45/+3.60 · INJUSDT +3.46/+3.13 · ERAUSDT +3.32/+3.09 · MAGMAUSDT -3.25/-3.25
- TRUMPUSDT +3.08/+3.07 · ARIAUSDT -3.05/-2.73 · BIRBUSDT +2.73/+2.75 · BMTUSDT +2.62/+2.60 · LSKUSDT +2.59/+2.47 · CYBERUSDT +2.51/+2.55
- ICNTUSDT -2.44/-2.49 · IRYSUSDT +2.26/+0.00 · AIOTUSDT -2.12/-2.10 · PIEVERSEUSDT -2.05/+0.00 · AINUSDT -1.90/-1.41 · WLFIUSDT +1.81/+1.46
- UAIUSDT -1.68/+0.00 · IDOLUSDT -1.63/-1.55 · BULLAUSDT -1.44/-1.11 · HUMAUSDT +1.38/+1.02 · BLESSUSDT -1.36/-0.95 · ONEUSDT +1.14/+1.07
- INITUSDT +0.88/+0.58 · AGTUSDT -0.82/-0.79 · EVAAUSDT -0.70/+0.00 · JCTUSDT -0.56/-0.51 · AKEUSDT +0.00/+0.02
- monete: paper 52, demo 49; esposizione lorda paper 200.0%, demo 189.3%; somma delle differenze 13.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,045.03 USDT, paper 10,816.11; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-11-28 00 | +0.0177% | +0.0120% | +0.0057% | 52/58 |
| 2026-11-28 08 | +0.0027% | -0.0104% | +0.0131% | 52/58 |
| 2026-11-28 16 | +0.0186% | +0.0256% | -0.0069% | 52/58 |
| 2026-11-28 altre | +0.0329% | +0.0351% | -0.0022% | 54/132 |
| 2026-11-29 00 | +0.0147% | +0.0185% | -0.0038% | 52/58 |
| 2026-11-29 08 | +0.0223% | +0.0282% | -0.0059% | 53/57 |
| 2026-11-29 16 | +0.0238% | +0.0232% | +0.0006% | 53/57 |
| 2026-11-29 altre | +0.0388% | +0.0524% | -0.0137% | 57/129 |
| 2026-11-30 00 | +0.0289% | +0.0274% | +0.0015% | 53/57 |
| 2026-11-30 altre | +0.0142% | +0.0199% | -0.0057% | 18/38 |

- regolamento 2026-11-30 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BULLAUSDT +0.0053/+0.0040 · GTCUSDT +0.0048/+0.0014 · EVAAUSDT +0.0000/+0.0035 · WLFIUSDT +0.0003/+0.0030 · ARIAUSDT +0.0029/— · XMRUSDT +0.0005/+0.0025 · TRUMPUSDT +0.0022/+0.0012 · ERAUSDT +0.0019/+0.0021 · TRXUSDT +0.0017/+0.0016 · WLDUSDT -0.0004/+0.0013 · XLMUSDT -0.0006/+0.0007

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
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |
| regime | 22 | 1.7% |
| holdout | 1 | 0.1% |
| pf_ex_top | 3 | 0.2% |
| total_return | 1207 | 91.4% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| consistency | 589 | 1.7% |
| recovery | 2737 | 8.1% |
| total_return | 26463 | 78.0% |
| regime | 2815 | 8.3% |
| trades | 936 | 2.8% |
| pf_ex_top | 242 | 0.7% |
| holdout | 153 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-11-30 04:01 UTC · coppie validate: **278** · GATE 1 pronto: True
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
