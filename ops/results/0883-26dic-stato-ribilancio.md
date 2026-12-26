# 0883-26dic-stato-ribilancio.req

_eseguito: 2026-12-26 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 67.1s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-26 04:21 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14656 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-26 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-26 03:48 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,687.29** su $10,000 (+16.87%) · costi $122.92 · funding pagato $-1,237.71
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-26 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,658.94** su $10,000 (+6.59%) · costi $102.84 · funding pagato $-1,191.98
- posizioni: 33 long, 27 short · ultimo ribilancio 2026-12-26
- ordini limite: 3541 eseguiti su 3625 · tutto a mercato sarebbe costato $196.73 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -11.1%, ASTERUSDT -10.3%, ONEUSDT -9.2%, RAYSOLUSDT -9.0%, VVVUSDT -8.7%, PROMUSDT -8.2%, SKYUSDT -8.0%, AVAXUSDT +7.9%, LITUSDT -7.9%, ARIAUSDT -7.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-26 04:10 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,270.56** su $10,000 (+12.71%) · costi $172.05 · funding pagato $-1,235.03
- posizioni: 31 long, 24 short · ultimo ribilancio 2026-12-26
- ordini limite: 3584 eseguiti su 3651 · tutto a mercato sarebbe costato $279.64 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -11.9%, ONEUSDT -10.6%, PUMPUSDT -10.3%, VVVUSDT -10.0%, PROMUSDT -9.4%, SKYUSDT -9.3%, LITUSDT -9.1%, ARIAUSDT -8.7%, SENTUSDT -8.1%, SUIUSDT +7.8%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-26 04:16 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,660.63** su $10,000 (+6.61%) · costi $146.84 · funding pagato $-1,193.66
- posizioni: 33 long, 27 short · ultimo ribilancio 2026-12-26
- ordini limite: 3442 eseguiti su 3517 · tutto a mercato sarebbe costato $188.19 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.7%, ASTERUSDT -9.9%, ONEUSDT -8.9%, RAYSOLUSDT -8.7%, VVVUSDT -8.4%, AVAXUSDT +8.2%, PROMUSDT -7.9%, SKYUSDT -7.8%, LITUSDT -7.6%, ADAUSDT +7.4%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $9,970.61 (-0.29%), 22 long e 13 short, ultimo cambio 2026-12-26
- G1 con la tendenza a metà: acceso, equity $9,711.58 (-2.88%), 33 long e 27 short, ultimo cambio 2026-12-26
- F5 con la tendenza: acceso, equity $9,521.93 (-4.78%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,524.54 (-4.75%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,522.56 (-4.77%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-26 04:19 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 1

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-26 04:00 UTC)
- equity: **$1,055.49** su $1,000.00 (+5.55%) · posizioni 31 long, 22 short · ordini limite eseguiti 1386 su 1462 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,403.40
- ultima decisione 2026-12-26: 18 ordini, eseguiti a limite 18, a mercato 0; sotto il minimo 36 variazioni (7.4% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.26%, ELSAUSDT -5.81%, EVAAUSDT -1.00%, FFUSDT -5.84%, LITUSDT -7.86%, MMTUSDT +2.23%, PIEVERSEUSDT -5.83%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -5.48% dal massimo
- margine (2026-12-26 04:00 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-26 04:00 UTC): 53 monete, scarto totale 7.4% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-26 03:51 UTC)
- equity: **$968.29** (-3.17%) · posizioni 12 long, 9 short
- avvio: 2026-12-25 18:36 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 34 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.48% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.32% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.76% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.42% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.13% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.89% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.12% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | -0.02% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.32% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.23% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.38% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | +0.00% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.64% |
| 2026-12-26 | -1.17% | -0.83% | -0.34% | +0.00% | -0.15% |

- dal 2026-11-09 (48 giorni): demo +6.06%, paper +1.85%; differenza media al giorno +0.081%, oscillazione 0.705%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.130% (con quelle monete +0.078%), oscillazione 0.431% (con 0.744%); quelle di oggi pesano nel paper G1 il 29.82% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-13 | +0.453% | +0.308% | +0.003% | +0.029% |
| 2026-12-14 | +0.267% | +0.200% | +0.024% | +0.057% |
| 2026-12-15 | +0.295% | +0.213% | +0.006% | +0.069% |
| 2026-12-16 | +0.397% | +0.535% | +0.005% | +0.010% |
| 2026-12-17 | +0.365% | +0.203% | +0.006% | +0.009% |
| 2026-12-18 | +0.301% | +0.142% | +0.005% | +0.008% |
| 2026-12-19 | +0.235% | +0.160% | +0.005% | +0.049% |
| 2026-12-20 | +0.340% | +0.167% | +0.003% | +0.007% |
| 2026-12-21 | +0.322% | +0.324% | +0.026% | +0.021% |
| 2026-12-22 | +0.350% | +0.354% | +0.007% | +0.009% |
| 2026-12-23 | +0.278% | +0.199% | +0.007% | +0.011% |
| 2026-12-24 | +0.350% | +0.205% | +0.010% | +0.043% |
| 2026-12-25 | +0.357% | +0.206% | +0.004% | +0.007% |
| 2026-12-26 | +0.140% | +0.041% | +0.005% | +0.004% |

- sul demo, dal 2026-11-07 (50 giorni): funding incassato +123.32 USDT, commissioni pagate 4.25 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-25 18:36 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 56, peso 370 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 75
Dal 2026-12-21 00:00 a 2026-12-26 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 52 monete su 52

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-21 | 897.79 | 0.2722 | 0.0303% | 63% | 37% | 108 |
| 2026-12-22 | 279.28 | 0.0785 | 0.0281% | 73% | 27% | 25 |
| 2026-12-23 | 368.53 | 0.0789 | 0.0214% | 94% | 6% | 19 |
| 2026-12-24 | 372.66 | 0.1047 | 0.0281% | 57% | 43% | 34 |
| 2026-12-25 | 133.67 | 0.0450 | 0.0337% | 54% | 46% | 21 |
| 2026-12-26 | 172.53 | 0.0480 | 0.0278% | 74% | 26% | 30 |
| 6 giorni | 2,224.46 | 0.6274 | 0.0282% | 69% | 31% | 237 |
- controllo: commissioni dagli incassi 0.6274 USDT, dalle esecuzioni 0.6274 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-21 | +3.4373 | +0.8216 | +0.9020 | +0.8834 | +0.8304 | 51/58 |
| 2026-12-22 | +3.7763 | +1.0042 | +1.0009 | +1.0888 | +0.6825 | 53/60 |
| 2026-12-23 | +2.9555 | +0.7321 | +0.5853 | +0.6425 | +0.9956 | 53/60 |
| 2026-12-24 | +3.7724 | +0.7341 | +0.9968 | +0.8946 | +1.1470 | 51/58 |
| 2026-12-25 | +3.8109 | +0.9166 | +0.9070 | +0.8718 | +1.1154 | 53/60 |
| 2026-12-26 (in corso) | +1.4780 | +1.0516 | +0.0000 | +0.0000 | +0.4265 | —/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +4.2522 | +0.6635 | +0.7018 | +0.7635 | +2.1234 | -7.56% |
| INITUSDT | +2.6129 | +0.7837 | +0.8134 | +1.0159 | +0.0000 | +1.41% |
| AGTUSDT | +1.3656 | +0.5313 | +0.3725 | +0.4618 | +0.0000 | -3.40% |
| PROMUSDT | +1.1049 | +0.2188 | +0.5229 | +0.3632 | +0.0000 | -8.16% |
| BARDUSDT | +0.9304 | +0.1702 | +0.1326 | +0.1904 | +0.4372 | +2.93% |
| JCTUSDT | +0.8497 | +0.1480 | +0.1497 | +0.1540 | +0.3982 | -3.90% |
| ONEUSDT | +0.8126 | +0.2713 | +0.2283 | +0.3131 | +0.0000 | -9.24% |
| LABUSDT | +0.7662 | +0.1826 | +0.0980 | +0.1194 | +0.3662 | -5.11% |
| IDOLUSDT | +0.7518 | +0.1126 | +0.0752 | +0.1002 | +0.4638 | -5.12% |
| ATOMUSDT | +0.5897 | +0.1814 | +0.2091 | +0.1992 | +0.0000 | +6.77% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): BTWUSDT mancante sul demo 6 giorni dal 2026-12-21, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-21, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-21, FFUSDT mancante sul demo 6 giorni dal 2026-12-21, LITUSDT mancante sul demo 6 giorni dal 2026-12-21, MMTUSDT mancante sul demo 6 giorni dal 2026-12-21, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-21
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-26 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,055.49 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -11.06/-10.74 · ASTERUSDT -10.30/-10.61 · ONEUSDT -9.24/-9.07 · RAYSOLUSDT -8.97/-8.98 · VVVUSDT -8.72/-8.80 · SKYUSDT -8.05/-8.26
- AVAXUSDT +7.89/+8.18 · PROMUSDT -8.16/-7.84 · LITUSDT -7.86/+0.00 · ARIAUSDT -7.56/-7.55 · ZROUSDT -7.29/-7.12 · 1000LUNCUSDT +7.05/+7.28
- ADAUSDT +7.17/+7.26 · SENTUSDT -7.03/-6.85 · 1000SHIBUSDT +6.91/+6.86 · SUIUSDT +6.77/+6.68 · ATOMUSDT +6.77/+6.71 · 1000BONKUSDT +6.03/+6.28
- XLMUSDT +6.23/+6.12 · OPUSDT +6.15/+6.09 · USELESSUSDT -5.91/-5.95 · FFUSDT -5.84/+0.00 · PIEVERSEUSDT -5.83/+0.00 · ELSAUSDT -5.81/+0.00
- DOTUSDT +5.80/+5.69 · APTUSDT +5.63/+5.73 · SEIUSDT +5.25/+5.64 · INJUSDT +5.35/+5.58 · BCHUSDT +5.50/+4.78 · BIGTIMEUSDT +5.25/+5.28
- IDOLUSDT -5.12/-5.28 · 1000PEPEUSDT +5.00/+5.20 · JUPUSDT +5.03/+5.19 · LABUSDT -5.11/-5.11 · FETUSDT +5.00/+4.92 · TRUMPUSDT +4.77/+4.92
- WLDUSDT +4.44/+4.77 · ONDOUSDT +4.34/+4.29 · EIGENUSDT +4.03/+4.20 · MONUSDT +4.01/+4.09 · AKEUSDT -3.63/-3.93 · JCTUSDT -3.90/-3.81
- ALGOUSDT +3.25/+3.50 · AGTUSDT -3.40/-3.37 · ACEUSDT +3.19/+3.06 · BARDUSDT +2.93/+3.00 · RIVERUSDT -2.85/-2.79 · BULLAUSDT -2.35/-2.17
- MMTUSDT +2.23/+0.00 · WLFIUSDT +2.17/+2.16 · SKYAIUSDT -1.49/-1.57 · CKBUSDT +1.43/+1.49 · POWERUSDT -1.47/-1.37 · INITUSDT +1.41/+1.30
- STRKUSDT +1.26/+1.26 · BTWUSDT +1.26/+0.00 · PORTALUSDT -1.11/-1.12 · EVAAUSDT -1.00/+0.00 · FIGHTUSDT -0.95/-0.75 · ATUSDT +0.52/+0.71
- monete: paper 60, demo 53; esposizione lorda paper 300.0%, demo 271.3%; somma delle differenze 37.8% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,055.49 USDT, paper 10,658.94; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-24 00 | +0.0696% | +0.0098% | +0.0597% | 53/60 |
| 2026-12-24 08 | +0.0944% | +0.0111% | +0.0833% | 51/58 |
| 2026-12-24 16 | +0.0848% | +0.0152% | +0.0695% | 51/58 |
| 2026-12-24 altre | +0.1087% | +0.1746% | -0.0659% | 51/156 |
| 2026-12-25 00 | +0.0868% | +0.0309% | +0.0559% | 51/58 |
| 2026-12-25 08 | +0.0859% | +0.0107% | +0.0753% | 53/60 |
| 2026-12-25 16 | +0.0826% | +0.0149% | +0.0677% | 53/60 |
| 2026-12-25 altre | +0.1057% | +0.1511% | -0.0454% | 54/146 |
| 2026-12-26 00 | +0.0996% | +0.0174% | +0.0822% | 53/60 |
| 2026-12-26 altre | +0.0404% | +0.0234% | +0.0170% | 17/45 |

- regolamento 2026-12-26 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ARIAUSDT +0.0277/— · INITUSDT +0.0196/— · PROMUSDT +0.0149/+0.0021 · AGTUSDT +0.0103/— · ONEUSDT +0.0055/— · SENTUSDT +0.0034/— · ATUSDT +0.0024/+0.0023 · BARDUSDT +0.0020/+0.0017 · IDOLUSDT +0.0009/+0.0019 · BTWUSDT +0.0000/+0.0019 · 1000PEPEUSDT +0.0001/+0.0018 · BULLAUSDT +0.0008/+0.0010 · AVAXUSDT -0.0008/-0.0008 · 1000SHIBUSDT -0.0008/-0.0007 · 1000LUNCUSDT -0.0007/-0.0007

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
