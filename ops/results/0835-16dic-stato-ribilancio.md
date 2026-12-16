# 0835-16dic-stato-ribilancio.req

_eseguito: 2026-12-16 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 62.2s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-16 04:21 UTC_
- macchina: disco / libero 60G su 75G (usato 17%) · memoria disponibile 14509 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-16 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-16 03:27 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,242.05** su $10,000 (+22.42%) · costi $51.14 · funding pagato $-905.99
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-14
- ordini limite: 495 eseguiti su 500 · tutto a mercato sarebbe costato $80.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, SKYUSDT -9.9%, LITUSDT -9.7%, ZROUSDT -9.2%, FARTCOINUSDT -9.1%, ASTERUSDT -9.1%, PROMUSDT -8.3%, VVVUSDT -8.0%, ATOMUSDT +8.0%, XLMUSDT +7.8%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-16 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,004.85** su $10,000 (+10.05%) · costi $84.39 · funding pagato $-921.15
- posizioni: 32 long, 24 short · ultimo ribilancio 2026-12-16
- ordini limite: 2959 eseguiti su 3028 · tutto a mercato sarebbe costato $164.50 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.4%, AEROUSDT -13.9%, ASTERUSDT -10.6%, SKYUSDT -9.7%, LITUSDT -9.3%, ZROUSDT -9.0%, VVVUSDT -8.3%, PROMUSDT -8.1%, AVAXUSDT +7.6%, SOPHUSDT -7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-16 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,488.58** su $10,000 (+14.89%) · costi $109.77 · funding pagato $-918.77
- posizioni: 32 long, 22 short · ultimo ribilancio 2026-12-16
- ordini limite: 3028 eseguiti su 3065 · tutto a mercato sarebbe costato $223.13 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -15.9%, ASTERUSDT -12.1%, SKYUSDT -11.1%, LITUSDT -10.6%, ZROUSDT -10.2%, VVVUSDT -9.5%, PROMUSDT -9.2%, SOPHUSDT -8.6%, USELESSUSDT -7.9%, ARIAUSDT -7.5%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-16 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,088.22** su $10,000 (+10.88%) · costi $95.10 · funding pagato $-922.16
- posizioni: 32 long, 24 short · ultimo ribilancio 2026-12-16
- ordini limite: 2879 eseguiti su 2920 · tutto a mercato sarebbe costato $155.75 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.8%, AEROUSDT -14.3%, ASTERUSDT -10.9%, SKYUSDT -10.0%, LITUSDT -9.6%, ZROUSDT -9.3%, VVVUSDT -8.6%, PROMUSDT -8.3%, SOPHUSDT -7.8%, AVAXUSDT +7.4%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-16 03:50 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-16 03:42 UTC)
- equity: **$1,077.02** su $1,000.00 (+7.70%) · posizioni 31 long, 20 short · ordini limite eseguiti 1204 su 1272 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,424.93
- ultima decisione 2026-12-16: 9 ordini, eseguiti a limite 9, a mercato 0; sotto il minimo 44 variazioni (10.5% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.23%, EVAAUSDT -1.12%, LITUSDT -9.31%, MMTUSDT +1.38%, PIEVERSEUSDT -3.78%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -3.46% dal massimo
- margine (2026-12-16 03:42 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-16 03:42 UTC): 51 monete, scarto totale 10.6% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 24 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.46% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | -0.36% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | +0.32% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | -0.11% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.16% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.15% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.50% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.67% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.53% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.22% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.16% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.22% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.44% |
| 2026-12-16 | +1.04% | +1.06% | -0.01% | +0.00% | -0.11% |

- dal 2026-11-09 (38 giorni): demo +8.22%, paper +5.16%; differenza media al giorno +0.073%, oscillazione 0.695%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.130% (con quelle monete +0.090%), oscillazione 0.529% (con 0.663%); quelle di oggi pesano nel paper G1 il 20.82% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-15 | +0.295% | +0.213% | +0.006% | +0.069% |
| 2026-12-16 | +0.052% | +0.055% | +0.005% | +0.009% |

- sul demo, dal 2026-11-07 (40 giorni): funding incassato +87.11 USDT, commissioni pagate 3.41 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-13 06:27 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 53, peso 355 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 215
Dal 2026-12-11 00:00 a 2026-12-16 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 49 monete su 49

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-11 | 111.86 | 0.0470 | 0.0420% | 19% | 81% | 10 |
| 2026-12-12 | 140.26 | 0.0447 | 0.0319% | 59% | 41% | 21 |
| 2026-12-13 | 115.85 | 0.0304 | 0.0262% | 63% | 37% | 22 |
| 2026-12-14 | 970.14 | 0.2510 | 0.0259% | 72% | 28% | 100 |
| 2026-12-15 | 317.64 | 0.0674 | 0.0212% | 81% | 19% | 40 |
| 2026-12-16 | 240.11 | 0.0492 | 0.0205% | 97% | 3% | 45 |
| 6 giorni | 1,895.86 | 0.4897 | 0.0258% | 72% | 28% | 238 |
- controllo: commissioni dagli incassi 0.4897 USDT, dalle esecuzioni 0.4897 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-11 | +4.9043 | +0.5276 | +0.8434 | +1.2019 | +2.3314 | 50/55 |
| 2026-12-12 | +5.7468 | +1.1496 | +1.2040 | +1.2197 | +2.1735 | 51/56 |
| 2026-12-13 | +4.8547 | +0.8733 | +1.1475 | +0.8950 | +1.9388 | 51/56 |
| 2026-12-14 | +2.8501 | +0.6954 | +0.5437 | +0.5051 | +1.1059 | 54/59 |
| 2026-12-15 | +3.1442 | +0.4902 | +0.6531 | +0.6824 | +1.3185 | 52/57 |
| 2026-12-16 (in corso) | +0.7956 | +0.5550 | +0.0000 | +0.0000 | +0.2406 | —/56 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +6.4564 | +0.8815 | +1.2308 | +1.2428 | +3.1013 | +3.06% |
| ARIAUSDT | +3.2809 | +0.5370 | +0.5270 | +0.5558 | +1.6612 | -6.56% |
| ONUSDT | +2.0033 | +0.3438 | +0.2549 | +0.3150 | +1.0897 | — |
| XMRUSDT | -1.3615 | -0.7714 | -0.2455 | -0.3445 | +0.0000 | — |
| HUSDT | +1.3519 | +0.2524 | +0.2274 | +0.2273 | +0.6447 | — |
| AIOTUSDT | +1.0127 | +0.4783 | +0.2606 | +0.2739 | +0.0000 | — |
| ERAUSDT | +0.9709 | +0.0168 | +0.0930 | +0.2851 | +0.5761 | +3.42% |
| JCTUSDT | +0.8307 | +0.1282 | +0.1568 | +0.1398 | +0.4060 | -4.53% |
| SOPHUSDT | +0.7427 | +0.2364 | +0.2376 | +0.2687 | +0.0000 | -7.54% |
| LABUSDT | +0.6780 | +0.1528 | +0.1114 | +0.0837 | +0.3300 | -6.17% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-11, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-11, MMTUSDT mancante sul demo 6 giorni dal 2026-12-11, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-11, LITUSDT mancante sul demo 3 giorni dal 2026-12-14, UAIUSDT mancante sul demo 3 giorni dal 2026-12-11
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-16 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,077.02 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -14.42/-14.85 · AEROUSDT -13.92/-14.29 · ASTERUSDT -10.61/-10.43 · SKYUSDT -9.75/-9.85 · LITUSDT -9.31/+0.00 · VVVUSDT -8.34/-9.02
- ZROUSDT -8.99/-9.00 · PROMUSDT -8.09/-8.00 · AVAXUSDT +7.62/+7.29 · SOPHUSDT -7.54/-7.36 · ADAUSDT +7.43/+7.33 · USELESSUSDT -6.98/-6.89
- 1000SHIBUSDT +6.78/+6.66 · ARIAUSDT -6.56/-6.48 · LABUSDT -6.17/-6.52 · ATOMUSDT +6.43/+6.37 · XLMUSDT +6.15/+5.62 · SANDUSDT +5.74/+5.82
- DOTUSDT +5.74/+5.61 · 1000BONKUSDT +5.68/+5.67 · FETUSDT +5.60/+5.48 · WLDUSDT +5.48/+5.07 · APTUSDT +5.34/+5.02 · BCHUSDT +5.30/+4.65
- ELSAUSDT -5.23/+0.00 · SEIUSDT +5.14/+5.19 · 1000PEPEUSDT +5.01/+4.60 · STXUSDT +4.99/+4.79 · BERAUSDT +4.88/+4.91 · TIAUSDT +4.88/+4.81
- 1000LUNCUSDT +4.72/+4.32 · RAYSOLUSDT +4.68/+4.67 · JCTUSDT -4.53/-4.64 · INJUSDT +4.64/+4.47 · EIGENUSDT +4.60/+4.28 · TRUMPUSDT +4.36/+4.56
- ONEUSDT +4.50/+4.27 · INITUSDT -3.82/-4.35 · KAVAUSDT +4.22/+4.15 · IDOLUSDT -4.03/-3.70 · AGTUSDT -3.92/-3.75 · AKEUSDT -3.78/-3.65
- PIEVERSEUSDT -3.78/+0.00 · ERAUSDT +3.42/+3.61 · ALGOUSDT +3.33/+3.61 · RIVERUSDT -3.41/-2.91 · BARDUSDT +3.06/+2.82 · ACEUSDT +2.99/+2.76
- BLURUSDT +2.46/+2.17 · BLESSUSDT -2.36/-2.16 · BULLAUSDT -2.20/-1.74 · WLFIUSDT +2.18/+1.99 · STRKUSDT +1.27/+1.69 · MMTUSDT +1.38/+0.00
- FIGHTUSDT -1.14/-1.34 · EVAAUSDT -1.12/+0.00
- monete: paper 56, demo 51; esposizione lorda paper 300.0%, demo 275.2%; somma delle differenze 32.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,077.02 USDT, paper 11,004.85; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-14 00 | +0.0646% | +0.0345% | +0.0301% | 51/56 |
| 2026-12-14 08 | +0.0505% | +0.0295% | +0.0210% | 54/59 |
| 2026-12-14 16 | +0.0469% | +0.0234% | +0.0235% | 54/59 |
| 2026-12-14 altre | +0.1027% | +0.1117% | -0.0090% | 48/141 |
| 2026-12-15 00 | +0.0455% | +0.0233% | +0.0222% | 54/59 |
| 2026-12-15 08 | +0.0606% | +0.0247% | +0.0359% | 52/57 |
| 2026-12-15 16 | +0.0634% | +0.0276% | +0.0357% | 52/57 |
| 2026-12-15 altre | +0.1224% | +0.1353% | -0.0129% | 48/135 |
| 2026-12-16 00 | +0.0515% | +0.0270% | +0.0246% | 52/57 |
| 2026-12-16 altre | +0.0223% | +0.0279% | -0.0055% | 15/42 |

- regolamento 2026-12-16 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ARIAUSDT +0.0173/— · ERAUSDT +0.0067/+0.0087 · BARDUSDT +0.0063/+0.0018 · KAVAUSDT +0.0062/— · ATOMUSDT +0.0038/+0.0013 · AGTUSDT +0.0034/+0.0009 · SANDUSDT +0.0009/+0.0020 · JCTUSDT +0.0003/+0.0017 · IDOLUSDT +0.0016/+0.0014 · EIGENUSDT +0.0016/+0.0011 · PIEVERSEUSDT +0.0000/+0.0011 · ELSAUSDT +0.0000/+0.0009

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
| total_return | 1207 | 91.4% |
| pf_ex_top | 3 | 0.2% |
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |
| regime | 22 | 1.7% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| consistency | 589 | 1.7% |
| recovery | 2737 | 8.1% |
| holdout | 153 | 0.5% |
| pf_ex_top | 242 | 0.7% |
| regime | 2815 | 8.3% |
| total_return | 26463 | 78.0% |
| trades | 936 | 2.8% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-16 04:02 UTC · coppie validate: **278** · GATE 1 pronto: True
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
