# 0795-1dic-stato-ribilancio-1000.req

_eseguito: 2026-12-01 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 58.2s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-01 04:21 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14578 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-01 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-01 04:20 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,446.97** su $10,000 (+14.47%) · costi $15.03 · funding pagato $-588.31
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-01 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,900.88** su $10,000 (+9.01%) · costi $44.47 · funding pagato $-571.14
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-12-01
- ordini limite: 2126 eseguiti su 2151 · tutto a mercato sarebbe costato $112.86 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +14.4%, AEROUSDT -8.7%, HYPEUSDT -8.6%, XPLUSDT -7.2%, QUSDT -7.1%, FARTCOINUSDT -6.9%, XMRUSDT -6.8%, MEGAUSDT -6.2%, GRASSUSDT -6.2%, BEAMXUSDT -6.0%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-01 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$10,935.21** su $10,000 (+9.35%) · costi $52.24 · funding pagato $-545.35
- posizioni: 28 long, 26 short · ultimo ribilancio 2026-12-01
- ordini limite: 2211 eseguiti su 2225 · tutto a mercato sarebbe costato $151.10 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +14.4%, AEROUSDT -8.7%, HYPEUSDT -8.6%, XPLUSDT -7.1%, QUSDT -7.1%, FARTCOINUSDT -6.9%, XMRUSDT -6.8%, MEGAUSDT -6.2%, GRASSUSDT -6.2%, BEAMXUSDT -6.0%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-01 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,224.77** su $10,000 (+12.25%) · costi $48.08 · funding pagato $-576.11
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-12-01
- ordini limite: 2022 eseguiti su 2043 · tutto a mercato sarebbe costato $104.14 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +15.2%, AEROUSDT -8.2%, HYPEUSDT -8.1%, XPLUSDT -6.8%, QUSDT -6.7%, FARTCOINUSDT -6.5%, XMRUSDT -6.4%, 1000SHIBUSDT +6.1%, MEGAUSDT -5.9%, BCHUSDT +5.9%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-01 03:32 UTC)
- equity: **$10,313.71** su $10,000 (+3.14%) · aperte N3 0, E4 0 · chiuse 1, media +62.74% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-01 03:30 UTC)
- equity: **$1,049.44** su $1,000.00 (+4.94%) · posizioni 27 long, 22 short · ordini limite eseguiti 900 su 954 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,397.35
- ultima decisione 2026-12-01: 21 ordini, eseguiti a limite 21, a mercato 0; sotto il minimo 30 variazioni (7.0% del conto); monete che sul demo non ci sono: EVAAUSDT, IRYSUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): EVAAUSDT -0.68%, IRYSUSDT +2.03%, PIEVERSEUSDT -2.11%, UAIUSDT -1.76%
- stop sul conto: si chiude tutto sotto $699.67 (il più alto fra −35% dal massimo, $1,076.42, e il 65% del capitale di partenza); ora -2.51% dal massimo
- margine (2026-12-01 03:30 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-01 03:30 UTC): 49 monete, scarto totale 7.3% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 9 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-18 | -0.99% | -1.50% | +0.51% | +0.00% | +0.36% |
| 2026-11-19 | -1.11% | -1.13% | +0.02% | +0.00% | +0.26% |
| 2026-11-20 | +1.88% | +1.16% | +0.72% | +0.00% | +0.76% |
| 2026-11-21 | -3.13% | -3.07% | -0.06% | +0.00% | -0.37% |
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.21% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.23% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.19% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.09% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.27% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.12% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +0.44% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +0.56% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | -0.10% |
| 2026-12-01 | -0.83% | -0.67% | -0.16% | +0.00% | +0.20% |

- dal 2026-11-09 (23 giorni): demo +5.45%, paper +4.17%; differenza media al giorno +0.051%, oscillazione 0.744%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.116% (con quelle monete +0.283%), oscillazione 0.340% (con 0.766%); quelle di oggi pesano nel paper G1 il 6.58% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-11-18 | +0.073% | +0.108% | +0.001% | +0.002% |
| 2026-11-19 | +0.160% | +0.157% | +0.006% | +0.006% |
| 2026-11-20 | +0.162% | +0.180% | +0.002% | +0.004% |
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
| 2026-12-01 | +0.041% | +0.045% | +0.008% | +0.024% |

- sul demo, dal 2026-11-07 (25 giorni): funding incassato +37.40 USDT, commissioni pagate 2.05 USDT

## G1 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-11-28 06:33 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 47, peso 325 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 145
Dal 2026-11-26 00:00 a 2026-12-01 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 43 monete su 43

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-26 | 22.67 | 0.0098 | 0.0430% | 23% | 77% | 4 |
| 2026-11-27 | 61.95 | 0.0211 | 0.0340% | 53% | 47% | 8 |
| 2026-11-28 | 126.34 | 0.0547 | 0.0433% | 8% | 92% | 7 |
| 2026-11-29 | 168.27 | 0.0440 | 0.0262% | 73% | 27% | 35 |
| 2026-11-30 | 404.91 | 0.1089 | 0.0269% | 72% | 28% | 58 |
| 2026-12-01 | 321.17 | 0.0846 | 0.0263% | 79% | 21% | 39 |
| 6 giorni | 1,105.30 | 0.3230 | 0.0292% | 65% | 35% | 151 |
- controllo: commissioni dagli incassi 0.3230 USDT, dalle esecuzioni 0.3230 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-26 | +1.1537 | +0.2842 | +0.1818 | +0.3731 | +0.3146 | 52/58 |
| 2026-11-27 | +1.4250 | +0.3193 | +0.3491 | +0.2410 | +0.5156 | 52/58 |
| 2026-11-28 | +0.7519 | +0.1854 | +0.0282 | +0.1947 | +0.3436 | 52/58 |
| 2026-11-29 | +1.0405 | +0.1535 | +0.2335 | +0.2485 | +0.4050 | 53/57 |
| 2026-11-30 | +1.6996 | +0.3015 | +0.4572 | +0.4902 | +0.4506 | 49/52 |
| 2026-12-01 (in corso) | +0.6302 | +0.4303 | +0.0000 | +0.0000 | +0.1999 | —/52 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +1.4684 | +0.3498 | +0.2129 | +0.2197 | +0.6860 | -1.49% |
| ARIAUSDT | +0.9073 | +0.1435 | +0.1548 | +0.1656 | +0.4434 | -3.03% |
| APRUSDT | +0.5707 | +0.0914 | +0.1053 | +0.0875 | +0.2865 | -3.97% |
| GTCUSDT | +0.4075 | +0.1372 | +0.1834 | +0.0869 | +0.0000 | — |
| ONEUSDT | +0.4052 | +0.0976 | +0.1474 | +0.1603 | +0.0000 | +1.02% |
| ERAUSDT | +0.3656 | +0.0361 | +0.0685 | +0.0656 | +0.1954 | +2.94% |
| BLESSUSDT | +0.3630 | +0.0438 | +0.0711 | +0.0801 | +0.1679 | -1.41% |
| 1000BONKUSDT | +0.2078 | +0.0528 | +0.0585 | +0.0964 | +0.0000 | +3.66% |
| CYBERUSDT | +0.1836 | +0.0000 | +0.1157 | +0.0678 | +0.0000 | +2.24% |
| BEAMXUSDT | -0.1828 | -0.0354 | -0.0648 | -0.0826 | +0.0000 | -5.98% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): IRYSUSDT mancante sul demo 6 giorni dal 2026-11-26, EVAAUSDT mancante sul demo 4 giorni dal 2026-11-28, PIEVERSEUSDT mancante sul demo 4 giorni dal 2026-11-28, UAIUSDT mancante sul demo 4 giorni dal 2026-11-28, EVAAUSDT rifiutata 2 giorni dal 2026-11-26, LITUSDT rifiutata 2 giorni dal 2026-11-26, PIEVERSEUSDT rifiutata 2 giorni dal 2026-11-26, UAIUSDT rifiutata 2 giorni dal 2026-11-26, LITUSDT mancante sul demo 1 giorni dal 2026-11-28
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-01 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,049.44 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +14.36/+14.22 · AEROUSDT -8.71/-8.62 · HYPEUSDT -8.64/-8.60 · QUSDT -7.11/-7.22 · FARTCOINUSDT -6.89/-7.20 · XPLUSDT -7.18/-6.97
- XMRUSDT -6.81/-6.81 · GRASSUSDT -6.19/-6.75 · MEGAUSDT -6.23/-6.11 · BEAMXUSDT -5.98/-6.14 · 1000SHIBUSDT +5.78/+5.89 · BCHUSDT +5.53/+5.60
- XLMUSDT +5.45/+5.56 · ADAUSDT +4.68/+4.83 · DOTUSDT +4.70/+4.82 · SANDUSDT +4.23/+4.66 · OPUSDT +4.41/+4.54 · APRUSDT -3.97/-4.51
- USELESSUSDT -3.82/-4.47 · VVVUSDT -4.35/-4.28 · ATOMUSDT +4.26/+4.32 · 1000PEPEUSDT +3.74/+3.99 · WLDUSDT +3.83/+3.92 · 1000BONKUSDT +3.66/+3.78
- APTUSDT +3.69/+3.75 · MAGMAUSDT -3.62/-3.62 · JUPUSDT +3.10/+3.60 · SEIUSDT +3.36/+3.30 · INJUSDT +3.10/+3.18 · ERAUSDT +2.94/+3.09
- ARIAUSDT -3.03/-2.89 · BIRBUSDT +2.49/+2.87 · TRUMPUSDT +2.69/+2.84 · LSKUSDT +2.74/+2.52 · BMTUSDT +2.36/+2.65 · CYBERUSDT +2.24/+2.59
- ICNTUSDT -2.48/-2.33 · AIOTUSDT -2.26/-1.95 · PIEVERSEUSDT -2.11/+0.00 · AINUSDT -2.09/-2.11 · IRYSUSDT +2.03/+0.00 · UAIUSDT -1.76/+0.00
- IDOLUSDT -1.75/-1.28 · BULLAUSDT -1.49/-1.63 · WLFIUSDT +1.58/+1.58 · BLESSUSDT -1.41/-1.02 · HUMAUSDT +1.23/+1.06 · AGTUSDT -0.85/-1.02
- ONEUSDT +1.02/+1.01 · INITUSDT +0.79/+0.61 · EVAAUSDT -0.68/+0.00 · JCTUSDT -0.58/-0.46 · AKEUSDT +0.00/+0.02
- monete: paper 52, demo 49; esposizione lorda paper 200.0%, demo 196.8%; somma delle differenze 15.7% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,049.44 USDT, paper 10,900.88; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-11-29 00 | +0.0146% | +0.0183% | -0.0037% | 52/58 |
| 2026-11-29 08 | +0.0222% | +0.0280% | -0.0058% | 53/57 |
| 2026-11-29 16 | +0.0237% | +0.0230% | +0.0007% | 53/57 |
| 2026-11-29 altre | +0.0386% | +0.0520% | -0.0134% | 57/129 |
| 2026-11-30 00 | +0.0287% | +0.0271% | +0.0016% | 53/57 |
| 2026-11-30 08 | +0.0436% | +0.0267% | +0.0168% | 49/52 |
| 2026-11-30 16 | +0.0467% | +0.0264% | +0.0203% | 49/52 |
| 2026-11-30 altre | +0.0429% | +0.0542% | -0.0113% | 54/114 |
| 2026-12-01 00 | +0.0410% | +0.0285% | +0.0125% | 49/52 |
| 2026-12-01 altre | +0.0191% | +0.0166% | +0.0025% | 17/37 |

- regolamento 2026-12-01 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BULLAUSDT +0.0062/+0.0048 · AIOTUSDT +0.0051/+0.0012 · XMRUSDT +0.0046/+0.0006 · CYBERUSDT +0.0029/+0.0040 · WLFIUSDT +0.0016/+0.0039 · TRXUSDT -0.0008/+0.0035 · APRUSDT +0.0034/+0.0021 · ARIAUSDT +0.0031/+0.0007 · EVAAUSDT +0.0000/+0.0031 · ERAUSDT +0.0004/+0.0007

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
| total_return | 1207 | 91.4% |
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |
| pf_ex_top | 3 | 0.2% |
| recovery | 64 | 4.8% |
| consistency | 17 | 1.3% |
| regime | 22 | 1.7% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| consistency | 589 | 1.7% |
| trades | 936 | 2.8% |
| holdout | 153 | 0.5% |
| pf_ex_top | 242 | 0.7% |
| recovery | 2737 | 8.1% |
| total_return | 26463 | 78.0% |
| regime | 2815 | 8.3% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-01 04:00 UTC · coppie validate: **278** · GATE 1 pronto: True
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
