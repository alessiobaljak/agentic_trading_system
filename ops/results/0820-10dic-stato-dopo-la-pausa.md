# 0820-10dic-stato-dopo-la-pausa.req

_eseguito: 2026-12-10 20:23 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 72.4s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-10 20:22 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14601 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-10 20:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-10 19:48 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,072.02** su $10,000 (+20.72%) · costi $21.38 · funding pagato $-741.74
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-12-07
- ordini limite: 435 eseguiti su 436 · tutto a mercato sarebbe costato $62.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.7%, HYPEUSDT -10.5%, MEGAUSDT -6.8%, ZROUSDT -6.4%, FARTCOINUSDT -6.0%, ASTERUSDT -6.0%, XMRUSDT -5.6%, XPLUSDT -5.4%, VVVUSDT -5.3%, XLMUSDT +5.3%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-10 20:10 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,978.89** su $10,000 (+9.79%) · costi $62.51 · funding pagato $-742.82
- posizioni: 31 long, 23 short · ultimo ribilancio 2026-12-10
- ordini limite: 2629 eseguiti su 2676 · tutto a mercato sarebbe costato $143.27 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.5%, AEROUSDT -14.0%, MEGAUSDT -10.5%, FARTCOINUSDT -9.6%, MAGMAUSDT -8.5%, AINUSDT -8.4%, VVVUSDT -8.3%, XMRUSDT -8.2%, UAIUSDT -7.6%, ADAUSDT +7.5%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-10 20:15 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,162.49** su $10,000 (+11.62%) · costi $70.03 · funding pagato $-729.68
- posizioni: 31 long, 22 short · ultimo ribilancio 2026-12-10
- ordini limite: 2711 eseguiti su 2733 · tutto a mercato sarebbe costato $191.28 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -16.0%, MEGAUSDT -12.1%, MAGMAUSDT -9.7%, AINUSDT -9.7%, VVVUSDT -9.5%, XMRUSDT -9.4%, UAIUSDT -8.7%, USELESSUSDT -8.1%, LABUSDT -7.8%, ADAUSDT +7.2%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-10 20:20 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,045.72** su $10,000 (+10.46%) · costi $74.78 · funding pagato $-748.35
- posizioni: 31 long, 23 short · ultimo ribilancio 2026-12-10
- ordini limite: 2538 eseguiti su 2568 · tutto a mercato sarebbe costato $134.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -15.3%, AEROUSDT -14.8%, MEGAUSDT -11.2%, FARTCOINUSDT -10.2%, MAGMAUSDT -9.0%, AINUSDT -8.9%, VVVUSDT -8.8%, XMRUSDT -8.6%, UAIUSDT -8.0%, USELESSUSDT -7.4%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-10 19:55 UTC)
- equity: **$10,839.15** su $10,000 (+8.39%) · aperte N3 0, E4 1 · chiuse 1, media +62.74% a operazione · E4 in attesa 0
- aperte: E4 BULLAUSDT +101.9% (fino al 2026-12-12)

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-10 19:53 UTC)
- equity: **$1,080.24** su $1,000.00 (+8.02%) · posizioni 29 long, 20 short · ordini limite eseguiti 1103 su 1162 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,428.15
- ultima decisione 2026-12-10: 28 ordini, eseguiti a limite 27, a mercato 1; sotto il minimo 23 variazioni (6.4% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.56%, EVAAUSDT +0.56%, MMTUSDT +1.63%, PIEVERSEUSDT -4.12%, UAIUSDT -7.58%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -3.17% dal massimo
- margine (2026-12-10 19:53 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-10 19:53 UTC): 49 monete, scarto totale 6.6% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 18 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.55% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +2.33% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.91% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +1.11% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.28% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.40% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.12% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | +0.34% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -1.88% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | +0.05% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.20% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.29% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.42% |
| 2026-12-10 | +2.03% | +1.27% | +0.75% | -0.30% | +0.78% |

- dal 2026-11-09 (32 giorni): demo +8.55%, paper +4.91%; differenza media al giorno +0.104%, oscillazione 0.720%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.380% (con quelle monete +0.373%), oscillazione 1.184% (con 0.782%); quelle di oggi pesano nel paper G1 il 19.45% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-08 | +0.278% | +0.133% | +0.024% | +0.048% |
| 2026-12-09 | +0.273% | +0.167% | +0.003% | +0.016% |
| 2026-12-10 | +0.264% | +0.132% | +0.012% | +0.020% |

- sul demo, dal 2026-11-07 (34 giorni): funding incassato +64.68 USDT, commissioni pagate 2.92 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-10 06:16 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 61, peso 395 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 100
Dal 2026-12-05 00:00 a 2026-12-10 20:22 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 57 monete su 57

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-05 | 331.58 | 0.0863 | 0.0260% | 71% | 29% | 58 |
| 2026-12-06 | 277.51 | 0.0779 | 0.0281% | 70% | 30% | 51 |
| 2026-12-07 | 710.69 | 0.2127 | 0.0299% | 58% | 42% | 65 |
| 2026-12-08 | 989.03 | 0.2529 | 0.0256% | 74% | 26% | 143 |
| 2026-12-09 | 162.51 | 0.0279 | 0.0172% | 73% | 27% | 24 |
| 2026-12-10 | 425.49 | 0.1303 | 0.0306% | 50% | 50% | 48 |
| 6 giorni | 2,896.81 | 0.7881 | 0.0272% | 66% | 34% | 389 |
- controllo: commissioni dagli incassi 0.7881 USDT, dalle esecuzioni 0.7881 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-05 | +3.4138 | +1.0254 | +0.6523 | +0.7044 | +1.0318 | 55/58 |
| 2026-12-06 | +3.0625 | +0.5519 | +0.6212 | +0.7010 | +1.1884 | 55/58 |
| 2026-12-07 | +3.5010 | +0.8855 | +0.7734 | +0.7995 | +1.0426 | 53/58 |
| 2026-12-08 | +2.9435 | +0.4668 | +0.7094 | +0.5468 | +1.2204 | 52/57 |
| 2026-12-09 | +2.8896 | +0.6713 | +0.7936 | +0.5941 | +0.8307 | 50/55 |
| 2026-12-10 (in corso) | +3.2305 | +0.8428 | +0.6562 | +0.7108 | +1.0207 | 49/54 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +1.9506 | +0.2922 | +0.2962 | +0.3089 | +1.0533 | -6.19% |
| ERAUSDT | +1.5808 | +0.3804 | +0.1111 | +0.2547 | +0.8347 | +3.70% |
| BULLAUSDT | +1.5798 | +0.6816 | +0.0789 | +0.0405 | +0.7788 | -2.29% |
| ONUSDT | +1.3650 | +0.1979 | +0.2400 | +0.2286 | +0.6985 | -5.42% |
| HUSDT | +0.7651 | +0.0936 | +0.1719 | +0.1267 | +0.3729 | -5.09% |
| XMRUSDT | +0.7133 | +0.2500 | +0.1811 | +0.2821 | +0.0000 | -8.15% |
| AIOTUSDT | +0.6556 | +0.1858 | +0.3995 | +0.0703 | +0.0000 | -5.06% |
| 1000BONKUSDT | +0.5729 | +0.1448 | +0.2202 | +0.2080 | +0.0000 | +5.85% |
| ATOMUSDT | +0.5407 | +0.1457 | +0.2195 | +0.1755 | +0.0000 | +6.96% |
| AINUSDT | +0.4842 | +0.0582 | +0.0661 | +0.1016 | +0.2582 | -8.43% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-05, UAIUSDT mancante sul demo 6 giorni dal 2026-12-05, ELSAUSDT mancante sul demo 4 giorni dal 2026-12-07, MMTUSDT mancante sul demo 4 giorni dal 2026-12-07, EVAAUSDT mancante sul demo 3 giorni dal 2026-12-08
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 5 monete su 54, peso lordo 19.45%: UAIUSDT -7.58%, ELSAUSDT -5.56%, PIEVERSEUSDT -4.12%, MMTUSDT +1.63%, EVAAUSDT +0.56%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-10 20:23 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,080.24 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -14.48/-13.51 · AEROUSDT -13.97/-12.95 · MEGAUSDT -10.54/-10.11 · FARTCOINUSDT -9.59/-9.47 · MAGMAUSDT -8.46/-8.09 · AINUSDT -8.43/-7.91
- VVVUSDT -8.28/-8.01 · XMRUSDT -8.15/-8.11 · UAIUSDT -7.58/+0.00 · ADAUSDT +7.50/+7.15 · AVAXUSDT +7.42/+6.88 · 1000SHIBUSDT +7.34/+7.12
- XLMUSDT +7.23/+6.84 · USELESSUSDT -7.04/-6.55 · ATOMUSDT +6.96/+6.80 · LABUSDT -6.83/-6.81 · ARIAUSDT -6.19/-5.43 · SANDUSDT +6.16/+5.94
- DOTUSDT +6.10/+5.98 · BCHUSDT +6.00/+4.67 · WLDUSDT +5.90/+5.66 · FETUSDT +5.83/+5.87 · 1000BONKUSDT +5.85/+5.62 · NIGHTUSDT +5.77/+5.34
- STXUSDT +5.72/+5.40 · SEIUSDT +5.66/+5.37 · ELSAUSDT -5.56/+0.00 · APTUSDT +5.55/+5.32 · ONUSDT -5.42/-5.13 · CYBERUSDT +5.38/+5.30
- HUSDT -5.09/-4.73 · AIOTUSDT -5.06/-4.15 · TIAUSDT +5.05/+4.92 · JUPUSDT +5.03/+4.78 · 1000PEPEUSDT +4.91/+4.31 · TRUMPUSDT +4.87/+4.24
- INJUSDT +4.82/+4.09 · IDOLUSDT -4.14/-4.18 · ALGOUSDT +4.08/+4.15 · PIEVERSEUSDT -4.12/+0.00 · ERAUSDT +3.70/+3.47 · JCTUSDT -3.58/-3.51
- ONEUSDT +3.54/+2.93 · BARDUSDT +2.64/+2.22 · BLESSUSDT -2.63/-2.61 · WLFIUSDT +2.60/+2.30 · KAVAUSDT +2.49/+2.25 · BULLAUSDT -2.29/-2.24
- ICNTUSDT +2.19/+2.09 · MMTUSDT +1.63/+0.00 · AGTUSDT -1.60/-1.46 · STRKUSDT +1.53/+1.09 · AKEUSDT -0.97/-1.03 · EVAAUSDT +0.56/+0.00
- monete: paper 54, demo 49; esposizione lorda paper 300.0%, demo 264.1%; somma delle differenze 36.3% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,080.24 USDT, paper 10,978.89; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-08 00 | +0.0432% | +0.0216% | +0.0217% | 53/58 |
| 2026-12-08 08 | +0.0657% | +0.0260% | +0.0396% | 52/57 |
| 2026-12-08 16 | +0.0506% | +0.0326% | +0.0180% | 52/57 |
| 2026-12-08 altre | +0.1130% | +0.0507% | +0.0623% | 54/117 |
| 2026-12-09 00 | +0.0621% | +0.0334% | +0.0288% | 52/57 |
| 2026-12-09 08 | +0.0735% | +0.0389% | +0.0346% | 50/55 |
| 2026-12-09 16 | +0.0550% | +0.0466% | +0.0084% | 50/55 |
| 2026-12-09 altre | +0.0769% | +0.0458% | +0.0311% | 51/111 |
| 2026-12-10 00 | +0.0780% | +0.0329% | +0.0451% | 50/55 |
| 2026-12-10 08 | +0.0607% | +0.0272% | +0.0335% | 49/54 |
| 2026-12-10 16 | +0.0658% | +0.0301% | +0.0357% | 49/54 |
| 2026-12-10 altre | +0.0945% | +0.0415% | +0.0530% | 54/111 |

- regolamento 2026-12-10 16, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ONUSDT +0.0103/+0.0014 · ARIAUSDT +0.0063/— · ATOMUSDT +0.0058/+0.0022 · FETUSDT +0.0052/+0.0056 · HUSDT +0.0051/— · KAVAUSDT +0.0040/+0.0012 · UAIUSDT +0.0000/+0.0019 · AINUSDT +0.0019/+0.0010 · WLDUSDT +0.0005/+0.0017 · ELSAUSDT +0.0000/+0.0012 · ERAUSDT +0.0001/+0.0010 · VVVUSDT +0.0008/+0.0010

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
| holdout | 1 | 0.1% |
| trades | 6 | 0.5% |
| recovery | 64 | 4.8% |
| total_return | 1207 | 91.4% |
| regime | 22 | 1.7% |
| consistency | 17 | 1.3% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| pf_ex_top | 242 | 0.7% |
| holdout | 153 | 0.5% |
| trades | 936 | 2.8% |
| recovery | 2737 | 8.1% |
| total_return | 26463 | 78.0% |
| regime | 2815 | 8.3% |
| consistency | 589 | 1.7% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-10 20:00 UTC · coppie validate: **278** · GATE 1 pronto: True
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
