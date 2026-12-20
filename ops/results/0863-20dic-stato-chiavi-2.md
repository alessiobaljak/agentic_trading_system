# 0863-20dic-stato-chiavi-2.req

_eseguito: 2026-12-20 12:58 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 50.8s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-20 12:57 UTC_
- macchina: disco / libero 60G su 75G (usato 18%) · memoria disponibile 14664 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-20 12:49 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-20 12:06 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,280.96** su $10,000 (+22.81%) · costi $51.14 · funding pagato $-1,060.62
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-14
- ordini limite: 495 eseguiti su 500 · tutto a mercato sarebbe costato $80.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, SKYUSDT -9.9%, LITUSDT -9.7%, ZROUSDT -9.2%, FARTCOINUSDT -9.1%, ASTERUSDT -9.1%, PROMUSDT -8.3%, VVVUSDT -8.0%, ATOMUSDT +8.0%, XLMUSDT +7.8%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-20 12:09 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,106.60** su $10,000 (+11.07%) · costi $92.52 · funding pagato $-1,038.52
- posizioni: 30 long, 25 short · ultimo ribilancio 2026-12-20
- ordini limite: 3180 eseguiti su 3255 · tutto a mercato sarebbe costato $174.75 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.4%, ASTERUSDT -10.5%, AEROUSDT -10.5%, ETHFIUSDT -10.5%, RAYSOLUSDT -9.0%, SKYUSDT -8.3%, LITUSDT -8.0%, AVAXUSDT +8.0%, SOPHUSDT -7.9%, ADAUSDT +7.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-20 12:15 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,869.62** su $10,000 (+18.70%) · costi $142.69 · funding pagato $-1,056.14
- posizioni: 30 long, 25 short · ultimo ribilancio 2026-12-20
- ordini limite: 3240 eseguiti su 3286 · tutto a mercato sarebbe costato $248.67 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -10.5%, ETHFIUSDT -10.4%, LDOUSDT -10.4%, PUMPUSDT -9.5%, RAYSOLUSDT -9.0%, VIRTUALUSDT -8.9%, SKYUSDT -8.2%, LITUSDT -8.0%, SOPHUSDT -7.8%, ONDOUSDT +7.6%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-20 12:18 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,140.13** su $10,000 (+11.40%) · costi $101.33 · funding pagato $-1,039.13
- posizioni: 30 long, 25 short · ultimo ribilancio 2026-12-20
- ordini limite: 3101 eseguiti su 3147 · tutto a mercato sarebbe costato $166.30 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -12.6%, ASTERUSDT -10.7%, AEROUSDT -10.7%, ETHFIUSDT -10.6%, RAYSOLUSDT -9.1%, SKYUSDT -8.4%, LITUSDT -8.1%, SOPHUSDT -8.0%, AVAXUSDT +7.9%, ZROUSDT -7.5%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,507.74 (+5.08%), 21 long e 10 short, ultimo cambio 2026-12-20
- G1 con la tendenza a metà: acceso, equity $10,146.20 (+1.46%), 30 long e 25 short, ultimo cambio 2026-12-20
- F5 con la tendenza: in attesa del primo cambio, 0 long e 0 short
- F5 con la tendenza e il tetto al 30%: in attesa del primo cambio, 0 long e 0 short
- F5 con la tendenza e il tetto al 50%: in attesa del primo cambio, 0 long e 0 short

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-20 12:32 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-20 12:14 UTC)
- equity: **$1,089.66** su $1,000.00 (+8.97%) · posizioni 30 long, 21 short · ordini limite eseguiti 1265 su 1336 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,437.57
- ultima decisione 2026-12-20: 12 ordini, eseguiti a limite 11, a mercato 1; sotto il minimo 40 variazioni (7.9% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -4.62%, EVAAUSDT -0.99%, LITUSDT -8.02%, PIEVERSEUSDT -5.37%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -2.42% dal massimo
- margine (2026-12-20 12:14 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-20 12:14 UTC): 51 monete, scarto totale 7.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-20 12:32 UTC)
- equity: **$5,000.00** (+0.00%) · posizioni 0 long, 0 short
- avvio: 2026-12-20 12:32 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: decisione_g1, pesi

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 28 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.36% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.06% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.55% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.65% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.61% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.35% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.40% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.26% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.71% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.54% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.65% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.63% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.02% |
| 2026-12-20 | +0.02% | -0.16% | +0.18% | +0.00% | +0.04% |

- dal 2026-11-09 (42 giorni): demo +9.49%, paper +6.13%; differenza media al giorno +0.070%, oscillazione 0.710%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.137% (con quelle monete +0.112%), oscillazione 0.629% (con 0.703%); quelle di oggi pesano nel paper G1 il 19.00% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: MMTUSDT, UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-19 | +0.235% | +0.160% | +0.005% | +0.049% |
| 2026-12-20 | +0.235% | +0.094% | +0.003% | +0.007% |

- sul demo, dal 2026-11-07 (44 giorni): funding incassato +102.99 USDT, commissioni pagate 3.62 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-20 12:49 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 41, peso 295 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 245
Dal 2026-12-15 00:00 a 2026-12-20 12:57 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 37 monete su 37

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-15 | 261.95 | 0.0674 | 0.0257% | 77% | 23% | 29 |
| 2026-12-16 | 240.11 | 0.0492 | 0.0205% | 97% | 3% | 45 |
| 2026-12-17 | 270.26 | 0.0658 | 0.0243% | 84% | 16% | 46 |
| 2026-12-18 | 231.24 | 0.0573 | 0.0248% | 81% | 19% | 27 |
| 2026-12-19 | 232.03 | 0.0598 | 0.0258% | 76% | 24% | 39 |
| 2026-12-20 | 122.43 | 0.0328 | 0.0268% | 77% | 23% | 18 |
| 6 giorni | 1,358.02 | 0.3324 | 0.0245% | 82% | 18% | 204 |
- controllo: commissioni dagli incassi 0.3324 USDT, dalle esecuzioni 0.3324 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-15 | +3.1442 | +0.4902 | +0.6531 | +0.6824 | +1.3185 | 52/57 |
| 2026-12-16 | +4.1712 | +0.5550 | +0.9113 | +1.0736 | +1.6313 | 51/56 |
| 2026-12-17 | +3.9167 | +1.1050 | +0.8981 | +0.5402 | +1.3734 | 52/57 |
| 2026-12-18 | +3.2274 | +0.6609 | +0.6849 | +0.6749 | +1.2067 | 50/55 |
| 2026-12-19 | +2.5551 | +0.4699 | +0.4847 | +0.4367 | +1.1637 | 51/55 |
| 2026-12-20 (in corso) | +2.5570 | +0.6792 | +0.6936 | +0.0000 | +1.1841 | 51/55 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +4.2260 | +0.5888 | +0.6628 | +0.9077 | +2.0667 | +3.04% |
| ARIAUSDT | +4.2218 | +0.7568 | +0.6834 | +0.6797 | +2.1019 | -6.06% |
| JCTUSDT | +1.2487 | +0.1347 | +0.2617 | +0.1911 | +0.6612 | -3.97% |
| AGTUSDT | +1.0058 | +0.3571 | +0.2663 | +0.3825 | +0.0000 | -3.49% |
| SOPHUSDT | +0.9809 | +0.2851 | +0.4063 | +0.2895 | +0.0000 | -7.88% |
| ERAUSDT | +0.8381 | +0.0937 | +0.1150 | +0.1040 | +0.5253 | +3.76% |
| LABUSDT | +0.7749 | +0.1209 | +0.1684 | +0.1079 | +0.3777 | -5.38% |
| PROMUSDT | +0.7015 | +0.2268 | +0.3291 | +0.1456 | +0.0000 | -6.56% |
| KAVAUSDT | +0.6512 | +0.2440 | +0.1758 | +0.2314 | +0.0000 | +4.62% |
| IDOLUSDT | +0.5883 | +0.0737 | +0.1023 | +0.1264 | +0.2860 | -3.57% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-15, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-15, LITUSDT mancante sul demo 6 giorni dal 2026-12-15, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-15, MMTUSDT mancante sul demo 4 giorni dal 2026-12-15
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 4 monete su 55, peso lordo 19.00%: LITUSDT -8.02%, PIEVERSEUSDT -5.37%, ELSAUSDT -4.62%, EVAAUSDT -0.99%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-20 12:58 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,089.66 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- HYPEUSDT -12.40/-12.41 · AEROUSDT -10.48/-10.72 · ASTERUSDT -10.50/-10.36 · ETHFIUSDT -10.48/-10.20 · RAYSOLUSDT -9.00/-9.02 · SKYUSDT -8.27/-7.95
- LITUSDT -8.02/+0.00 · AVAXUSDT +7.98/+7.75 · SOPHUSDT -7.88/-7.50 · ADAUSDT +7.60/+7.84 · VVVUSDT -7.10/-7.64 · ZROUSDT -7.41/-7.28
- 1000SHIBUSDT +7.25/+7.22 · ATOMUSDT +6.91/+7.15 · SUIUSDT +6.80/+6.90 · XLMUSDT +6.65/+6.59 · PROMUSDT -6.56/-6.59 · SANDUSDT +5.97/+6.23
- 1000BONKUSDT +5.91/+6.20 · USELESSUSDT -5.45/-6.19 · 1000LUNCUSDT +6.13/+5.98 · ARIAUSDT -6.06/-5.53 · DOTUSDT +5.95/+6.02 · BCHUSDT +5.72/+4.62
- APTUSDT +5.52/+5.47 · SEIUSDT +5.52/+5.40 · INJUSDT +5.17/+5.44 · FETUSDT +5.44/+5.04 · LABUSDT -5.38/-5.43 · PIEVERSEUSDT -5.37/+0.00
- 1000PEPEUSDT +5.23/+5.26 · BERAUSDT +5.22/+4.87 · TIAUSDT +5.02/+4.91 · KAVAUSDT +4.62/+4.82 · TRUMPUSDT +4.73/+4.19 · WLDUSDT +4.64/+4.46
- ELSAUSDT -4.62/+0.00 · EIGENUSDT +4.24/+4.33 · JCTUSDT -3.97/-3.73 · ALGOUSDT +3.62/+3.89 · IDOLUSDT -3.57/-3.89 · ICNTUSDT -3.87/-3.62
- ERAUSDT +3.76/+3.67 · AGTUSDT -3.49/-3.40 · ACEUSDT +3.25/+3.12 · AKEUSDT -3.11/-2.42 · BARDUSDT +3.04/+3.09 · RIVERUSDT -2.95/-3.05
- BLURUSDT +2.72/+2.50 · WLFIUSDT +2.32/+2.20 · BULLAUSDT -2.06/-1.95 · INITUSDT +1.66/+1.92 · STRKUSDT +1.38/+1.89 · FIGHTUSDT -1.00/-1.16
- EVAAUSDT -0.99/+0.00
- monete: paper 55, demo 51; esposizione lorda paper 300.0%, demo 279.0%; somma delle differenze 31.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,089.66 USDT, paper 11,106.60; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-18 00 | +0.0607% | +0.0121% | +0.0486% | 52/57 |
| 2026-12-18 08 | +0.0629% | +0.0294% | +0.0335% | 50/55 |
| 2026-12-18 16 | +0.0619% | +0.0169% | +0.0451% | 50/55 |
| 2026-12-18 altre | +0.1107% | +0.0804% | +0.0303% | 48/132 |
| 2026-12-19 00 | +0.0431% | +0.0135% | +0.0296% | 50/55 |
| 2026-12-19 08 | +0.0445% | +0.0100% | +0.0345% | 51/55 |
| 2026-12-19 16 | +0.0401% | +0.0086% | +0.0315% | 51/55 |
| 2026-12-19 altre | +0.1068% | +0.1282% | -0.0214% | 48/132 |
| 2026-12-20 00 | +0.0623% | -0.0159% | +0.0782% | 51/55 |
| 2026-12-20 08 | +0.0637% | +0.0090% | +0.0547% | 51/55 |
| 2026-12-20 altre | +0.1087% | +0.1008% | +0.0078% | 30/85 |

- regolamento 2026-12-20 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ARIAUSDT +0.0183/+0.0010 · BARDUSDT +0.0137/+0.0025 · PROMUSDT +0.0052/— · AGTUSDT +0.0049/+0.0012 · KAVAUSDT +0.0033/— · EIGENUSDT +0.0027/— · ATOMUSDT +0.0024/+0.0011 · IDOLUSDT +0.0019/+0.0008 · ERAUSDT +0.0008/+0.0014 · TRUMPUSDT +0.0013/+0.0012 · HYPEUSDT +0.0012/+0.0006 · 1000SHIBUSDT -0.0007/-0.0007 · SUIUSDT -0.0007/-0.0007

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
