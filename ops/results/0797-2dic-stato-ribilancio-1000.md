# 0797-2dic-stato-ribilancio-1000.req

_eseguito: 2026-12-02 04:24 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 60.5s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-02 04:23 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14533 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-02 04:23 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-02 03:27 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,497.47** su $10,000 (+14.97%) · costi $15.03 · funding pagato $-598.27
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-02 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,907.63** su $10,000 (+9.08%) · costi $45.33 · funding pagato $-581.71
- posizioni: 29 long, 26 short · ultimo ribilancio 2026-12-02
- ordini limite: 2178 eseguiti su 2206 · tutto a mercato sarebbe costato $114.38 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +15.4%, HYPEUSDT -8.3%, AEROUSDT -8.3%, XPLUSDT -7.5%, QUSDT -7.0%, FARTCOINUSDT -6.7%, XMRUSDT -6.6%, GRASSUSDT -6.0%, MEGAUSDT -6.0%, BEAMXUSDT -5.9%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-02 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$10,950.60** su $10,000 (+9.51%) · costi $55.66 · funding pagato $-556.50
- posizioni: 26 long, 27 short · ultimo ribilancio 2026-12-02
- ordini limite: 2265 eseguiti su 2280 · tutto a mercato sarebbe costato $152.58 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +17.0%, HYPEUSDT -8.3%, AEROUSDT -8.3%, XPLUSDT -7.5%, QUSDT -6.9%, FARTCOINUSDT -6.6%, XMRUSDT -6.5%, GRASSUSDT -6.0%, MEGAUSDT -6.0%, BEAMXUSDT -5.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-02 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,193.25** su $10,000 (+11.93%) · costi $48.86 · funding pagato $-586.83
- posizioni: 29 long, 26 short · ultimo ribilancio 2026-12-02
- ordini limite: 2076 eseguiti su 2098 · tutto a mercato sarebbe costato $105.76 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +16.5%, HYPEUSDT -7.8%, AEROUSDT -7.8%, XPLUSDT -7.0%, QUSDT -6.5%, FARTCOINUSDT -6.2%, XMRUSDT -6.1%, 1000SHIBUSDT +5.8%, GRASSUSDT -5.6%, MEGAUSDT -5.6%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-02 03:39 UTC)
- equity: **$10,313.71** su $10,000 (+3.14%) · aperte N3 0, E4 0 · chiuse 1, media +62.74% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-02 03:37 UTC)
- equity: **$1,050.99** su $1,000.00 (+5.10%) · posizioni 29 long, 23 short · ordini limite eseguiti 911 su 966 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,398.90
- ultima decisione 2026-12-02: 12 ordini, eseguiti a limite 11, a mercato 1; sotto il minimo 40 variazioni (9.5% del conto); monete che sul demo non ci sono: EVAAUSDT, IRYSUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): EVAAUSDT -0.66%, IRYSUSDT +1.93%, PIEVERSEUSDT -1.95%, UAIUSDT -1.84%
- stop sul conto: si chiude tutto sotto $699.67 (il più alto fra −35% dal massimo, $1,076.42, e il 65% del capitale di partenza); ora -2.36% dal massimo
- margine (2026-12-02 03:37 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-02 03:37 UTC): 52 monete, scarto totale 9.6% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 10 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-19 | -1.11% | -1.13% | +0.02% | +0.00% | +0.24% |
| 2026-11-20 | +1.88% | +1.16% | +0.72% | +0.00% | +0.77% |
| 2026-11-21 | -3.13% | -3.07% | -0.06% | +0.00% | -0.36% |
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.22% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.24% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.21% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.12% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.26% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.12% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +0.48% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +0.61% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | -0.08% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.35% |
| 2026-12-02 | -0.17% | -0.15% | -0.02% | +0.00% | +0.00% |

- dal 2026-11-09 (24 giorni): demo +5.61%, paper +4.23%; differenza media al giorno +0.052%, oscillazione 0.726%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.110% (con quelle monete +0.252%), oscillazione 0.349% (con 0.763%); quelle di oggi pesano nel paper G1 il 6.39% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-11-30 | +0.161% | +0.134% | +0.010% | +0.013% |
| 2026-12-01 | +0.160% | +0.105% | +0.008% | +0.024% |
| 2026-12-02 | +0.026% | +0.036% | +0.003% | +0.008% |

- sul demo, dal 2026-11-07 (26 giorni): funding incassato +38.92 USDT, commissioni pagate 2.08 USDT

## G1 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-11-28 06:33 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 50, peso 340 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 85
Dal 2026-11-27 00:00 a 2026-12-02 04:23 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 46 monete su 46

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-27 | 61.95 | 0.0211 | 0.0340% | 53% | 47% | 8 |
| 2026-11-28 | 126.34 | 0.0547 | 0.0433% | 8% | 92% | 7 |
| 2026-11-29 | 168.27 | 0.0440 | 0.0262% | 73% | 27% | 35 |
| 2026-11-30 | 404.91 | 0.1089 | 0.0269% | 72% | 28% | 58 |
| 2026-12-01 | 321.17 | 0.0846 | 0.0263% | 79% | 21% | 39 |
| 2026-12-02 | 107.49 | 0.0326 | 0.0303% | 54% | 46% | 19 |
| 6 giorni | 1,190.12 | 0.3458 | 0.0291% | 65% | 35% | 166 |
- controllo: commissioni dagli incassi 0.3458 USDT, dalle esecuzioni 0.3458 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-27 | +1.4250 | +0.3193 | +0.3491 | +0.2410 | +0.5156 | 52/58 |
| 2026-11-28 | +0.7519 | +0.1854 | +0.0282 | +0.1947 | +0.3436 | 52/58 |
| 2026-11-29 | +1.0405 | +0.1535 | +0.2335 | +0.2485 | +0.4050 | 53/57 |
| 2026-11-30 | +1.6996 | +0.3015 | +0.4572 | +0.4902 | +0.4506 | 49/52 |
| 2026-12-01 | +1.6842 | +0.4303 | +0.3563 | +0.3174 | +0.5802 | 49/52 |
| 2026-12-02 (in corso) | +0.4362 | +0.2711 | +0.0000 | +0.0000 | +0.1651 | —/55 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +1.4660 | +0.3347 | +0.1894 | +0.2173 | +0.7245 | -1.42% |
| ARIAUSDT | +0.9161 | +0.1382 | +0.1748 | +0.1573 | +0.4457 | -2.54% |
| APRUSDT | +0.7417 | +0.1148 | +0.1323 | +0.1051 | +0.3895 | -3.85% |
| BLESSUSDT | +0.3802 | +0.0496 | +0.0681 | +0.0754 | +0.1871 | -1.36% |
| GTCUSDT | +0.3712 | +0.1256 | +0.1697 | +0.0759 | +0.0000 | — |
| ERAUSDT | +0.3689 | +0.0358 | +0.0739 | +0.0589 | +0.2003 | +2.76% |
| ONEUSDT | +0.3441 | +0.0929 | +0.1470 | +0.1043 | +0.0000 | +0.95% |
| CYBERUSDT | +0.2336 | +0.0306 | +0.1147 | +0.0883 | +0.0000 | +2.09% |
| 1000BONKUSDT | +0.2197 | +0.0552 | +0.0613 | +0.1032 | +0.0000 | +3.43% |
| QUSDT | +0.2161 | +0.0194 | +0.0559 | +0.0261 | +0.1147 | -6.96% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): IRYSUSDT mancante sul demo 6 giorni dal 2026-11-27, EVAAUSDT mancante sul demo 5 giorni dal 2026-11-28, PIEVERSEUSDT mancante sul demo 5 giorni dal 2026-11-28, UAIUSDT mancante sul demo 5 giorni dal 2026-11-28, EVAAUSDT rifiutata 1 giorni dal 2026-11-27, LITUSDT mancante sul demo 1 giorni dal 2026-11-28, LITUSDT rifiutata 1 giorni dal 2026-11-27, PIEVERSEUSDT rifiutata 1 giorni dal 2026-11-27, UAIUSDT rifiutata 1 giorni dal 2026-11-27
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-02 04:24 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,050.99 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +15.42/+15.47 · AEROUSDT -8.32/-8.50 · HYPEUSDT -8.32/-8.35 · XPLUSDT -7.52/-7.04 · QUSDT -6.96/-7.14 · FARTCOINUSDT -6.67/-7.04
- XMRUSDT -6.56/-6.95 · BEAMXUSDT -5.91/-6.32 · MEGAUSDT -5.99/-6.06 · GRASSUSDT -6.04/-5.95 · 1000SHIBUSDT +5.41/+5.71 · BCHUSDT +5.16/+5.61
- XLMUSDT +5.09/+5.48 · DOTUSDT +4.38/+4.79 · ADAUSDT +4.36/+4.74 · OPUSDT +4.09/+4.55 · ATOMUSDT +3.98/+4.29 · VVVUSDT -4.19/-4.01
- SANDUSDT +3.95/+3.97 · APRUSDT -3.85/-3.90 · WLDUSDT +3.58/+3.82 · APTUSDT +3.45/+3.70 · 1000BONKUSDT +3.43/+3.68 · 1000PEPEUSDT +3.47/+3.61
- MAGMAUSDT -3.51/-3.59 · USELESSUSDT -3.59/-3.55 · SEIUSDT +3.15/+3.26 · NIGHTUSDT +3.16/+3.13 · INJUSDT +2.90/+3.10 · ONUSDT -2.95/-2.99
- ERAUSDT +2.76/+2.99 · LSKUSDT +2.91/+2.44 · JUPUSDT +2.87/+2.90 · BMTUSDT +2.20/+2.63 · ARIAUSDT -2.54/-2.24 · TRUMPUSDT +2.46/+2.51
- ICNTUSDT -2.40/-2.20 · BIRBUSDT +2.35/+2.31 · AIOTUSDT -2.17/-1.88 · AINUSDT -2.10/-2.09 · CYBERUSDT +2.09/+2.09 · PIEVERSEUSDT -1.95/+0.00
- IRYSUSDT +1.93/+0.00 · BULLAUSDT -1.42/-1.86 · UAIUSDT -1.84/+0.00 · IDOLUSDT -1.82/-1.48 · WLFIUSDT +1.45/+1.63 · BLESSUSDT -1.36/-1.05
- SOPHUSDT +1.17/+1.17 · HUMAUSDT +1.15/+1.06 · AGTUSDT -0.82/-1.07 · ONEUSDT +0.95/+1.05 · INITUSDT +0.74/+0.62 · EVAAUSDT -0.66/+0.00
- JCTUSDT -0.56/-0.51 · AKEUSDT +0.00/+0.02
- monete: paper 55, demo 52; esposizione lorda paper 200.0%, demo 198.1%; somma delle differenze 16.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,050.99 USDT, paper 10,907.63; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-11-30 00 | +0.0287% | +0.0271% | +0.0016% | 53/57 |
| 2026-11-30 08 | +0.0435% | +0.0267% | +0.0168% | 49/52 |
| 2026-11-30 16 | +0.0466% | +0.0264% | +0.0202% | 49/52 |
| 2026-11-30 altre | +0.0429% | +0.0542% | -0.0113% | 54/114 |
| 2026-12-01 00 | +0.0409% | +0.0285% | +0.0124% | 49/52 |
| 2026-12-01 08 | +0.0339% | +0.0127% | +0.0212% | 49/52 |
| 2026-12-01 16 | +0.0302% | +0.0173% | +0.0129% | 49/52 |
| 2026-12-01 altre | +0.0552% | +0.0470% | +0.0082% | 51/111 |
| 2026-12-02 00 | +0.0258% | +0.0232% | +0.0026% | 49/52 |
| 2026-12-02 altre | +0.0157% | +0.0132% | +0.0025% | 19/40 |

- regolamento 2026-12-02 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): TRUMPUSDT +0.0042/+0.0025 · XMRUSDT +0.0029/+0.0041 · BULLAUSDT +0.0038/+0.0022 · BMTUSDT +0.0031/— · TRXUSDT -0.0014/+0.0025 · AIOTUSDT +0.0023/— · 1000PEPEUSDT +0.0021/+0.0022 · ATOMUSDT +0.0016/+0.0007 · EVAAUSDT +0.0000/+0.0010 · QUSDT +0.0007/+0.0008 · LSKUSDT -0.0002/+0.0007 · CYBERUSDT +0.0005/+0.0006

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
| trades | 6 | 0.5% |
| recovery | 64 | 4.8% |
| holdout | 1 | 0.1% |
| regime | 22 | 1.7% |
| total_return | 1207 | 91.4% |
| consistency | 17 | 1.3% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| pf_ex_top | 242 | 0.7% |
| trades | 936 | 2.8% |
| recovery | 2737 | 8.1% |
| consistency | 589 | 1.7% |
| regime | 2815 | 8.3% |
| total_return | 26463 | 78.0% |
| holdout | 153 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-02 04:01 UTC · coppie validate: **278** · GATE 1 pronto: True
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
