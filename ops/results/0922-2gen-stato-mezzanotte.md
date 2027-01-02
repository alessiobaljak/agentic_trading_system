# 0922-2gen-stato-mezzanotte.req

_eseguito: 2027-01-02 04:24 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 67.5s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2027-01-02 04:22 UTC_
- macchina: disco / libero 58G su 75G (usato 20%) · memoria disponibile 14555 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2027-01-02 04:22 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2027-01-02 03:50 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,702.55** su $10,000 (+17.03%) · costi $132.84 · funding pagato $-1,453.99
- posizioni: 31 long, 25 short · ultimo ribilancio 2026-12-28
- ordini limite: 610 eseguiti su 626 · tutto a mercato sarebbe costato $106.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, ASTERUSDT -10.6%, LDOUSDT -10.3%, VVVUSDT -9.5%, SKYUSDT -9.4%, ATOMUSDT +8.6%, SUIUSDT +8.5%, SEIUSDT +8.5%, LITUSDT -8.3%, PROMUSDT -8.1%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2027-01-02 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,162.02** su $10,000 (+11.62%) · costi $137.44 · funding pagato $-1,407.54
- posizioni: 34 long, 27 short · ultimo ribilancio 2027-01-02
- ordini limite: 3960 eseguiti su 4057 · tutto a mercato sarebbe costato $217.02 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -10.3%, ASTERUSDT -9.9%, SKYUSDT -9.1%, VVVUSDT -8.3%, AVAXUSDT +7.8%, ELSAUSDT -7.7%, LITUSDT -7.4%, PROMUSDT -7.4%, 1000SHIBUSDT +7.2%, ADAUSDT +7.2%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2027-01-02 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,142.04** su $10,000 (+11.42%) · costi $211.81 · funding pagato $-1,479.92
- posizioni: 31 long, 26 short · ultimo ribilancio 2027-01-02
- ordini limite: 3983 eseguiti su 4068 · tutto a mercato sarebbe costato $311.41 · in attesa del controllo dell'ora: 0
- pesi maggiori: ASTERUSDT -10.6%, SKYUSDT -9.7%, PUMPUSDT -8.8%, VVVUSDT -8.8%, ELSAUSDT -8.1%, LITUSDT -7.9%, PROMUSDT -7.9%, 1000SHIBUSDT +7.6%, SUIUSDT +7.2%, SEIUSDT +7.2%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2027-01-02 04:16 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,017.37** su $10,000 (+10.17%) · costi $169.85 · funding pagato $-1,410.66
- posizioni: 34 long, 27 short · ultimo ribilancio 2027-01-02
- ordini limite: 3856 eseguiti su 3949 · tutto a mercato sarebbe costato $208.44 · in attesa del controllo dell'ora: 0
- pesi maggiori: ETHFIUSDT -9.8%, ASTERUSDT -9.5%, SKYUSDT -8.7%, AVAXUSDT +8.2%, VVVUSDT -7.9%, 1000SHIBUSDT +7.5%, ADAUSDT +7.5%, ELSAUSDT -7.3%, SUIUSDT +7.1%, LITUSDT -7.1%

## Paper con la tendenza (una riga ciascuno)
- G1 con la tendenza: acceso, equity $10,074.24 (+0.74%), 34 long e 21 short, ultimo cambio 2027-01-02
- G1 con la tendenza a metà: acceso, equity $10,051.75 (+0.52%), 34 long e 27 short, ultimo cambio 2027-01-02
- F5 con la tendenza: acceso, equity $10,545.06 (+5.45%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 30%: acceso, equity $10,587.21 (+5.87%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza e il tetto al 50%: acceso, equity $10,575.76 (+5.76%), 9 long e 8 short, ultimo cambio 2026-12-28
- F5 con la tendenza solo sulle comprate: acceso, equity $10,702.19 (+7.02%), 9 long e 24 short, ultimo cambio 2026-12-28

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2027-01-02 04:20 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2027-01-02 04:00 UTC)
- equity: **$1,063.37** su $1,000.00 (+6.34%) · posizioni 32 long, 22 short · ordini limite eseguiti 1485 su 1566 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,411.28
- ultima decisione 2027-01-02: 6 ordini, eseguiti a limite 6, a mercato 0; sotto il minimo 48 variazioni (8.8% del conto); monete che sul demo non ci sono: ALLOUSDT, BTWUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ALLOUSDT -4.47%, BTWUSDT +1.32%, EDENUSDT +0.92%, ELSAUSDT -7.66%, EVAAUSDT -2.10%, LITUSDT -7.44%, PIEVERSEUSDT -6.03%
- stop sul conto: si chiude tutto sotto $725.85 (il più alto fra −35% dal massimo, $1,116.69, e il 65% del capitale di partenza); ora -4.77% dal massimo
- margine (2027-01-02 04:00 UTC): unico su tutte le monete
- posizioni vere contro volute (2027-01-02 04:00 UTC): 54 monete, scarto totale 8.7% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-12-29 03:02 UTC): `GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}`

## F5 con la tendenza e il tetto al 50% sul secondo conto demo di Binance
- stato: **acceso** (2027-01-02 03:50 UTC)
- equity: **$980.58** (-1.94%) · posizioni 8 long, 5 short
- ordini limite eseguiti 47 su 47, finiti a mercato 0
- ultima decisione 2026-12-28: 26 ordini, a limite 26, a mercato 0; sotto il minimo 0 variazioni (0.0% del conto); rifiutati 0; non disponibili: ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT
- posizioni vere contro volute (2027-01-02 03:50 UTC): 13 monete, scarto totale 0.1% del conto
- avvio: 2027-01-01 12:27 UTC, decisione da paper_f5tb.json, indirizzo demo-fapi.binance.com
- ultimo errore (2026-12-29 15:47 UTC): `GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}`
- allarmi accesi: nessuno

## Conti paper come il demo, con i dati del mercato vero (1.000 USDT, stesso codice dei demo, nessun ordine vero)
- F5: acceso, equity 1,035.95 (+3.59%), 31 long e 25 short, ordini limite eseguiti 54 su 56, aggiornato 2027-01-02 03:51 UTC
- F5 con la tendenza: acceso, equity 1,112.76 (+11.28%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2027-01-02 03:51 UTC
- F5 con la tendenza e il tetto al 30%: acceso, equity 1,115.53 (+11.55%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2027-01-02 03:51 UTC
- F5 con la tendenza e il tetto al 50%: acceso, equity 1,112.76 (+11.28%), 9 long e 8 short, ordini limite eseguiti 16 su 17, aggiornato 2027-01-02 03:51 UTC
- F5 con la tendenza solo sulle comprate: acceso, equity 1,069.94 (+6.99%), 9 long e 24 short, ordini limite eseguiti 32 su 33, aggiornato 2027-01-02 03:51 UTC
- G1: acceso, equity 1,061.87 (+6.19%), 34 long e 27 short, ordini limite eseguiti 141 su 144, aggiornato 2027-01-02 03:51 UTC
- G1 con la tendenza: acceso, equity 998.98 (-0.10%), 34 long e 21 short, ordini limite eseguiti 174 su 181, aggiornato 2027-01-02 03:51 UTC
- G1 con la tendenza a metà: acceso, equity 1,044.55 (+4.45%), 34 long e 27 short, ordini limite eseguiti 247 su 253, aggiornato 2027-01-02 03:51 UTC
- G11: acceso, equity 1,016.80 (+1.68%), 31 long e 26 short, ordini limite eseguiti 153 su 155, aggiornato 2027-01-02 03:51 UTC
- G1 neutra: acceso, equity 1,050.81 (+5.08%), 34 long e 27 short, ordini limite eseguiti 144 su 147, aggiornato 2027-01-02 03:49 UTC
- Ordini sotto il prezzo, 4 ore: tolta dal paper; valore finale 1,000.00 USDT, 0 monete rimaste in mano, fermo dal 2026-12-29 20:26 UTC
- Ordini sotto il prezzo, 24 ore: tolta dal paper; valore finale 994.37 USDT, 4 monete rimaste in mano, fermo dal 2026-12-29 20:50 UTC
- Gemello sui dati del demo, F5 con la tendenza e il tetto al 50%: acceso, equity 1,005.89 (+0.59%), 8 long e 5 short, ordini limite eseguiti 11 su 13, aggiornato 2027-01-02 03:51 UTC
- Gemello sui dati del demo, G1: acceso, equity 1,016.04 (+1.60%), 32 long e 22 short, ordini limite eseguiti 116 su 125, aggiornato 2027-01-02 03:51 UTC
- Monete di tendenza: acceso, equity 999.19 (-0.08%), 5 casi aperti, 0 in attesa, 0 chiusi, 0 stop; non fatti: {'senza perpetuo': 5}; lista letta fino alle 2027-01-02 00:21 UTC, aggiornato 2027-01-02 03:29 UTC
  - 20270101-0421-08 aperto | 1000LUNC:0.03322 EDEN:0.04625 ARKM:0.05928 ATOM:0.946 BLUR:0.002828 SOMI:0.1843 POWER:0.09141 SAND:0.02756 AKE:0.0003598 FIL:0.4529 YB:0.0656
  - 20270101-0614-15 aperto | VIRTUAL:0.2889 PROVE:0.1045 OP:0.06431 POWER:0.09687 CETUS:0.01548 AGT:0.03769 AIOT:0.05574 AVAX:5.541 MIRA:0.02619 WLD:0.237 TRX:0.28613
  - 20270101-0820-11 aperto | ADA:0.1262 BIGTIME:0.004207 KGEN:0.07231 SEI:0.03005 AVAX:5.571 TIA:0.2566 COLLECT:0.0416 AT:0.04476 ZK:0.006661 FIGHT:0.015049 SOMI:0.1844
  - 20270101-0820-13 aperto | TURBO:0.000533 JELLYJELLY:0.03294 ATOM:0.952 AT:0.04476 SEI:0.03005 XAI:0.004482 WIF:0.1173 AKE:0.0003566 TST:0.00977 ZKP:0.02539 AVNT:0.04228
  - 20270101-1620-06 aperto | FARTCOIN:0.07242 RIVER:1.141 EVAA:0.4072 CETUS:0.01485 FOGO:0.001308 MIRA:0.02634 WLD:0.2291 DRIFT:0.006574 US:0.002663 COW:0.1382 AVAX:5.659
- Comprare i crolli: acceso, equity 1,000.00 (+0.00%), mini

[... 2875 caratteri omessi (testa e coda conservate) ...]

.92% | -0.51% | -0.41% | +0.00% | +0.26% |
| 2026-12-22 | +1.15% | +1.34% | -0.19% | +0.00% | -0.12% |
| 2026-12-23 | -1.57% | -1.49% | -0.08% | +0.00% | +0.23% |
| 2026-12-24 | +1.37% | +0.29% | +1.08% | +0.00% | -0.17% |
| 2026-12-25 | -0.83% | -2.00% | +1.17% | +0.00% | +0.71% |
| 2026-12-26 | -1.58% | -1.61% | +0.03% | +0.00% | -0.36% |
| 2026-12-27 | -0.05% | +0.53% | -0.58% | +0.00% | -0.66% |
| 2026-12-28 | -0.94% | -0.76% | -0.18% | +0.00% | -0.55% |
| 2026-12-29 | +2.89% | +4.64% | -1.76% | +0.00% | -1.61% |
| 2026-12-30 | +0.92% | +1.45% | -0.53% | +0.00% | -0.43% |
| 2026-12-31 | +1.43% | +1.83% | -0.40% | +0.00% | -0.21% |
| 2027-01-01 | -2.20% | -2.11% | -0.09% | +0.00% | +0.43% |
| 2027-01-02 | -0.80% | -0.02% | -0.78% | +0.00% | -0.30% |

- dal 2026-11-09 (55 giorni): demo +6.85%, paper +6.66%; differenza media al giorno -0.001%, oscillazione 0.721%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.197% (con quelle monete -0.203%), oscillazione 0.561% (con 0.717%); quelle di oggi pesano nel paper G1 il 29.93% lordo del conto (7 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: FFUSDT, MMTUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-20 | +0.340% | +0.167% | +0.003% | +0.007% |
| 2026-12-21 | +0.322% | +0.324% | +0.026% | +0.021% |
| 2026-12-22 | +0.350% | +0.354% | +0.007% | +0.009% |
| 2026-12-23 | +0.278% | +0.199% | +0.007% | +0.011% |
| 2026-12-24 | +0.350% | +0.205% | +0.010% | +0.043% |
| 2026-12-25 | +0.357% | +0.206% | +0.004% | +0.007% |
| 2026-12-26 | +0.402% | +0.175% | +0.005% | +0.004% |
| 2026-12-27 | +0.602% | +0.752% | +0.001% | +0.002% |
| 2026-12-28 | +0.430% | +0.256% | +0.015% | +0.103% |
| 2026-12-29 | +0.459% | +0.403% | +0.003% | +0.004% |
| 2026-12-30 | +0.272% | +0.159% | +0.005% | +0.008% |
| 2026-12-31 | +0.082% | +0.126% | +0.007% | +0.163% |
| 2027-01-01 | +0.031% | +0.106% | +0.002% | +0.017% |
| 2027-01-02 | +0.010% | +0.053% | +0.005% | +0.015% |

- sul demo, dal 2026-11-07 (57 giorni): funding incassato +146.04 USDT, commissioni pagate 4.65 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2027-01-01 12:27 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 49, peso 335 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 351
Dal 2026-12-28 00:00 a 2027-01-02 04:23 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 45 monete su 45

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-28 | 588.57 | 0.1589 | 0.0270% | 67% | 33% | 60 |
| 2026-12-29 | 131.98 | 0.0300 | 0.0227% | 91% | 9% | 24 |
| 2026-12-30 | 247.15 | 0.0590 | 0.0239% | 84% | 16% | 35 |
| 2026-12-31 | 444.92 | 0.0751 | 0.0169% | 93% | 7% | 54 |
| 2027-01-01 | 58.83 | 0.0166 | 0.0282% | 70% | 30% | 11 |
| 2027-01-02 | 108.83 | 0.0480 | 0.0441% | 18% | 82% | 9 |
| 6 giorni | 1,580.28 | 0.3874 | 0.0245% | 76% | 24% | 193 |
- controllo: commissioni dagli incassi 0.3874 USDT, dalle esecuzioni 0.3874 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-28 | +4.4713 | +1.7757 | +1.0301 | +1.1721 | +0.4934 | 51/60 |
| 2026-12-29 | +4.9123 | +0.9960 | +1.4212 | +1.3471 | +1.1480 | 51/60 |
| 2026-12-30 | +2.9358 | +1.0588 | +0.7209 | +0.2633 | +0.8928 | 49/57 |
| 2026-12-31 | +0.8942 | +0.5052 | -0.0526 | +0.0815 | +0.3600 | 53/60 |
| 2027-01-01 | +0.3357 | +0.0014 | +0.1685 | -0.0890 | +0.2548 | 53/60 |
| 2027-01-02 (in corso) | +0.1030 | +0.0377 | +0.0000 | +0.0000 | +0.0654 | —/61 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| PROMUSDT | +2.1415 | +0.7745 | +0.5817 | +0.7854 | +0.0000 | -7.43% |
| ICNTUSDT | +1.5262 | +0.1306 | +0.4553 | +0.2509 | +0.6894 | +1.72% |
| BIGTIMEUSDT | +1.2925 | +0.8805 | +0.3435 | +0.0685 | +0.0000 | +5.09% |
| AGTUSDT | +1.2800 | +0.3986 | +0.4596 | +0.4218 | +0.0000 | -3.54% |
| JELLYJELLYUSDT | +1.1993 | +0.2628 | +0.5700 | +0.3665 | +0.0000 | -2.81% |
| LABUSDT | +0.9250 | +0.1343 | +0.1761 | +0.1152 | +0.4995 | -5.03% |
| BARDUSDT | +0.8638 | +0.1479 | +0.0876 | +0.1160 | +0.5122 | +2.84% |
| INITUSDT | -0.8405 | +0.1866 | -0.5129 | -0.5142 | +0.0000 | -3.78% |
| IDOLUSDT | +0.7009 | +0.1148 | +0.1051 | +0.1038 | +0.3772 | -5.69% |
| AKEUSDT | +0.6457 | +0.0794 | +0.0668 | +0.1105 | +0.3889 | -3.77% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ALLOUSDT mancante sul demo 6 giorni dal 2026-12-28, BTWUSDT mancante sul demo 6 giorni dal 2026-12-28, EDENUSDT mancante sul demo 6 giorni dal 2026-12-28, ELSAUSDT mancante sul demo 6 giorni dal 2026-12-28, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-28, LITUSDT mancante sul demo 6 giorni dal 2026-12-28, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-28, FFUSDT mancante sul demo 3 giorni dal 2026-12-28, MMTUSDT mancante sul demo 2 giorni dal 2026-12-28
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2027-01-02 04:23 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,063.37 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- ETHFIUSDT -10.26/-9.76 · ASTERUSDT -9.93/-9.78 · SKYUSDT -9.13/-9.05 · VVVUSDT -8.25/-8.30 · AVAXUSDT +7.84/+8.00 · ELSAUSDT -7.66/+0.00
- 1000SHIBUSDT +7.16/+7.57 · LITUSDT -7.44/+0.00 · PROMUSDT -7.43/-7.16 · ADAUSDT +7.16/+7.31 · ZROUSDT -7.04/-6.80 · ATOMUSDT +6.59/+6.97
- SEIUSDT +6.74/+6.92 · SUIUSDT +6.79/+6.78 · FARTCOINUSDT -6.69/-6.51 · SENTUSDT -6.60/-6.17 · 1000BONKUSDT +6.13/+6.27 · XLMUSDT +6.23/+6.07
- TRUMPUSDT +6.05/+6.04 · PIEVERSEUSDT -6.03/+0.00 · DOTUSDT +5.86/+5.90 · IDOLUSDT -5.69/-5.28 · FETUSDT +5.68/+5.59 · APTUSDT +5.67/+5.55
- USELESSUSDT -5.53/-5.50 · BCHUSDT +5.47/+4.58 · ZECUSDT -5.45/-5.37 · JUPUSDT +5.35/+5.36 · INJUSDT +5.33/+5.04 · BIGTIMEUSDT +5.09/+5.12
- TAOUSDT +4.89/+5.05 · LABUSDT -5.03/-4.85 · 1000PEPEUSDT +4.85/+4.59 · BLESSUSDT -4.83/-4.75 · FIGHTUSDT -4.50/-4.77 · ALLOUSDT -4.47/+0.00
- ONDOUSDT +4.27/+4.11 · EULUSDT +4.13/+3.88 · EIGENUSDT +4.07/+3.70 · WLDUSDT +3.98/+3.97 · GALAUSDT +3.89/+3.73 · INITUSDT -3.78/-3.79
- WLFIUSDT +3.61/+3.77 · AKEUSDT -3.77/-3.55 · PORTALUSDT -3.77/-3.36 · ZETAUSDT -3.71/-3.68 · AGTUSDT -3.54/-3.50 · APEUSDT +3.44/+3.40
- JELLYJELLYUSDT -2.81/-3.23 · RIVERUSDT -3.18/-2.80 · MEMEUSDT +3.00/+2.90 · BARDUSDT +2.84/+2.66 · EVAAUSDT -2.10/+0.00 · ICNTUSDT +1.72/+1.63
- STRKUSDT +1.25/+1.50 · CKBUSDT +1.44/+1.45 · POWERUSDT -1.38/-1.01 · BTWUSDT +1.32/+0.00 · EDENUSDT +0.92/+0.00 · SKYAIUSDT +0.69/+0.64
- ATUSDT +0.52/+0.56
- monete: paper 61, demo 54; esposizione lorda paper 300.0%, demo 265.6%; somma delle differenze 40.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,063.37 USDT, paper 11,162.02; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-31 00 | +0.0475% | +0.0210% | +0.0265% | 49/57 |
| 2026-12-31 08 | -0.0049% | +0.0115% | -0.0164% | 53/60 |
| 2026-12-31 16 | +0.0077% | +0.0174% | -0.0097% | 53/60 |
| 2026-12-31 altre | +0.0339% | +0.0794% | -0.0456% | 48/161 |
| 2027-01-01 00 | +0.0001% | +0.0287% | -0.0286% | 53/60 |
| 2027-01-01 08 | +0.0158% | +0.0271% | -0.0112% | 53/60 |
| 2027-01-01 16 | -0.0084% | +0.0106% | -0.0189% | 53/60 |
| 2027-01-01 altre | +0.0240% | +0.0397% | -0.0157% | 48/141 |
| 2027-01-02 00 | +0.0035% | +0.0275% | -0.0239% | 53/60 |
| 2027-01-02 altre | +0.0061% | +0.0252% | -0.0190% | 16/43 |

- regolamento 2027-01-02 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): INITUSDT -0.0560/— · JELLYJELLYUSDT +0.0228/+0.0043 · AGTUSDT +0.0063/— · 1000BONKUSDT +0.0055/+0.0017 · AKEUSDT +0.0044/+0.0014 · PROMUSDT +0.0039/— · GALAUSDT +0.0035/+0.0018 · SEIUSDT -0.0007/+0.0020 · WLDUSDT +0.0008/+0.0018 · BIGTIMEUSDT -0.0005/+0.0012 · FETUSDT -0.0005/+0.0011 · INJUSDT -0.0005/+0.0011 · PIEVERSEUSDT +0.0000/-0.0010

## Vecchio sistema (fermo dal 13 ottobre)
- regime: bull_trending
- equity: **$817.25**
- stream prezzi: 🟡 candele REST
- GATE 1: 249 coppie validate (>= 3 pass OOS) su 2435 nel registro, copertura 80/200 crypto; aggiornato 2026-10-13 18:40 UTC

- le altre sezioni del vecchio sistema (3961 caratteri) restano fuori: con loro lo stato passerebbe i 19500 caratteri e l'agente della macchina ne taglierebbe il mezzo; sono intere in docs/state.md (lo fa GitHub)
```
