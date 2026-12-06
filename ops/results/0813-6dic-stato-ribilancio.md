# 0813-6dic-stato-ribilancio.req

_eseguito: 2026-12-06 04:21 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 62.3s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-06 04:20 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14580 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-06 04:20 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-06 03:58 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,143.40** su $10,000 (+21.43%) · costi $15.03 · funding pagato $-664.84
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-06 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,368.53** su $10,000 (+13.69%) · costi $49.28 · funding pagato $-655.73
- posizioni: 31 long, 27 short · ultimo ribilancio 2026-12-06
- ordini limite: 2404 eseguiti su 2438 · tutto a mercato sarebbe costato $122.49 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +11.0%, HYPEUSDT -8.8%, BEAMXUSDT -8.1%, AEROUSDT -7.6%, QUSDT -6.8%, MEGAUSDT -5.4%, XMRUSDT -5.4%, GRASSUSDT -5.3%, FARTCOINUSDT -5.0%, BIRBUSDT -4.7%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-06 04:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,572.72** su $10,000 (+15.73%) · costi $61.41 · funding pagato $-631.57
- posizioni: 30 long, 25 short · ultimo ribilancio 2026-12-06
- ordini limite: 2492 eseguiti su 2509 · tutto a mercato sarebbe costato $167.53 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +11.2%, HYPEUSDT -9.7%, BEAMXUSDT -8.9%, AEROUSDT -8.4%, QUSDT -7.5%, MEGAUSDT -6.0%, XMRUSDT -5.9%, GRASSUSDT -5.9%, BIRBUSDT -5.1%, VVVUSDT -4.7%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-06 04:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,329.20** su $10,000 (+13.29%) · costi $65.80 · funding pagato $-660.64
- posizioni: 31 long, 27 short · ultimo ribilancio 2026-12-06
- ordini limite: 2305 eseguiti su 2330 · tutto a mercato sarebbe costato $114.07 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +11.2%, HYPEUSDT -8.6%, BEAMXUSDT -7.9%, AEROUSDT -7.4%, QUSDT -6.6%, MEGAUSDT -5.3%, XMRUSDT -5.3%, GRASSUSDT -5.2%, FARTCOINUSDT -4.9%, 1000SHIBUSDT +4.6%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-06 04:19 UTC)
- equity: **$10,798.56** su $10,000 (+7.99%) · aperte N3 0, E4 1 · chiuse 1, media +62.74% a operazione · E4 in attesa 0
- aperte: E4 BULLAUSDT +94.0% (fino al 2026-12-12)

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-06 04:10 UTC)
- equity: **$1,093.59** su $1,000.00 (+9.36%) · posizioni 30 long, 25 short · ordini limite eseguiti 985 su 1040 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,441.50
- ultima decisione 2026-12-06: 22 ordini, eseguiti a limite 22, a mercato 0; sotto il minimo 36 variazioni (7.2% del conto); monete che sul demo non ci sono: PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): PIEVERSEUSDT -1.99%, UAIUSDT -1.98%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -1.97% dal massimo
- **ALLARME** filtri veri (2026-12-06 00:09 UTC): i filtri del conto vero (filtri_conto_vero.json) sono del 2026-11-06, 30 giorni fa (oltre 30): vanno riscaricati dal conto vero
- margine (2026-12-06 04:10 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-06 04:10 UTC): 55 monete, scarto totale 7.3% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 14 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.71% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.42% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.47% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.32% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.59% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +1.66% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.50% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +1.00% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.20% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.31% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.82% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | -0.03% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | -0.07% |
| 2026-12-06 | -0.97% | -1.08% | +0.11% | +0.17% | +0.09% |

- dal 2026-11-09 (28 giorni): demo +9.89%, paper +8.64%; differenza media al giorno +0.038%, oscillazione 0.722%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.334% (con quelle monete +0.245%), oscillazione 0.904% (con 0.805%); quelle di oggi pesano nel paper G1 il 3.97% lordo del conto (2 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-04 | +0.331% | +0.233% | +0.004% | +0.015% |
| 2026-12-05 | +0.309% | +0.200% | +0.008% | +0.008% |
| 2026-12-06 | +0.069% | +0.042% | +0.007% | +0.008% |

- sul demo, dal 2026-11-07 (30 giorni): funding incassato +50.19 USDT, commissioni pagate 2.29 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-05 06:23 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 52, peso 350 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 145
Dal 2026-12-01 00:00 a 2026-12-06 04:20 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 48 monete su 48

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-01 | 328.82 | 0.0846 | 0.0257% | 79% | 21% | 40 |
| 2026-12-02 | 130.17 | 0.0326 | 0.0250% | 62% | 38% | 24 |
| 2026-12-03 | 36.92 | 0.0100 | 0.0272% | 66% | 34% | 8 |
| 2026-12-04 | 144.93 | 0.0377 | 0.0260% | 67% | 33% | 17 |
| 2026-12-05 | 311.33 | 0.0863 | 0.0277% | 69% | 31% | 54 |
| 2026-12-06 | 277.51 | 0.0779 | 0.0281% | 70% | 30% | 51 |
| 6 giorni | 1,229.69 | 0.3291 | 0.0268% | 71% | 29% | 194 |
- controllo: commissioni dagli incassi 0.3291 USDT, dalle esecuzioni 0.3291 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-01 | +1.6842 | +0.4303 | +0.3563 | +0.3174 | +0.5802 | 49/52 |
| 2026-12-02 | +1.6418 | +0.2711 | +0.3880 | +0.3653 | +0.6174 | 52/55 |
| 2026-12-03 | +2.1962 | +0.4646 | +0.5156 | +0.5526 | +0.6633 | 52/55 |
| 2026-12-04 | +3.5289 | +0.4734 | +0.4826 | +0.7681 | +1.8049 | 54/57 |
| 2026-12-05 | +3.4138 | +1.0254 | +0.6523 | +0.7044 | +1.0318 | 55/58 |
| 2026-12-06 (in corso) | +0.7544 | +0.5519 | +0.0000 | +0.0000 | +0.2025 | —/58 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +4.4123 | +0.9795 | +0.3491 | +0.5271 | +2.5565 | -1.19% |
| ARIAUSDT | +1.1450 | +0.1760 | +0.1964 | +0.2042 | +0.5685 | -3.16% |
| APRUSDT | +0.9042 | +0.1536 | +0.1503 | +0.1343 | +0.4660 | -3.81% |
| XMRUSDT | +0.8245 | +0.2516 | +0.2988 | +0.2741 | +0.0000 | -5.38% |
| QUSDT | +0.6829 | +0.0726 | +0.1084 | +0.1496 | +0.3522 | -6.76% |
| AIOTUSDT | +0.5648 | +0.1852 | +0.1531 | +0.2265 | +0.0000 | -2.21% |
| ONUSDT | +0.5026 | +0.0710 | +0.0785 | +0.0712 | +0.2819 | -2.90% |
| TRUMPUSDT | +0.2906 | +0.1031 | +0.0931 | +0.0944 | +0.0000 | +2.78% |
| 1000BONKUSDT | +0.2817 | +0.0550 | +0.1045 | +0.1222 | +0.0000 | +3.41% |
| MAGMAUSDT | +0.2651 | +0.0228 | +0.0751 | +0.0766 | +0.0906 | -3.86% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-01, UAIUSDT mancante sul demo 6 giorni dal 2026-12-01, EVAAUSDT mancante sul demo 3 giorni dal 2026-12-01, IRYSUSDT mancante sul demo 2 giorni dal 2026-12-01
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-06 04:21 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,093.59 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +11.01/+11.16 · HYPEUSDT -8.77/-9.19 · BEAMXUSDT -8.08/-8.27 · AEROUSDT -7.58/-8.03 · QUSDT -6.76/-6.73 · MEGAUSDT -5.40/-5.38
- XMRUSDT -5.38/-5.38 · GRASSUSDT -5.32/-5.11 · FARTCOINUSDT -4.97/-5.08 · BIRBUSDT -4.66/-4.76 · 1000SHIBUSDT +4.51/+4.54 · ADAUSDT +4.41/+4.44
- VVVUSDT -4.28/-4.38 · XPLUSDT -4.37/-4.37 · XLMUSDT +4.15/+4.02 · BCHUSDT +4.05/+4.11 · USELESSUSDT -3.54/-4.06 · MAGMAUSDT -3.86/-4.03
- AVAXUSDT +3.99/+4.00 · OPUSDT +3.93/+3.63 · ATOMUSDT +3.85/+3.89 · APRUSDT -3.81/-3.66 · SANDUSDT +3.56/+3.61 · 1000PEPEUSDT +3.21/+3.59
- DOTUSDT +3.52/+3.49 · APTUSDT +3.42/+3.50 · STXUSDT +3.45/+3.30 · WLDUSDT +3.39/+3.42 · 1000BONKUSDT +3.41/+3.38 · ARIAUSDT -3.16/-3.38
- LSKUSDT +3.37/+3.11 · NIGHTUSDT +3.25/+3.26 · FETUSDT +3.21/+3.22 · SEIUSDT +3.17/+3.18 · TRUMPUSDT +2.78/+2.96 · INJUSDT +2.90/+2.65
- ONUSDT -2.90/-2.78 · JUPUSDT +2.87/+2.88 · CYBERUSDT +2.84/+2.87 · MONUSDT +2.76/+2.61 · AIOTUSDT -2.21/-2.72 · ERAUSDT +2.65/+2.41
- ICNTUSDT -2.42/-2.62 · AINUSDT -2.12/-2.25 · IDOLUSDT -1.95/-2.17 · PIEVERSEUSDT -1.99/+0.00 · UAIUSDT -1.98/+0.00 · BLESSUSDT -1.39/-1.72
- WLFIUSDT +1.48/+1.25 · HUMAUSDT +1.36/+1.32 · SOPHUSDT +1.24/+1.24 · BULLAUSDT -1.19/-1.22 · ONEUSDT +1.06/+0.88 · STRKUSDT +0.88/+0.85
- AGTUSDT -0.83/-0.62 · JCTUSDT -0.58/-0.21 · AKEUSDT -0.49/-0.25 · EVAAUSDT +0.32/+0.00
- monete: paper 58, demo 55; esposizione lorda paper 200.0%, demo 197.2%; somma delle differenze 12.5% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,093.59 USDT, paper 11,368.53; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-04 00 | +0.0433% | +0.0087% | +0.0346% | 52/55 |
| 2026-12-04 08 | +0.0441% | +0.0271% | +0.0171% | 54/57 |
| 2026-12-04 16 | +0.0702% | +0.0244% | +0.0459% | 54/57 |
| 2026-12-04 altre | +0.1650% | +0.1693% | -0.0042% | 57/147 |
| 2026-12-05 00 | +0.0938% | +0.0339% | +0.0598% | 54/57 |
| 2026-12-05 08 | +0.0596% | +0.0323% | +0.0273% | 55/58 |
| 2026-12-05 16 | +0.0644% | +0.0379% | +0.0265% | 55/58 |
| 2026-12-05 altre | +0.0943% | +0.0977% | -0.0033% | 57/159 |
| 2026-12-06 00 | +0.0505% | +0.0252% | +0.0253% | 55/58 |
| 2026-12-06 altre | +0.0185% | +0.0167% | +0.0018% | 20/46 |

- regolamento 2026-12-06 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): XMRUSDT +0.0065/+0.0038 · AIOTUSDT +0.0064/— · ARIAUSDT +0.0049/+0.0014 · 1000PEPEUSDT +0.0034/+0.0026 · 1000BONKUSDT +0.0026/— · VVVUSDT +0.0025/+0.0013 · CYBERUSDT +0.0006/+0.0019 · WLDUSDT +0.0007/+0.0016 · INJUSDT +0.0005/+0.0014 · WLFIUSDT +0.0002/+0.0012 · PIEVERSEUSDT +0.0000/+0.0012 · TRXUSDT +0.0005/+0.0010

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
| regime | 22 | 1.7% |
| recovery | 64 | 4.8% |
| consistency | 17 | 1.3% |
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |
| total_return | 1207 | 91.4% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| pf_ex_top | 242 | 0.7% |
| regime | 2815 | 8.3% |
| total_return | 26463 | 78.0% |
| consistency | 589 | 1.7% |
| trades | 936 | 2.8% |
| holdout | 153 | 0.5% |
| recovery | 2737 | 8.1% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-06 04:02 UTC · coppie validate: **278** · GATE 1 pronto: True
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
