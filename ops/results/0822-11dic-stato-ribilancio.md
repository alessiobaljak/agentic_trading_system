# 0822-11dic-stato-ribilancio.req

_eseguito: 2026-12-11 04:21 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 70.4s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-11 04:20 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14550 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-11 04:20 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-11 03:50 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,116.12** su $10,000 (+21.16%) · costi $21.38 · funding pagato $-744.73
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-07
- ordini limite: 435 eseguiti su 436 · tutto a mercato sarebbe costato $62.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.7%, HYPEUSDT -10.5%, MEGAUSDT -6.8%, ZROUSDT -6.4%, FARTCOINUSDT -6.0%, ASTERUSDT -6.0%, XMRUSDT -5.6%, XPLUSDT -5.4%, VVVUSDT -5.3%, XLMUSDT +5.3%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-11 04:05 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,904.21** su $10,000 (+9.04%) · costi $62.82 · funding pagato $-747.21
- posizioni: 31 long, 24 short · ultimo ribilancio 2026-12-11
- ordini limite: 2684 eseguiti su 2731 · tutto a mercato sarebbe costato $144.38 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.5%, AEROUSDT -13.4%, MEGAUSDT -10.0%, FARTCOINUSDT -9.2%, VVVUSDT -8.1%, AINUSDT -8.0%, MAGMAUSDT -8.0%, XMRUSDT -7.8%, UAIUSDT -7.5%, AVAXUSDT +7.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-11 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,035.47** su $10,000 (+10.35%) · costi $77.68 · funding pagato $-734.66
- posizioni: 33 long, 22 short · ultimo ribilancio 2026-12-11
- ordini limite: 2766 eseguiti su 2789 · tutto a mercato sarebbe costato $194.39 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -15.6%, MEGAUSDT -11.7%, PROMUSDT -9.5%, VVVUSDT -9.4%, AINUSDT -9.4%, MAGMAUSDT -9.4%, XMRUSDT -9.1%, UAIUSDT -8.7%, LABUSDT -7.6%, ONUSDT -7.4%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-11 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,977.97** su $10,000 (+9.78%) · costi $75.10 · funding pagato $-752.72
- posizioni: 31 long, 24 short · ultimo ribilancio 2026-12-11
- ordini limite: 2593 eseguiti su 2623 · tutto a mercato sarebbe costato $135.44 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.4%, AEROUSDT -14.3%, MEGAUSDT -10.7%, FARTCOINUSDT -9.8%, VVVUSDT -8.6%, AINUSDT -8.6%, MAGMAUSDT -8.6%, XMRUSDT -8.3%, UAIUSDT -8.0%, USELESSUSDT -7.2%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-11 03:57 UTC)
- equity: **$10,831.70** su $10,000 (+8.32%) · aperte N3 0, E4 1 · chiuse 1, media +62.74% a operazione · E4 in attesa 0
- aperte: E4 BULLAUSDT +100.4% (fino al 2026-12-12)

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-11 03:55 UTC)
- equity: **$1,067.13** su $1,000.00 (+6.71%) · posizioni 29 long, 21 short · ordini limite eseguiti 1112 su 1171 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,415.04
- ultima decisione 2026-12-11: 9 ordini, eseguiti a limite 9, a mercato 0; sotto il minimo 41 variazioni (10.0% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.30%, EVAAUSDT +0.56%, MMTUSDT +1.62%, PIEVERSEUSDT -3.97%, UAIUSDT -7.46%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -4.34% dal massimo
- margine (2026-12-11 03:55 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-11 03:55 UTC): 50 monete, scarto totale 10.0% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 19 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +2.32% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.91% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +1.10% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.26% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.41% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.15% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | +0.34% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -1.83% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | +0.07% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.13% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.27% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.40% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.80% |
| 2026-12-11 | +0.29% | +0.69% | -0.40% | -0.01% | -0.66% |

- dal 2026-11-09 (33 giorni): demo +7.23%, paper +4.20%; differenza media al giorno +0.084%, oscillazione 0.711%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.379% (con quelle monete +0.368%), oscillazione 1.180% (con 0.771%); quelle di oggi pesano nel paper G1 il 18.91% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-08 | +0.278% | +0.133% | +0.024% | +0.048% |
| 2026-12-09 | +0.273% | +0.167% | +0.003% | +0.016% |
| 2026-12-10 | +0.304% | +0.133% | +0.012% | +0.020% |
| 2026-12-11 | +0.049% | +0.040% | +0.004% | +0.003% |

- sul demo, dal 2026-11-07 (35 giorni): funding incassato +65.59 USDT, commissioni pagate 2.96 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-10 06:16 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 59, peso 385 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 130
Dal 2026-12-06 00:00 a 2026-12-11 04:20 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 55 monete su 55

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-06 | 277.51 | 0.0779 | 0.0281% | 70% | 30% | 51 |
| 2026-12-07 | 667.22 | 0.2127 | 0.0319% | 55% | 45% | 56 |
| 2026-12-08 | 973.02 | 0.2529 | 0.0260% | 73% | 27% | 142 |
| 2026-12-09 | 118.94 | 0.0279 | 0.0235% | 63% | 37% | 23 |
| 2026-12-10 | 425.49 | 0.1303 | 0.0306% | 50% | 50% | 48 |
| 2026-12-11 | 111.86 | 0.0470 | 0.0420% | 19% | 81% | 10 |
| 6 giorni | 2,574.03 | 0.7487 | 0.0291% | 62% | 38% | 330 |
- controllo: commissioni dagli incassi 0.7487 USDT, dalle esecuzioni 0.7487 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-06 | +3.0625 | +0.5519 | +0.6212 | +0.7010 | +1.1884 | 55/58 |
| 2026-12-07 | +3.5010 | +0.8855 | +0.7734 | +0.7995 | +1.0426 | 53/58 |
| 2026-12-08 | +2.9435 | +0.4668 | +0.7094 | +0.5468 | +1.2204 | 52/57 |
| 2026-12-09 | +2.8896 | +0.6713 | +0.7936 | +0.5941 | +0.8307 | 50/55 |
| 2026-12-10 | +3.2305 | +0.8428 | +0.6562 | +0.7108 | +1.0207 | 49/54 |
| 2026-12-11 (in corso) | +0.9181 | +0.5276 | +0.0000 | +0.0000 | +0.3906 | —/55 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +2.1179 | +0.3313 | +0.3120 | +0.3146 | +1.1599 | -6.26% |
| ONUSDT | +1.8853 | +0.2636 | +0.3162 | +0.3332 | +0.9723 | -6.37% |
| ERAUSDT | +1.5662 | +0.3766 | +0.1135 | +0.2551 | +0.8211 | +3.89% |
| HUSDT | +1.0238 | +0.1247 | +0.2101 | +0.1814 | +0.5076 | -5.09% |
| AIOTUSDT | +0.7856 | +0.3867 | +0.3833 | +0.0156 | +0.0000 | -4.82% |
| AINUSDT | +0.6816 | +0.0951 | +0.1365 | +0.1205 | +0.3295 | -8.03% |
| ATOMUSDT | +0.6140 | +0.1706 | +0.2284 | +0.2150 | +0.0000 | +6.97% |
| KAVAUSDT | +0.5811 | +0.1352 | +0.2369 | +0.2090 | +0.0000 | +2.48% |
| AEROUSDT | -0.5354 | -0.1628 | -0.1577 | -0.2149 | +0.0000 | -13.37% |
| 1000BONKUSDT | +0.5168 | +0.1355 | +0.1823 | +0.1991 | +0.0000 | +5.83% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-06, UAIUSDT mancante sul demo 6 giorni dal 2026-12-06, ELSAUSDT mancante sul demo 5 giorni dal 2026-12-07, MMTUSDT mancante sul demo 5 giorni dal 2026-12-07, EVAAUSDT mancante sul demo 4 giorni dal 2026-12-08
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-11 04:21 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,067.13 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- AEROUSDT -13.37/-13.72 · HYPEUSDT -13.55/-13.38 · MEGAUSDT -10.05/-10.19 · FARTCOINUSDT -9.16/-9.49 · XMRUSDT -7.78/-8.28 · AINUSDT -8.03/-8.11
- VVVUSDT -8.11/-7.51 · MAGMAUSDT -8.03/-8.01 · UAIUSDT -7.46/+0.00 · AVAXUSDT +7.37/+7.41 · ADAUSDT +7.36/+7.15 · 1000SHIBUSDT +7.30/+7.17
- XLMUSDT +7.09/+7.09 · LABUSDT -6.52/-7.03 · ATOMUSDT +6.97/+6.83 · USELESSUSDT -6.72/-6.52 · ONUSDT -6.37/-6.28 · ARIAUSDT -6.26/-6.28
- SANDUSDT +6.14/+5.96 · DOTUSDT +6.06/+6.06 · BCHUSDT +5.97/+4.73 · FETUSDT +5.81/+5.94 · WLDUSDT +5.83/+5.68 · 1000BONKUSDT +5.83/+5.72
- STXUSDT +5.65/+5.30 · CYBERUSDT +5.61/+5.44 · SEIUSDT +5.57/+5.32 · APTUSDT +5.51/+5.34 · NIGHTUSDT +5.50/+5.25 · ELSAUSDT -5.30/+0.00
- HUSDT -5.09/-4.88 · TIAUSDT +5.03/+4.95 · 1000PEPEUSDT +4.95/+5.01 · JUPUSDT +4.96/+4.73 · TRUMPUSDT +4.85/+4.83 · AIOTUSDT -4.82/-4.74
- INJUSDT +4.74/+4.71 · SOPHUSDT -4.44/-4.49 · ONEUSDT +4.34/+4.28 · ALGOUSDT +4.06/+4.31 · IDOLUSDT -3.95/-4.20 · PIEVERSEUSDT -3.97/+0.00
- ERAUSDT +3.89/+3.45 · JCTUSDT -3.87/-3.56 · BARDUSDT +2.66/+2.23 · WLFIUSDT +2.57/+2.15 · BLESSUSDT -2.51/-2.49 · KAVAUSDT +2.48/+2.25
- BULLAUSDT -2.19/-2.22 · ICNTUSDT +2.19/+2.13 · MMTUSDT +1.62/+0.00 · AGTUSDT -1.53/-1.35 · STRKUSDT +1.52/+1.10 · AKEUSDT -0.93/-1.00
- EVAAUSDT +0.56/+0.00
- monete: paper 55, demo 50; esposizione lorda paper 300.0%, demo 276.3%; somma delle differenze 29.4% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,067.13 USDT, paper 10,904.21; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-09 00 | +0.0629% | +0.0336% | +0.0293% | 52/57 |
| 2026-12-09 08 | +0.0744% | +0.0391% | +0.0352% | 50/55 |
| 2026-12-09 16 | +0.0557% | +0.0469% | +0.0088% | 50/55 |
| 2026-12-09 altre | +0.0778% | +0.0461% | +0.0318% | 51/111 |
| 2026-12-10 00 | +0.0790% | +0.0331% | +0.0459% | 50/55 |
| 2026-12-10 08 | +0.0615% | +0.0274% | +0.0341% | 49/54 |
| 2026-12-10 16 | +0.0666% | +0.0303% | +0.0363% | 49/54 |
| 2026-12-10 altre | +0.0956% | +0.0418% | +0.0539% | 54/111 |
| 2026-12-11 00 | +0.0494% | +0.0276% | +0.0218% | 49/54 |
| 2026-12-11 altre | +0.0366% | +0.0127% | +0.0239% | 18/38 |

- regolamento 2026-12-11 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): HUSDT +0.0091/+0.0030 · AEROUSDT -0.0082/— · ONUSDT +0.0076/— · ARIAUSDT +0.0049/— · ATOMUSDT +0.0047/+0.0016 · KAVAUSDT +0.0042/— · WLFIUSDT -0.0001/+0.0017 · PIEVERSEUSDT +0.0000/+0.0015 · ADAUSDT +0.0010/+0.0014 · FETUSDT +0.0006/+0.0013 · DOTUSDT -0.0005/+0.0012 · CYBERUSDT -0.0005/+0.0010 · SEIUSDT -0.0005/+0.0008 · WLDUSDT -0.0005/+0.0008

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
| consistency | 17 | 1.3% |
| regime | 22 | 1.7% |
| total_return | 1207 | 91.4% |
| pf_ex_top | 3 | 0.2% |
| recovery | 64 | 4.8% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| trades | 936 | 2.8% |
| holdout | 153 | 0.5% |
| consistency | 589 | 1.7% |
| regime | 2815 | 8.3% |
| total_return | 26463 | 78.0% |
| pf_ex_top | 242 | 0.7% |
| recovery | 2737 | 8.1% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-11 04:03 UTC · coppie validate: **278** · GATE 1 pronto: True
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
