# 0873-24dic-stato-ribilancio.req

_eseguito: 2026-12-24 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 67.0s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-24 04:20 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14641 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-24 04:20 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-24 03:34 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,771.36** su $10,000 (+17.71%) · costi $122.92 · funding pagato $-1,189.43
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-24 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,904.72** su $10,000 (+9.05%) · costi $101.66 · funding pagato $-1,146.31
- posizioni: 32 long, 26 short · ultimo ribilancio 2026-12-24
- ordini limite: 3420 eseguiti su 3504 · tutto a mercato sarebbe costato $192.59 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -11.7%, ASTERUSDT -10.7%, RAYSOLUSDT -9.4%, ONEUSDT -9.3%, LITUSDT -8.8%, SKYUSDT -8.5%, AVAXUSDT +8.4%, VVVUSDT -8.1%, PROMUSDT -7.8%, ADAUSDT +7.7%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-24 04:12 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,642.57** su $10,000 (+16.43%) · costi $167.87 · funding pagato $-1,179.21
- posizioni: 28 long, 27 short · ultimo ribilancio 2026-12-24
- ordini limite: 3469 eseguiti su 3535 · tutto a mercato sarebbe costato $270.03 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -10.7%, PUMPUSDT -10.3%, RAYSOLUSDT -9.4%, ONEUSDT -9.4%, LITUSDT -8.8%, 1000SHIBUSDT +8.6%, SKYUSDT -8.6%, ATOMUSDT +8.5%, SUIUSDT +8.4%, VVVUSDT -8.1%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-24 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,871.24** su $10,000 (+8.71%) · costi $135.38 · funding pagato $-1,147.55
- posizioni: 32 long, 26 short · ultimo ribilancio 2026-12-24
- ordini limite: 3327 eseguiti su 3396 · tutto a mercato sarebbe costato $184.08 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -11.2%, ASTERUSDT -10.3%, RAYSOLUSDT -9.0%, ONEUSDT -9.0%, AVAXUSDT +8.7%, LITUSDT -8.5%, SKYUSDT -8.2%, ADAUSDT +8.0%, VVVUSDT -7.8%, 1000SHIBUSDT +7.6%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,270.29 (+2.70%), 20 long e 13 short, ultimo cambio 2026-12-24
- G1 con la tendenza a metà: acceso, equity $9,930.20 (-0.70%), 32 long e 26 short, ultimo cambio 2026-12-24
- F5 con la tendenza: acceso, equity $9,769.47 (-2.31%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,771.97 (-2.28%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,766.94 (-2.33%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-24 03:57 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-24 03:45 UTC)
- equity: **$1,061.10** su $1,000.00 (+6.11%) · posizioni 30 long, 21 short · ordini limite eseguiti 1353 su 1429 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,409.01
- ultima decisione 2026-12-24: 23 ordini, eseguiti a limite 21, a mercato 2; sotto il minimo 30 variazioni (6.9% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.38%, ELSAUSDT -5.38%, EVAAUSDT -1.04%, FFUSDT -6.20%, LITUSDT -8.82%, MMTUSDT +1.93%, PIEVERSEUSDT -5.68%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.98% dal massimo
- margine (2026-12-24 03:45 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-24 03:45 UTC): 51 monete, scarto totale 7.0% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-24 03:37 UTC)
- equity: **$973.57** (-2.64%) · posizioni 12 long, 9 short
- avvio: 2026-12-23 09:37 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 32 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.52% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.34% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.45% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.28% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.67% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.50% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.25% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.82% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.06% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | +0.05% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.34% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.18% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.37% |
| 2026-12-24 | -0.13% | -0.29% | +0.16% | +0.00% | +0.24% |

- dal 2026-11-09 (46 giorni): demo +6.62%, paper +4.20%; differenza media al giorno +0.046%, oscillazione 0.683%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.004% (con quelle monete -0.074%), oscillazione 0.588% (con 0.607%); quelle di oggi pesano nel paper G1 il 30.42% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-11 | +0.451% | +0.514% | +0.004% | +0.003% |
| 2026-12-12 | +0.543% | +0.337% | +0.004% | +0.033% |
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
| 2026-12-24 | +0.069% | +0.030% | +0.010% | +0.043% |

- sul demo, dal 2026-11-07 (48 giorni): funding incassato +114.99 USDT, commissioni pagate 4.16 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-23 09:37 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 55, peso 365 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 375
Dal 2026-12-19 00:00 a 2026-12-24 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 51 monete su 51

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-19 | 232.46 | 0.0598 | 0.0257% | 76% | 24% | 40 |
| 2026-12-20 | 150.74 | 0.0328 | 0.0218% | 81% | 19% | 19 |
| 2026-12-21 | 897.79 | 0.2722 | 0.0303% | 63% | 37% | 108 |
| 2026-12-22 | 279.28 | 0.0785 | 0.0281% | 73% | 27% | 25 |
| 2026-12-23 | 368.53 | 0.0789 | 0.0214% | 94% | 6% | 19 |
| 2026-12-24 | 372.66 | 0.1047 | 0.0281% | 57% | 43% | 34 |
| 6 giorni | 2,301.46 | 0.6270 | 0.0272% | 71% | 29% | 245 |
- controllo: commissioni dagli incassi 0.6270 USDT, dalle esecuzioni 0.6270 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-19 | +2.5551 | +0.4699 | +0.4847 | +0.4367 | +1.1637 | 51/55 |
| 2026-12-20 | +3.6603 | +0.6792 | +0.6936 | +0.7547 | +1.5327 | 51/55 |
| 2026-12-21 | +3.4373 | +0.8216 | +0.9020 | +0.8834 | +0.8304 | 51/58 |
| 2026-12-22 | +3.7763 | +1.0042 | +1.0009 | +1.0888 | +0.6825 | 53/60 |
| 2026-12-23 | +2.9555 | +0.7321 | +0.5853 | +0.6425 | +0.9956 | 53/60 |
| 2026-12-24 (in corso) | +1.2116 | +0.7341 | +0.0000 | +0.0000 | +0.4775 | —/58 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +3.6191 | +0.6903 | +0.5588 | +0.6055 | +1.7646 | -7.55% |
| BARDUSDT | +2.9139 | +0.7591 | +0.3231 | +0.4886 | +1.3431 | +3.11% |
| AGTUSDT | +1.4261 | +0.5312 | +0.3320 | +0.5629 | +0.0000 | -3.54% |
| JCTUSDT | +1.0402 | +0.2092 | +0.1805 | +0.1534 | +0.4971 | -4.16% |
| PROMUSDT | +0.7498 | +0.1532 | +0.3326 | +0.2641 | +0.0000 | -7.81% |
| LABUSDT | +0.7090 | +0.1378 | +0.1110 | +0.1398 | +0.3204 | -5.45% |
| IDOLUSDT | +0.6870 | +0.0984 | +0.0779 | +0.1051 | +0.4056 | -5.56% |
| ATOMUSDT | +0.5614 | +0.1798 | +0.1785 | +0.2030 | +0.0000 | +7.27% |
| INITUSDT | +0.5080 | -0.1364 | +0.3119 | +0.3324 | +0.0000 | +1.52% |
| AKEUSDT | +0.4562 | +0.0858 | +0.0898 | +0.0592 | +0.2214 | -3.78% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-19, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-19, LITUSDT mancante sul demo 6 giorni dal 2026-12-19, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-19, BTWUSDT mancante sul demo 4 giorni dal 2026-12-21, FFUSDT mancante sul demo 4 giorni dal 2026-12-21, MMTUSDT mancante sul demo 4 giorni dal 2026-12-21
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-24 04:21 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,061.10 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -11.65/-11.50 · ASTERUSDT -10.69/-10.62 · RAYSOLUSDT -9.38/-9.40 · ONEUSDT -9.34/-9.35 · LITUSDT -8.82/+0.00 · AVAXUSDT +8.42/+8.79
- SKYUSDT -8.55/-8.46 · VVVUSDT -8.09/-8.12 · PROMUSDT -7.81/-7.90 · ADAUSDT +7.72/+7.76 · ZROUSDT -7.72/-7.68 · ARIAUSDT -7.55/-7.58
- 1000SHIBUSDT +7.35/+7.44 · 1000LUNCUSDT +7.34/+7.33 · ATOMUSDT +7.27/+7.14 · SUIUSDT +7.14/+7.12 · OPUSDT +6.56/+6.70 · 1000BONKUSDT +6.43/+6.65
- XLMUSDT +6.62/+6.59 · DOTUSDT +6.17/+6.46 · USELESSUSDT -6.17/-6.22 · FFUSDT -6.20/+0.00 · APTUSDT +5.94/+6.15 · INJUSDT +5.65/+6.02
- BCHUSDT +5.83/+4.73 · PIEVERSEUSDT -5.68/+0.00 · 1000PEPEUSDT +5.37/+5.66 · SEIUSDT +5.58/+5.63 · FETUSDT +5.36/+5.59 · IDOLUSDT -5.56/-5.52
- LABUSDT -5.45/-5.17 · ELSAUSDT -5.38/+0.00 · ONDOUSDT +4.65/+5.07 · TRUMPUSDT +4.94/+4.91 · WLDUSDT +4.76/+4.77 · EIGENUSDT +4.32/+4.33
- JCTUSDT -4.16/-4.26 · ICNTUSDT -3.97/-3.91 · MONUSDT +3.60/+3.89 · AKEUSDT -3.78/-3.78 · AGTUSDT -3.54/-3.27 · ALGOUSDT +3.49/+3.49
- ACEUSDT +3.42/+3.02 · RIVERUSDT -3.00/-3.12 · BARDUSDT +3.11/+2.85 · BIGTIMEUSDT +2.35/+2.35 · BULLAUSDT -2.33/-2.11 · WLFIUSDT +2.32/+2.13
- MMTUSDT +1.93/+0.00 · SKYAIUSDT -1.58/-1.84 · POWERUSDT -1.56/-1.48 · CKBUSDT +1.54/+1.47 · INITUSDT +1.52/+1.16 · STRKUSDT +1.37/+1.50
- BTWUSDT +1.38/+0.00 · EVAAUSDT -1.04/+0.00 · FIGHTUSDT -1.01/-0.74 · ATUSDT +0.56/+0.57
- monete: paper 58, demo 51; esposizione lorda paper 300.0%, demo 269.3%; somma delle differenze 38.5% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,061.10 USDT, paper 10,904.72; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-22 00 | +0.0946% | +0.0412% | +0.0535% | 51/58 |
| 2026-12-22 08 | +0.0943% | +0.0702% | +0.0241% | 53/60 |
| 2026-12-22 16 | +0.1026% | +0.0390% | +0.0636% | 53/60 |
| 2026-12-22 altre | +0.0643% | +0.2097% | -0.1454% | 51/161 |
| 2026-12-23 00 | +0.0690% | +0.0207% | +0.0483% | 53/60 |
| 2026-12-23 08 | +0.0552% | +0.0287% | +0.0265% | 53/60 |
| 2026-12-23 16 | +0.0605% | +0.0177% | +0.0429% | 53/60 |
| 2026-12-23 altre | +0.0938% | +0.1325% | -0.0386% | 51/159 |
| 2026-12-24 00 | +0.0692% | +0.0096% | +0.0596% | 53/60 |
| 2026-12-24 altre | +0.0450% | +0.0204% | +0.0246% | 17/46 |

- regolamento 2026-12-24 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT +0.0174/— · ARIAUSDT +0.0153/— · ONEUSDT +0.0106/— · AGTUSDT +0.0078/+0.0015 · PROMUSDT +0.0058/+0.0010 · JCTUSDT +0.0042/+0.0012 · LABUSDT +0.0037/+0.0018 · 1000PEPEUSDT +0.0008/+0.0015 · FFUSDT +0.0000/+0.0012 · PIEVERSEUSDT +0.0000/+0.0010 · LDOUSDT +0.0010/+0.0010 · AVAXUSDT -0.0009/-0.0009 · ADAUSDT +0.0002/-0.0008

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
