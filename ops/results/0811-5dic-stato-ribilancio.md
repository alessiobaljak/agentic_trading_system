# 0811-5dic-stato-ribilancio.req

_eseguito: 2026-12-05 04:22 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 63.9s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-05 04:21 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14590 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-05 04:21 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-05 03:50 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,940.93** su $10,000 (+19.41%) · costi $15.03 · funding pagato $-646.77
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-05 04:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,252.44** su $10,000 (+12.52%) · costi $48.41 · funding pagato $-637.22
- posizioni: 32 long, 26 short · ultimo ribilancio 2026-12-05
- ordini limite: 2345 eseguiti su 2378 · tutto a mercato sarebbe costato $120.07 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +11.8%, HYPEUSDT -8.8%, BEAMXUSDT -8.2%, AEROUSDT -7.9%, QUSDT -6.7%, MEGAUSDT -6.4%, XMRUSDT -5.9%, GRASSUSDT -5.3%, FARTCOINUSDT -5.2%, XLMUSDT +4.9%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-05 04:12 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,356.31** su $10,000 (+13.56%) · costi $59.63 · funding pagato $-613.04
- posizioni: 26 long, 26 short · ultimo ribilancio 2026-12-05
- ordini limite: 2432 eseguiti su 2449 · tutto a mercato sarebbe costato $161.29 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +14.2%, HYPEUSDT -8.6%, BEAMXUSDT -8.0%, AEROUSDT -7.7%, QUSDT -6.5%, RAYSOLUSDT -6.3%, MEGAUSDT -6.2%, XLMUSDT +5.9%, XMRUSDT -5.7%, GRASSUSDT -5.1%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-05 04:16 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,189.67** su $10,000 (+11.90%) · costi $65.09 · funding pagato $-642.11
- posizioni: 32 long, 26 short · ultimo ribilancio 2026-12-05
- ordini limite: 2245 eseguiti su 2270 · tutto a mercato sarebbe costato $111.60 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +12.0%, HYPEUSDT -8.6%, BEAMXUSDT -8.0%, AEROUSDT -7.8%, QUSDT -6.5%, MEGAUSDT -6.2%, XMRUSDT -5.8%, GRASSUSDT -5.2%, FARTCOINUSDT -5.0%, XLMUSDT +5.0%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-05 04:03 UTC)
- equity: **$10,314.39** su $10,000 (+3.14%) · aperte N3 0, E4 1 · chiuse 1, media +62.74% a operazione · E4 in attesa 0
- aperte: E4 BULLAUSDT +0.1% (fino al 2026-12-12)

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-05 04:01 UTC)
- equity: **$1,074.80** su $1,000.00 (+7.48%) · posizioni 31 long, 24 short · ordini limite eseguiti 963 su 1018 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,422.71
- ultima decisione 2026-12-05: 35 ordini, eseguiti a limite 35, a mercato 0; sotto il minimo 22 variazioni (6.7% del conto); monete che sul demo non ci sono: PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): PIEVERSEUSDT -2.10%, UAIUSDT -2.13%
- stop sul conto: si chiude tutto sotto $701.43 (il più alto fra −35% dal massimo, $1,079.12, e il 65% del capitale di partenza); ora -0.40% dal massimo
- margine (2026-12-05 04:01 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-05 04:01 UTC): 55 monete, scarto totale 6.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 13 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.84% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.70% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.39% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.46% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.33% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.58% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +1.66% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +2.49% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | +0.98% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.21% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.30% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.79% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | -0.02% |
| 2026-12-05 | +0.77% | +0.69% | +0.07% | +0.01% | -0.84% |

- dal 2026-11-09 (27 giorni): demo +8.00%, paper +7.53%; differenza media al giorno +0.013%, oscillazione 0.724%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.215% (con quelle monete +0.139%), oscillazione 0.990% (con 0.836%); quelle di oggi pesano nel paper G1 il 4.23% lordo del conto (2 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-04 | +0.331% | +0.233% | +0.004% | +0.015% |
| 2026-12-05 | +0.168% | +0.082% | +0.008% | +0.008% |

- sul demo, dal 2026-11-07 (29 giorni): funding incassato +47.83 USDT, commissioni pagate 2.22 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-04 01:16 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 54, peso 360 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 155
Dal 2026-11-30 00:00 a 2026-12-05 04:21 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 50 monete su 50

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-30 | 404.91 | 0.1089 | 0.0269% | 72% | 28% | 58 |
| 2026-12-01 | 328.82 | 0.0846 | 0.0257% | 79% | 21% | 40 |
| 2026-12-02 | 97.04 | 0.0326 | 0.0336% | 49% | 51% | 17 |
| 2026-12-03 | 36.92 | 0.0100 | 0.0272% | 66% | 34% | 8 |
| 2026-12-04 | 144.93 | 0.0377 | 0.0260% | 67% | 33% | 17 |
| 2026-12-05 | 311.33 | 0.0863 | 0.0277% | 69% | 31% | 54 |
| 6 giorni | 1,323.96 | 0.3601 | 0.0272% | 71% | 29% | 194 |
- controllo: commissioni dagli incassi 0.3601 USDT, dalle esecuzioni 0.3601 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-30 | +1.6996 | +0.3015 | +0.4572 | +0.4902 | +0.4506 | 49/52 |
| 2026-12-01 | +1.6842 | +0.4303 | +0.3563 | +0.3174 | +0.5802 | 49/52 |
| 2026-12-02 | +1.6418 | +0.2711 | +0.3880 | +0.3653 | +0.6174 | 52/55 |
| 2026-12-03 | +2.1962 | +0.4646 | +0.5156 | +0.5526 | +0.6633 | 52/55 |
| 2026-12-04 | +3.5289 | +0.4734 | +0.4826 | +0.7681 | +1.8049 | 54/57 |
| 2026-12-05 (in corso) | +1.8076 | +1.0254 | +0.0000 | +0.0000 | +0.7822 | —/58 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +3.2411 | +0.3766 | +0.3196 | +0.5425 | +2.0024 | -1.55% |
| ARIAUSDT | +1.0993 | +0.1673 | +0.1926 | +0.1887 | +0.5507 | -3.12% |
| APRUSDT | +0.9729 | +0.1543 | +0.1686 | +0.1514 | +0.4987 | -4.05% |
| XMRUSDT | +0.7066 | +0.1770 | +0.2775 | +0.2521 | +0.0000 | -5.88% |
| QUSDT | +0.6100 | +0.0688 | +0.0944 | +0.1285 | +0.3184 | -6.66% |
| AIOTUSDT | +0.4939 | +0.1477 | +0.1506 | +0.1956 | +0.0000 | -2.33% |
| ONUSDT | +0.4543 | +0.0608 | +0.0692 | +0.0649 | +0.2594 | -2.97% |
| TRUMPUSDT | +0.3172 | +0.1151 | +0.1021 | +0.0999 | +0.0000 | +2.81% |
| MAGMAUSDT | +0.2743 | +0.0285 | +0.0781 | +0.0713 | +0.0964 | -4.00% |
| CYBERUSDT | +0.2560 | +0.0413 | +0.1241 | +0.0906 | +0.0000 | +2.17% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-11-30, UAIUSDT mancante sul demo 6 giorni dal 2026-11-30, EVAAUSDT mancante sul demo 4 giorni dal 2026-11-30, IRYSUSDT mancante sul demo 3 giorni dal 2026-11-30
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-05 04:22 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,074.80 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +11.76/+11.52 · HYPEUSDT -8.76/-8.58 · BEAMXUSDT -8.21/-8.31 · AEROUSDT -7.93/-7.95 · QUSDT -6.66/-6.67 · MEGAUSDT -6.35/-6.43
- XMRUSDT -5.88/-5.93 · GRASSUSDT -5.27/-5.38 · FARTCOINUSDT -5.15/-4.67 · XLMUSDT +4.88/+4.52 · XPLUSDT -4.84/-4.52 · VVVUSDT -4.60/-4.64
- 1000SHIBUSDT +4.39/+4.52 · BCHUSDT +4.13/+4.37 · ADAUSDT +4.10/+3.74 · APRUSDT -4.05/-4.04 · MAGMAUSDT -4.00/-3.94 · USELESSUSDT -3.73/-3.93
- AVAXUSDT +3.81/+3.52 · OPUSDT +3.70/+3.77 · ATOMUSDT +3.72/+3.35 · DOTUSDT +3.43/+3.54 · SANDUSDT +3.42/+3.04 · 1000BONKUSDT +3.30/+3.40
- STXUSDT +3.32/+3.30 · 1000PEPEUSDT +3.30/+3.30 · APTUSDT +3.29/+3.01 · LSKUSDT +3.28/+3.25 · WLDUSDT +3.16/+2.88 · SEIUSDT +3.06/+3.12
- ARIAUSDT -3.12/-3.10 · ONUSDT -2.97/-3.04 · NIGHTUSDT +3.03/+2.67 · BMTUSDT +2.97/+3.00 · TRUMPUSDT +2.81/+2.94 · INJUSDT +2.82/+2.79
- MONUSDT +2.66/+2.77 · JUPUSDT +2.74/+2.26 · ERAUSDT +2.59/+2.54 · ICNTUSDT -2.55/-2.57 · AIOTUSDT -2.33/-2.48 · AINUSDT -2.23/-2.37
- STRKUSDT +2.04/+2.33 · CYBERUSDT +2.17/+2.22 · UAIUSDT -2.13/+0.00 · IDOLUSDT -2.12/-1.64 · PIEVERSEUSDT -2.10/+0.00 · BULLAUSDT -1.55/-1.89
- BLESSUSDT -1.47/-1.47 · WLFIUSDT +1.47/+1.38 · HUMAUSDT +1.29/+1.37 · SOPHUSDT +1.21/+0.77 · ONEUSDT +1.03/+0.89 · AGTUSDT -0.88/-0.63
- INITUSDT +0.83/+0.70 · JCTUSDT -0.60/-0.26 · AKEUSDT -0.51/-0.25 · EVAAUSDT +0.31/+0.00
- monete: paper 58, demo 55; esposizione lorda paper 200.0%, demo 191.5%; somma delle differenze 14.0% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,074.80 USDT, paper 11,252.44; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-03 00 | +0.0432% | +0.0250% | +0.0183% | 52/55 |
| 2026-12-03 08 | +0.0480% | +0.0309% | +0.0171% | 52/55 |
| 2026-12-03 16 | +0.0514% | +0.0324% | +0.0191% | 52/55 |
| 2026-12-03 altre | +0.0617% | +0.0294% | +0.0323% | 57/120 |
| 2026-12-04 00 | +0.0440% | +0.0087% | +0.0353% | 52/55 |
| 2026-12-04 08 | +0.0449% | +0.0273% | +0.0176% | 54/57 |
| 2026-12-04 16 | +0.0715% | +0.0246% | +0.0469% | 54/57 |
| 2026-12-04 altre | +0.1679% | +0.1710% | -0.0031% | 57/147 |
| 2026-12-05 00 | +0.0954% | +0.0343% | +0.0611% | 54/57 |
| 2026-12-05 altre | +0.0728% | +0.0474% | +0.0254% | 19/47 |

- regolamento 2026-12-05 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): BULLAUSDT +0.0612/+0.0103 · XMRUSDT +0.0075/+0.0035 · AEROUSDT -0.0037/— · ARIAUSDT +0.0036/— · TRXUSDT -0.0007/+0.0035 · AIOTUSDT +0.0035/— · 1000BONKUSDT +0.0031/+0.0010 · WLDUSDT +0.0014/+0.0022 · XLMUSDT +0.0001/+0.0020 · DOTUSDT +0.0012/+0.0015 · CYBERUSDT +0.0009/+0.0012 · ADAUSDT +0.0012/+0.0012 · 1000PEPEUSDT +0.0010/+0.0010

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
| regime | 22 | 1.7% |
| pf_ex_top | 3 | 0.2% |
| total_return | 1207 | 91.4% |
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |
| consistency | 17 | 1.3% |
| holdout | 1 | 0.1% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| total_return | 26463 | 78.0% |
| pf_ex_top | 242 | 0.7% |
| regime | 2815 | 8.3% |
| recovery | 2737 | 8.1% |
| trades | 936 | 2.8% |
| consistency | 589 | 1.7% |
| holdout | 153 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-05 04:03 UTC · coppie validate: **278** · GATE 1 pronto: True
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
