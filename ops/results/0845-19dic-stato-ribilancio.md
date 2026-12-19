# 0845-19dic-stato-ribilancio.req

_eseguito: 2026-12-19 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 63.3s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-19 04:21 UTC_
- macchina: disco / libero 60G su 75G (usato 18%) · memoria disponibile 14666 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-19 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-19 03:47 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,408.24** su $10,000 (+24.08%) · costi $51.14 · funding pagato $-1,029.62
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-14
- ordini limite: 495 eseguiti su 500 · tutto a mercato sarebbe costato $80.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, SKYUSDT -9.9%, LITUSDT -9.7%, ZROUSDT -9.2%, FARTCOINUSDT -9.1%, ASTERUSDT -9.1%, PROMUSDT -8.3%, VVVUSDT -8.0%, ATOMUSDT +8.0%, XLMUSDT +7.8%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-19 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,172.93** su $10,000 (+11.73%) · costi $91.77 · funding pagato $-1,014.62
- posizioni: 29 long, 26 short · ultimo ribilancio 2026-12-19
- ordini limite: 3125 eseguiti su 3199 · tutto a mercato sarebbe costato $172.25 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.6%, AEROUSDT -11.5%, ASTERUSDT -10.6%, RAYSOLUSDT -9.1%, SKYUSDT -8.3%, LITUSDT -8.2%, AVAXUSDT +8.1%, SOPHUSDT -8.0%, ADAUSDT +7.7%, ZROUSDT -7.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-19 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,666.18** su $10,000 (+16.66%) · costi $125.96 · funding pagato $-1,020.75
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-19
- ordini limite: 3186 eseguiti su 3229 · tutto a mercato sarebbe costato $244.57 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -11.2%, ETHFIUSDT -10.4%, ASTERUSDT -10.4%, PUMPUSDT -9.6%, RAYSOLUSDT -8.9%, VIRTUALUSDT -8.9%, SKYUSDT -8.1%, LITUSDT -8.0%, ONDOUSDT +7.9%, SOPHUSDT -7.8%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-19 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,189.54** su $10,000 (+11.90%) · costi $100.59 · funding pagato $-1,015.64
- posizioni: 29 long, 26 short · ultimo ribilancio 2026-12-19
- ordini limite: 3045 eseguiti su 3091 · tutto a mercato sarebbe costato $163.68 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.9%, AEROUSDT -11.8%, ASTERUSDT -10.9%, RAYSOLUSDT -9.4%, SKYUSDT -8.5%, LITUSDT -8.4%, SOPHUSDT -8.2%, ZROUSDT -7.9%, AVAXUSDT +7.8%, ADAUSDT +7.5%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-19 04:19 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-19 04:02 UTC)
- equity: **$1,097.64** su $1,000.00 (+9.76%) · posizioni 29 long, 22 short · ordini limite eseguiti 1254 su 1324 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,445.54
- ultima decisione 2026-12-19: 17 ordini, eseguiti a limite 17, a mercato 0; sotto il minimo 34 variazioni (6.9% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -4.68%, EVAAUSDT -1.00%, LITUSDT -8.17%, PIEVERSEUSDT -5.40%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -1.71% dal massimo
- margine (2026-12-19 04:02 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-19 04:02 UTC): 51 monete, scarto totale 7.1% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 27 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | -0.34% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.38% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.06% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.55% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.65% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.62% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.35% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.40% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.25% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.70% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.55% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.66% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.62% |
| 2026-12-19 | +2.47% | +2.75% | -0.28% | +0.00% | -0.07% |

- dal 2026-11-09 (41 giorni): demo +10.29%, paper +6.77%; differenza media al giorno +0.076%, oscillazione 0.713%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.174% (con quelle monete +0.153%), oscillazione 0.629% (con 0.687%); quelle di oggi pesano nel paper G1 il 19.26% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: MMTUSDT, UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-17 | +0.365% | +0.203% | +0.006% | +0.009% |
| 2026-12-18 | +0.301% | +0.142% | +0.005% | +0.008% |
| 2026-12-19 | +0.090% | +0.039% | +0.005% | +0.049% |

- sul demo, dal 2026-11-07 (43 giorni): funding incassato +98.87 USDT, commissioni pagate 3.59 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-18 06:10 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 52, peso 350 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 305
Dal 2026-12-14 00:00 a 2026-12-19 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 48 monete su 48

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-14 | 1,041.53 | 0.2510 | 0.0241% | 74% | 26% | 98 |
| 2026-12-15 | 261.95 | 0.0674 | 0.0257% | 77% | 23% | 29 |
| 2026-12-16 | 240.11 | 0.0492 | 0.0205% | 97% | 3% | 45 |
| 2026-12-17 | 270.26 | 0.0658 | 0.0243% | 84% | 16% | 46 |
| 2026-12-18 | 231.24 | 0.0573 | 0.0248% | 81% | 19% | 27 |
| 2026-12-19 | 238.61 | 0.0598 | 0.0251% | 77% | 23% | 40 |
| 6 giorni | 2,283.70 | 0.5506 | 0.0241% | 79% | 21% | 285 |
- controllo: commissioni dagli incassi 0.5506 USDT, dalle esecuzioni 0.5506 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-14 | +2.8501 | +0.6954 | +0.5437 | +0.5051 | +1.1059 | 54/59 |
| 2026-12-15 | +3.1442 | +0.4902 | +0.6531 | +0.6824 | +1.3185 | 52/57 |
| 2026-12-16 | +4.1712 | +0.5550 | +0.9113 | +1.0736 | +1.6313 | 51/56 |
| 2026-12-17 | +3.9167 | +1.1050 | +0.8981 | +0.5402 | +1.3734 | 52/57 |
| 2026-12-18 | +3.2274 | +0.6609 | +0.6849 | +0.6749 | +1.2067 | 50/55 |
| 2026-12-19 (in corso) | +0.9913 | +0.4699 | +0.0000 | +0.0000 | +0.5214 | —/55 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +4.5890 | +0.7989 | +0.7546 | +0.8795 | +2.1560 | +3.16% |
| ARIAUSDT | +3.9888 | +0.6724 | +0.6644 | +0.6459 | +2.0061 | -6.05% |
| JCTUSDT | +1.1712 | +0.1174 | +0.2376 | +0.1878 | +0.6284 | -4.03% |
| SOPHUSDT | +0.9874 | +0.3073 | +0.3939 | +0.2862 | +0.0000 | -8.01% |
| ERAUSDT | +0.8680 | +0.0912 | +0.1147 | +0.1177 | +0.5444 | +3.78% |
| AGTUSDT | +0.8492 | +0.2862 | +0.2629 | +0.3000 | +0.0000 | -3.53% |
| LABUSDT | +0.8427 | +0.1391 | +0.1496 | +0.1229 | +0.4310 | -5.47% |
| XMRUSDT | -0.7966 | -0.4608 | -0.1762 | -0.1596 | +0.0000 | — |
| PROMUSDT | +0.6859 | +0.2188 | +0.3209 | +0.1463 | +0.0000 | -6.67% |
| KAVAUSDT | +0.6539 | +0.2623 | +0.1755 | +0.2161 | +0.0000 | +4.69% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-14, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-14, LITUSDT mancante sul demo 6 giorni dal 2026-12-14, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-14, MMTUSDT mancante sul demo 5 giorni dal 2026-12-14
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-19 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,097.64 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -12.59/-12.32 · AEROUSDT -11.49/-11.50 · ASTERUSDT -10.62/-10.69 · RAYSOLUSDT -9.14/-9.03 · SKYUSDT -8.26/-8.28 · LITUSDT -8.17/+0.00
- AVAXUSDT +8.05/+7.83 · SOPHUSDT -8.01/-7.89 · ADAUSDT +7.68/+7.92 · ZROUSDT -7.65/-7.64 · 1000SHIBUSDT +7.33/+7.39 · ATOMUSDT +7.01/+7.24
- VVVUSDT -7.22/-7.14 · SUIUSDT +6.93/+6.99 · USELESSUSDT -6.20/-6.87 · XLMUSDT +6.66/+6.72 · PROMUSDT -6.67/-6.62 · SANDUSDT +6.06/+6.30
- 1000BONKUSDT +6.04/+6.11 · ARIAUSDT -6.05/-5.88 · DOTUSDT +6.01/+5.99 · BCHUSDT +5.79/+4.65 · LABUSDT -5.47/-5.67 · 1000LUNCUSDT +5.65/+5.37
- APTUSDT +5.51/+5.63 · SEIUSDT +5.57/+5.43 · WLDUSDT +4.98/+5.55 · FETUSDT +5.55/+5.31 · INJUSDT +5.31/+5.41 · PIEVERSEUSDT -5.40/+0.00
- 1000PEPEUSDT +5.30/+5.27 · BERAUSDT +5.24/+5.01 · TIAUSDT +5.07/+5.08 · TRUMPUSDT +4.76/+4.38 · KAVAUSDT +4.69/+4.62 · ELSAUSDT -4.68/+0.00
- EIGENUSDT +4.47/+4.43 · BLESSUSDT -4.02/-4.40 · JCTUSDT -4.03/-4.04 · IDOLUSDT -3.61/-3.88 · ALGOUSDT +3.63/+3.81 · AGTUSDT -3.53/-3.78
- ERAUSDT +3.78/+3.68 · ICNTUSDT -3.71/-3.72 · INITUSDT -3.20/-3.38 · BARDUSDT +3.16/+3.30 · ACEUSDT +3.27/+3.21 · AKEUSDT -3.16/-3.11
- RIVERUSDT -2.99/-3.12 · BLURUSDT +2.73/+2.61 · WLFIUSDT +2.35/+2.14 · BULLAUSDT -2.09/-2.09 · STRKUSDT +1.39/+1.72 · FIGHTUSDT -1.02/-1.08
- EVAAUSDT -1.00/+0.00
- monete: paper 55, demo 51; esposizione lorda paper 300.0%, demo 281.3%; somma delle differenze 28.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,097.64 USDT, paper 11,172.93; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-17 00 | +0.1007% | +0.0307% | +0.0700% | 51/56 |
| 2026-12-17 08 | +0.0818% | +0.0205% | +0.0613% | 52/57 |
| 2026-12-17 16 | +0.0492% | +0.0129% | +0.0363% | 52/57 |
| 2026-12-17 altre | +0.1251% | +0.1367% | -0.0115% | 48/138 |
| 2026-12-18 00 | +0.0602% | +0.0120% | +0.0482% | 52/57 |
| 2026-12-18 08 | +0.0624% | +0.0292% | +0.0332% | 50/55 |
| 2026-12-18 16 | +0.0615% | +0.0168% | +0.0447% | 50/55 |
| 2026-12-18 altre | +0.1099% | +0.0800% | +0.0300% | 48/132 |
| 2026-12-19 00 | +0.0428% | +0.0134% | +0.0294% | 50/55 |
| 2026-12-19 altre | +0.0475% | +0.0254% | +0.0221% | 16/41 |

- regolamento 2026-12-19 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ARIAUSDT +0.0158/+0.0033 · AGTUSDT +0.0101/+0.0022 · SOPHUSDT +0.0062/— · AEROUSDT -0.0057/— · JCTUSDT +0.0046/+0.0012 · BARDUSDT +0.0042/+0.0014 · PIEVERSEUSDT +0.0000/+0.0022 · RIVERUSDT +0.0021/+0.0008 · IDOLUSDT +0.0021/+0.0012 · BULLAUSDT +0.0011/+0.0010 · SANDUSDT -0.0006/+0.0009 · VVVUSDT +0.0009/+0.0008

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
| recovery | 64 | 4.8% |
| regime | 22 | 1.7% |
| pf_ex_top | 3 | 0.2% |
| consistency | 17 | 1.3% |
| total_return | 1207 | 91.4% |
| holdout | 1 | 0.1% |
| trades | 6 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| recovery | 2737 | 8.1% |
| trades | 936 | 2.8% |
| pf_ex_top | 242 | 0.7% |
| total_return | 26463 | 78.0% |
| consistency | 589 | 1.7% |
| holdout | 153 | 0.5% |
| regime | 2815 | 8.3% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-19 04:02 UTC · coppie validate: **278** · GATE 1 pronto: True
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
