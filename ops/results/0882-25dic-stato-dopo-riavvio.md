# 0882-25dic-stato-dopo-riavvio.req

_eseguito: 2026-12-25 18:39 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 68.0s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-25 18:38 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14693 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-25 18:38 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-25 17:45 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,653.76** su $10,000 (+16.54%) · costi $122.92 · funding pagato $-1,231.20
- posizioni: 26 long, 25 short · ultimo ribilancio 2026-12-21
- ordini limite: 551 eseguiti su 565 · tutto a mercato sarebbe costato $96.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -14.7%, LDOUSDT -11.6%, ASTERUSDT -11.4%, SUIUSDT +9.7%, LITUSDT -9.5%, ATOMUSDT +9.3%, SKYUSDT -9.0%, XLMUSDT +9.0%, 1000LUNCUSDT +8.6%, 1000BONKUSDT +8.5%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-25 18:11 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,797.44** su $10,000 (+7.97%) · costi $102.38 · funding pagato $-1,184.63
- posizioni: 33 long, 27 short · ultimo ribilancio 2026-12-25
- ordini limite: 3480 eseguiti su 3564 · tutto a mercato sarebbe costato $195.13 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -11.0%, ASTERUSDT -10.2%, ONEUSDT -9.3%, RAYSOLUSDT -9.0%, AVAXUSDT +8.1%, SKYUSDT -8.0%, LITUSDT -7.9%, VVVUSDT -7.6%, PROMUSDT -7.5%, ADAUSDT +7.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-25 18:16 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,403.43** su $10,000 (+14.03%) · costi $170.96 · funding pagato $-1,226.42
- posizioni: 30 long, 24 short · ultimo ribilancio 2026-12-25
- ordini limite: 3526 eseguiti su 3593 · tutto a mercato sarebbe costato $275.84 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -12.0%, ONEUSDT -10.9%, PUMPUSDT -10.4%, SKYUSDT -9.5%, LITUSDT -9.2%, VVVUSDT -9.0%, PROMUSDT -8.8%, ARIAUSDT -8.4%, SENTUSDT -8.3%, 1000SHIBUSDT +7.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-25 18:20 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$10,791.95** su $10,000 (+7.92%) · costi $146.39 · funding pagato $-1,186.31
- posizioni: 33 long, 27 short · ultimo ribilancio 2026-12-25
- ordini limite: 3382 eseguiti su 3456 · tutto a mercato sarebbe costato $186.62 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.6%, ASTERUSDT -9.9%, ONEUSDT -9.0%, RAYSOLUSDT -8.7%, AVAXUSDT +8.4%, SKYUSDT -7.8%, ADAUSDT +7.6%, LITUSDT -7.6%, 1000LUNCUSDT +7.4%, VVVUSDT -7.4%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $9,876.66 (-1.23%), 23 long e 13 short, ultimo cambio 2026-12-25
- G1 con la tendenza a metà: acceso, equity $9,770.14 (-2.30%), 33 long e 27 short, ultimo cambio 2026-12-25
- F5 con la tendenza: acceso, equity $9,342.81 (-6.57%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 30%: acceso, equity $9,343.90 (-6.56%), 13 long e 12 short, ultimo cambio 2026-12-21
- F5 con la tendenza e il tetto al 50%: acceso, equity $9,347.61 (-6.52%), 13 long e 12 short, ultimo cambio 2026-12-21

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-25 18:08 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-25 17:56 UTC)
- equity: **$1,063.43** su $1,000.00 (+6.34%) · posizioni 31 long, 22 short · ordini limite eseguiti 1368 su 1444 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,411.34
- ultima decisione 2026-12-25: 15 ordini, eseguiti a limite 15, a mercato 0; sotto il minimo 38 variazioni (9.0% del conto); monete che sul demo non ci sono: BTWUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): BTWUSDT +1.29%, ELSAUSDT -5.72%, EVAAUSDT -0.99%, FFUSDT -5.85%, LITUSDT -7.87%, MMTUSDT +1.85%, PIEVERSEUSDT -5.59%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.77% dal massimo
- margine (2026-12-25 17:56 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-25 17:56 UTC): 53 monete, scarto totale 9.4% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-15 16:51 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.c`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2026-12-25 17:48 UTC)
- equity: **$943.94** (-5.61%) · posizioni 12 long, 9 short
- avvio: 2026-12-25 18:36 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- allarmi accesi: nessuno

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 33 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.33% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.45% |
| 2026-12-14 | -0.45% | +0.53% | -0.99% | +0.00% | -0.31% |
| 2026-12-15 | +0.01% | -0.80% | +0.80% | +0.00% | +0.74% |
| 2026-12-16 | -1.48% | -1.66% | +0.18% | +0.00% | -0.42% |
| 2026-12-17 | +2.29% | +3.14% | -0.86% | +0.00% | -0.25% |
| 2026-12-18 | -0.27% | -1.56% | +1.28% | +0.00% | +0.85% |
| 2026-12-19 | +1.70% | +2.30% | -0.60% | +0.00% | +0.08% |
| 2026-12-20 | -1.14% | -1.02% | -0.12% | +0.00% | -0.01% |
| 2026-12-21 | -0.92% | -0.51% | -0.41% | +0.00% | +0.32% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | +0.19% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.36% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.02% |
| 2026-12-25 | -1.26% | -1.55% | +0.29% | +0.00% | +0.26% |

- dal 2026-11-09 (47 giorni): demo +6.86%, paper +3.18%; differenza media al giorno +0.071%, oscillazione 0.693%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.121% (con quelle monete +0.045%), oscillazione 0.398% (con 0.671%); quelle di oggi pesano nel paper G1 il 29.16% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-24 | +0.350% | +0.205% | +0.010% | +0.043% |
| 2026-12-25 | +0.310% | +0.177% | +0.004% | +0.007% |

- sul demo, dal 2026-11-07 (49 giorni): funding incassato +121.33 USDT, commissioni pagate 4.20 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-25 18:36 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 55, peso 365 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 20
Dal 2026-12-20 00:00 a 2026-12-25 18:38 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 51 monete su 51

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-20 | 150.74 | 0.0328 | 0.0218% | 81% | 19% | 19 |
| 2026-12-21 | 897.79 | 0.2722 | 0.0303% | 63% | 37% | 108 |
| 2026-12-22 | 279.28 | 0.0785 | 0.0281% | 73% | 27% | 25 |
| 2026-12-23 | 368.53 | 0.0789 | 0.0214% | 94% | 6% | 19 |
| 2026-12-24 | 372.66 | 0.1047 | 0.0281% | 57% | 43% | 34 |
| 2026-12-25 | 133.67 | 0.0450 | 0.0337% | 54% | 46% | 21 |
| 6 giorni | 2,202.67 | 0.6122 | 0.0278% | 69% | 31% | 226 |
- controllo: commissioni dagli incassi 0.6122 USDT, dalle esecuzioni 0.6122 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-20 | +3.6603 | +0.6792 | +0.6936 | +0.7547 | +1.5327 | 51/55 |
| 2026-12-21 | +3.4373 | +0.8216 | +0.9020 | +0.8834 | +0.8304 | 51/58 |
| 2026-12-22 | +3.7763 | +1.0042 | +1.0009 | +1.0888 | +0.6825 | 53/60 |
| 2026-12-23 | +2.9555 | +0.7321 | +0.5853 | +0.6425 | +0.9956 | 53/60 |
| 2026-12-24 | +3.7724 | +0.7341 | +0.9968 | +0.8946 | +1.1470 | 51/58 |
| 2026-12-25 (in corso) | +3.3013 | +0.9166 | +0.9070 | +0.8718 | +0.6059 | 53/60 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| ARIAUSDT | +3.9657 | +0.6783 | +0.6661 | +0.6586 | +1.9626 | -7.12% |
| BARDUSDT | +2.4398 | +0.7192 | +0.2591 | +0.3460 | +1.1156 | +3.02% |
| INITUSDT | +1.4533 | +0.0442 | +0.6047 | +0.8044 | +0.0000 | +1.45% |
| AGTUSDT | +1.3271 | +0.5029 | +0.3453 | +0.4789 | +0.0000 | -3.36% |
| PROMUSDT | +1.0235 | +0.2064 | +0.4971 | +0.3200 | +0.0000 | -7.47% |
| JCTUSDT | +0.9893 | +0.2030 | +0.1418 | +0.1665 | +0.4779 | -3.94% |
| IDOLUSDT | +0.7308 | +0.1032 | +0.0926 | +0.0916 | +0.4434 | -5.29% |
| LABUSDT | +0.7231 | +0.1739 | +0.0728 | +0.1328 | +0.3436 | -5.12% |
| ATOMUSDT | +0.5948 | +0.1809 | +0.2002 | +0.2137 | +0.0000 | +6.99% |
| ONEUSDT | +0.5031 | +0.1126 | +0.1342 | +0.2563 | +0.0000 | -9.26% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-20, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-20, LITUSDT mancante sul demo 6 giorni dal 2026-12-20, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-20, BTWUSDT mancante sul demo 5 giorni dal 2026-12-21, FFUSDT mancante sul demo 5 giorni dal 2026-12-21, MMTUSDT mancante sul demo 5 giorni dal 2026-12-21
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 7 monete su 60, peso lordo 29.16%: LITUSDT -7.87%, FFUSDT -5.85%, ELSAUSDT -5.72%, PIEVERSEUSDT -5.59%, MMTUSDT +1.85%, BTWUSDT +1.29%, EVAAUSDT -0.99%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-25 18:39 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,063.43 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -11.01/-10.71 · ASTERUSDT -10.24/-10.64 · RAYSOLUSDT -8.95/-9.38 · ONEUSDT -9.26/-9.18 · AVAXUSDT +8.11/+8.32 · SKYUSDT -8.04/-8.26
- LITUSDT -7.87/+0.00 · VVVUSDT -7.63/-7.49 · ARIAUSDT -7.12/-7.52 · PROMUSDT -7.47/-7.43 · 1000SHIBUSDT +7.09/+7.45 · ADAUSDT +7.37/+7.34
- 1000LUNCUSDT +7.17/+7.31 · ZROUSDT -7.29/-7.07 · ATOMUSDT +6.99/+7.28 · SUIUSDT +6.90/+7.24 · SENTUSDT -7.06/-6.88 · XLMUSDT +6.37/+6.76
- OPUSDT +6.33/+6.71 · DOTUSDT +5.96/+6.46 · USELESSUSDT -5.99/-6.32 · 1000BONKUSDT +6.20/+6.25 · IDOLUSDT -5.29/-6.14 · FFUSDT -5.85/+0.00
- APTUSDT +5.77/+5.75 · ELSAUSDT -5.72/+0.00 · SEIUSDT +5.40/+5.64 · LABUSDT -5.12/-5.62 · FETUSDT +5.14/+5.61 · BCHUSDT +5.60/+4.79
- PIEVERSEUSDT -5.59/+0.00 · INJUSDT +5.51/+5.55 · JUPUSDT +5.16/+5.23 · 1000PEPEUSDT +5.15/+5.20 · TRUMPUSDT +4.81/+4.96 · WLDUSDT +4.57/+4.72
- JCTUSDT -3.94/-4.63 · ONDOUSDT +4.45/+4.31 · EIGENUSDT +4.16/+4.15 · AKEUSDT -3.57/-3.93 · MONUSDT +3.73/+3.92 · ICNTUSDT -3.67/-2.80
- AGTUSDT -3.36/-3.45 · ALGOUSDT +3.36/+3.44 · RIVERUSDT -2.85/-3.30 · ACEUSDT +3.28/+3.01 · BARDUSDT +3.02/+3.07 · BIGTIMEUSDT +2.26/+2.41
- BULLAUSDT -2.21/-2.15 · WLFIUSDT +2.20/+2.17 · MMTUSDT +1.85/+0.00 · CKBUSDT +1.48/+1.50 · SKYAIUSDT -1.48/-1.49 · POWERUSDT -1.47/-1.39
- INITUSDT +1.45/+1.28 · STRKUSDT +1.30/+1.21 · BTWUSDT +1.29/+0.00 · EVAAUSDT -0.99/+0.00 · FIGHTUSDT -0.95/-0.73 · ATUSDT +0.54/+0.69
- monete: paper 60, demo 53; esposizione lorda paper 300.0%, demo 276.2%; somma delle differenze 42.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,063.43 USDT, paper 10,797.44; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-23 00 | +0.0688% | +0.0209% | +0.0479% | 53/60 |
| 2026-12-23 08 | +0.0550% | +0.0290% | +0.0261% | 53/60 |
| 2026-12-23 16 | +0.0604% | +0.0178% | +0.0426% | 53/60 |
| 2026-12-23 altre | +0.0936% | +0.1338% | -0.0402% | 51/159 |
| 2026-12-24 00 | +0.0690% | +0.0097% | +0.0593% | 53/60 |
| 2026-12-24 08 | +0.0937% | +0.0110% | +0.0828% | 51/58 |
| 2026-12-24 16 | +0.0841% | +0.0150% | +0.0691% | 51/58 |
| 2026-12-24 altre | +0.1079% | +0.1724% | -0.0645% | 51/156 |
| 2026-12-25 00 | +0.0862% | +0.0305% | +0.0557% | 51/58 |
| 2026-12-25 08 | +0.0853% | +0.0105% | +0.0748% | 53/60 |
| 2026-12-25 16 | +0.0820% | +0.0147% | +0.0673% | 53/60 |
| 2026-12-25 altre | +0.0570% | +0.1214% | -0.0644% | 36/100 |

- regolamento 2026-12-25 16, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): ARIAUSDT +0.0208/— · INITUSDT +0.0195/— · PROMUSDT +0.0137/+0.0020 · AGTUSDT +0.0071/— · ONEUSDT +0.0053/— · BARDUSDT +0.0039/+0.0038 · ACEUSDT -0.0003/+0.0025 · BULLAUSDT +0.0019/+0.0011 · IDOLUSDT +0.0018/+0.0017 · ATUSDT +0.0013/+0.0012 · RIVERUSDT +0.0013/+0.0007 · AVAXUSDT -0.0008/-0.0008 · 1000SHIBUSDT -0.0007/-0.0007 · 1000LUNCUSDT -0.0007/-0.0007

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
