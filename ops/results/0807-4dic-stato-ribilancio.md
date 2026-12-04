# 0807-4dic-stato-ribilancio.req

_eseguito: 2026-12-04 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 62.4s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-04 04:21 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14603 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-04 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-04 03:42 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,845.77** su $10,000 (+18.46%) · costi $15.03 · funding pagato $-618.00
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-04 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,099.52** su $10,000 (+11.00%) · costi $47.47 · funding pagato $-606.42
- posizioni: 31 long, 26 short · ultimo ribilancio 2026-12-04
- ordini limite: 2286 eseguiti su 2319 · tutto a mercato sarebbe costato $116.78 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +14.2%, AEROUSDT -8.4%, HYPEUSDT -8.0%, XPLUSDT -7.5%, BEAMXUSDT -7.4%, QUSDT -6.8%, FARTCOINUSDT -6.6%, XMRUSDT -6.4%, MEGAUSDT -5.8%, GRASSUSDT -5.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-04 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,129.19** su $10,000 (+11.29%) · costi $56.60 · funding pagato $-582.47
- posizioni: 27 long, 27 short · ultimo ribilancio 2026-12-04
- ordini limite: 2377 eseguiti su 2392 · tutto a mercato sarebbe costato $155.87 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +16.1%, AEROUSDT -8.0%, HYPEUSDT -7.7%, XPLUSDT -7.3%, BEAMXUSDT -7.1%, QUSDT -6.5%, FARTCOINUSDT -6.3%, XMRUSDT -6.1%, MEGAUSDT -5.5%, BCHUSDT +5.5%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-04 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,347.55** su $10,000 (+13.48%) · costi $50.15 · funding pagato $-611.78
- posizioni: 31 long, 26 short · ultimo ribilancio 2026-12-04
- ordini limite: 2187 eseguiti su 2211 · tutto a mercato sarebbe costato $108.47 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +15.0%, AEROUSDT -7.8%, HYPEUSDT -7.5%, XPLUSDT -7.1%, BEAMXUSDT -6.9%, QUSDT -6.3%, FARTCOINUSDT -6.2%, XMRUSDT -6.0%, 1000SHIBUSDT +5.4%, MEGAUSDT -5.4%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-04 03:55 UTC)
- equity: **$10,313.71** su $10,000 (+3.14%) · aperte N3 0, E4 0 · chiuse 1, media +62.74% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-04 03:52 UTC)
- equity: **$1,064.06** su $1,000.00 (+6.41%) · posizioni 30 long, 24 short · ordini limite eseguiti 928 su 983 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,411.97
- ultima decisione 2026-12-04: 11 ordini, eseguiti a limite 11, a mercato 0; sotto il minimo 44 variazioni (9.2% del conto); monete che sul demo non ci sono: PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): PIEVERSEUSDT -1.87%, UAIUSDT -1.87%
- stop sul conto: si chiude tutto sotto $699.67 (il più alto fra −35% dal massimo, $1,076.42, e il 65% del capitale di partenza); ora -1.15% dal massimo
- margine (2026-12-04 03:52 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-04 03:52 UTC): 54 monete, scarto totale 9.0% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 12 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-21 | -3.13% | -3.07% | -0.06% | +0.00% | -0.06% |
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.84% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.71% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.44% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.48% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.31% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.58% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +1.62% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.44% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +0.96% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.18% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.30% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.84% |
| 2026-12-04 | -0.08% | -0.46% | +0.37% | +0.00% | +0.46% |

- dal 2026-11-09 (26 giorni): demo +6.92%, paper +6.07%; differenza media al giorno +0.027%, oscillazione 0.741%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.292% (con quelle monete +0.161%), oscillazione 0.938% (con 0.838%); quelle di oggi pesano nel paper G1 il 3.74% lordo del conto (2 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-02 | +0.157% | +0.102% | +0.003% | +0.008% |
| 2026-12-03 | +0.206% | +0.119% | +0.001% | +0.004% |
| 2026-12-04 | +0.044% | +0.040% | +0.004% | +0.016% |

- sul demo, dal 2026-11-07 (28 giorni): funding incassato +42.96 USDT, commissioni pagate 2.13 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-04 01:16 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 51, peso 345 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 145
Dal 2026-11-29 00:00 a 2026-12-04 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 47 monete su 47

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-29 | 159.23 | 0.0440 | 0.0277% | 71% | 29% | 33 |
| 2026-11-30 | 399.63 | 0.1089 | 0.0272% | 72% | 28% | 56 |
| 2026-12-01 | 321.17 | 0.0846 | 0.0263% | 79% | 21% | 39 |
| 2026-12-02 | 101.96 | 0.0326 | 0.0319% | 52% | 48% | 17 |
| 2026-12-03 | 31.41 | 0.0100 | 0.0319% | 60% | 40% | 6 |
| 2026-12-04 | 138.04 | 0.0377 | 0.0273% | 65% | 35% | 15 |
| 6 giorni | 1,151.44 | 0.3178 | 0.0276% | 71% | 29% | 166 |
- controllo: commissioni dagli incassi 0.3178 USDT, dalle esecuzioni 0.3178 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-29 | +1.0405 | +0.1535 | +0.2335 | +0.2485 | +0.4050 | 53/57 |
| 2026-11-30 | +1.6996 | +0.3015 | +0.4572 | +0.4902 | +0.4506 | 49/52 |
| 2026-12-01 | +1.6842 | +0.4303 | +0.3563 | +0.3174 | +0.5802 | 49/52 |
| 2026-12-02 | +1.6418 | +0.2711 | +0.3880 | +0.3653 | +0.6174 | 52/55 |
| 2026-12-03 | +2.1962 | +0.4646 | +0.5156 | +0.5526 | +0.6633 | 52/55 |
| 2026-12-04 (in corso) | +0.8041 | +0.4734 | +0.0000 | +0.0000 | +0.3307 | —/57 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +1.5224 | +0.2850 | +0.1564 | +0.2503 | +0.8307 | -1.38% |
| ARIAUSDT | +0.9841 | +0.1383 | +0.1833 | +0.1867 | +0.4759 | -2.82% |
| APRUSDT | +0.8639 | +0.1339 | +0.1668 | +0.1245 | +0.4386 | -4.31% |
| QUSDT | +0.4499 | +0.0340 | +0.0788 | +0.1007 | +0.2364 | -6.76% |
| ERAUSDT | +0.3724 | +0.0400 | +0.0747 | +0.0577 | +0.2000 | +2.57% |
| AIOTUSDT | +0.3701 | +0.1092 | +0.1232 | +0.1377 | +0.0000 | -2.10% |
| ONUSDT | +0.3437 | +0.0414 | +0.0561 | +0.0475 | +0.1987 | -2.79% |
| TRUMPUSDT | +0.3261 | +0.1197 | +0.1043 | +0.1021 | +0.0000 | +2.26% |
| MAGMAUSDT | +0.2638 | +0.0256 | +0.0775 | +0.0738 | +0.0869 | -3.60% |
| CYBERUSDT | +0.2505 | +0.0373 | +0.1248 | +0.0884 | +0.0000 | +1.97% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-11-29, UAIUSDT mancante sul demo 6 giorni dal 2026-11-29, EVAAUSDT mancante sul demo 5 giorni dal 2026-11-29, IRYSUSDT mancante sul demo 4 giorni dal 2026-11-29
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-04 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,064.06 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +14.16/+14.12 · AEROUSDT -8.36/-8.27 · HYPEUSDT -8.00/-7.78 · XPLUSDT -7.55/-7.29 · BEAMXUSDT -7.41/-7.01 · QUSDT -6.76/-6.94
- FARTCOINUSDT -6.57/-6.49 · XMRUSDT -6.36/-6.03 · MEGAUSDT -5.77/-5.64 · GRASSUSDT -5.61/-5.59 · 1000SHIBUSDT +5.12/+5.37 · BCHUSDT +4.83/+5.22
- XLMUSDT +4.76/+5.00 · ADAUSDT +4.09/+4.40 · DOTUSDT +4.10/+4.38 · APRUSDT -4.31/-4.27 · VVVUSDT -4.10/-3.60 · ATOMUSDT +3.71/+3.90
- OPUSDT +3.80/+3.75 · SANDUSDT +3.77/+3.70 · AVAXUSDT +3.66/+3.46 · MAGMAUSDT -3.60/-3.29 · WLDUSDT +3.38/+3.58 · APTUSDT +3.23/+3.55
- STXUSDT +3.54/+3.40 · USELESSUSDT -3.44/-3.08 · 1000BONKUSDT +3.30/+3.42 · 1000PEPEUSDT +3.27/+3.39 · SEIUSDT +2.96/+2.97 · LSKUSDT +2.93/+2.96
- NIGHTUSDT +2.79/+2.95 · ARIAUSDT -2.82/-2.59 · ONUSDT -2.79/-2.30 · JUPUSDT +2.72/+2.77 · BMTUSDT +2.73/+2.42 · INJUSDT +2.72/+2.67
- ERAUSDT +2.57/+2.59 · TRUMPUSDT +2.26/+2.42 · ICNTUSDT -2.34/-2.33 · BIRBUSDT +2.22/+2.14 · AIOTUSDT -2.10/-2.07 · IDOLUSDT -1.90/-2.03
- CYBERUSDT +1.97/+2.02 · AINUSDT -2.00/-1.56 · UAIUSDT -1.87/+0.00 · PIEVERSEUSDT -1.87/+0.00 · BULLAUSDT -1.38/-1.55 · WLFIUSDT +1.35/+1.18
- BLESSUSDT -1.31/-0.86 · SOPHUSDT +1.10/+1.05 · HUMAUSDT +1.08/+0.95 · ONEUSDT +0.89/+1.02 · AGTUSDT -0.78/-0.76 · INITUSDT +0.71/+0.70
- JCTUSDT -0.54/-0.48 · AKEUSDT -0.46/-0.41 · EVAAUSDT +0.29/+0.00
- monete: paper 57, demo 54; esposizione lorda paper 200.0%, demo 193.7%; somma delle differenze 13.4% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,064.06 USDT, paper 11,099.52; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-02 00 | +0.0255% | +0.0228% | +0.0027% | 49/52 |
| 2026-12-02 08 | +0.0365% | +0.0186% | +0.0178% | 52/55 |
| 2026-12-02 16 | +0.0343% | +0.0195% | +0.0149% | 52/55 |
| 2026-12-02 altre | +0.0580% | +0.0379% | +0.0201% | 57/120 |
| 2026-12-03 00 | +0.0437% | +0.0253% | +0.0183% | 52/55 |
| 2026-12-03 08 | +0.0485% | +0.0313% | +0.0172% | 52/55 |
| 2026-12-03 16 | +0.0519% | +0.0328% | +0.0191% | 52/55 |
| 2026-12-03 altre | +0.0623% | +0.0298% | +0.0325% | 57/120 |
| 2026-12-04 00 | +0.0445% | +0.0089% | +0.0356% | 52/55 |
| 2026-12-04 altre | +0.0311% | +0.0314% | -0.0004% | 19/43 |

- regolamento 2026-12-04 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BULLAUSDT +0.0116/+0.0051 · EVAAUSDT +0.0000/-0.0099 · XMRUSDT +0.0055/+0.0033 · ARIAUSDT +0.0052/+0.0011 · APRUSDT +0.0047/— · AIOTUSDT +0.0036/+0.0007 · QUSDT +0.0034/+0.0031 · AGTUSDT +0.0021/+0.0004 · WLFIUSDT +0.0002/+0.0018 · CYBERUSDT +0.0004/+0.0012 · MAGMAUSDT +0.0005/-0.0007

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
| holdout | 1 | 0.1% |
| total_return | 1207 | 91.4% |
| consistency | 17 | 1.3% |
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |
| pf_ex_top | 3 | 0.2% |
| regime | 22 | 1.7% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| holdout | 153 | 0.5% |
| trades | 936 | 2.8% |
| consistency | 589 | 1.7% |
| total_return | 26463 | 78.0% |
| recovery | 2737 | 8.1% |
| pf_ex_top | 242 | 0.7% |
| regime | 2815 | 8.3% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-04 04:01 UTC · coppie validate: **278** · GATE 1 pronto: True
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
