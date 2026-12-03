# 0802-3dic-stato-dopo-il-riavvio.req

_eseguito: 2026-12-03 08:41 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 59.9s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-03 08:40 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14631 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-03 08:39 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-03 08:36 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,641.48** su $10,000 (+16.41%) · costi $15.03 · funding pagato $-616.04
- posizioni: 27 long, 25 short · ultimo ribilancio 2026-11-30
- ordini limite: 371 eseguiti su 371 · tutto a mercato sarebbe costato $52.36 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +10.3%, HYPEUSDT -9.2%, FARTCOINUSDT -7.7%, XPLUSDT -7.6%, XMRUSDT -7.2%, GRASSUSDT -6.8%, ASTERUSDT -6.6%, BCHUSDT +6.2%, XLMUSDT +6.2%, ZROUSDT -6.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-03 08:07 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$10,976.97** su $10,000 (+9.77%) · costi $45.75 · funding pagato $-596.31
- posizioni: 28 long, 27 short · ultimo ribilancio 2026-12-03
- ordini limite: 2232 eseguiti su 2262 · tutto a mercato sarebbe costato $115.13 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +16.7%, AEROUSDT -8.1%, HYPEUSDT -8.0%, XPLUSDT -7.4%, BEAMXUSDT -7.1%, QUSDT -6.8%, FARTCOINUSDT -6.5%, XMRUSDT -6.4%, GRASSUSDT -6.0%, MEGAUSDT -5.9%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-03 08:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,037.40** su $10,000 (+10.37%) · costi $56.01 · funding pagato $-571.87
- posizioni: 28 long, 27 short · ultimo ribilancio 2026-12-03
- ordini limite: 2320 eseguiti su 2335 · tutto a mercato sarebbe costato $153.82 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +16.8%, AEROUSDT -8.1%, HYPEUSDT -8.0%, XPLUSDT -7.4%, BEAMXUSDT -7.1%, QUSDT -6.8%, FARTCOINUSDT -6.5%, XMRUSDT -6.4%, GRASSUSDT -6.0%, MEGAUSDT -5.9%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-03 08:16 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,237.92** su $10,000 (+12.38%) · costi $49.12 · funding pagato $-601.68
- posizioni: 28 long, 27 short · ultimo ribilancio 2026-12-03
- ordini limite: 2131 eseguiti su 2154 · tutto a mercato sarebbe costato $106.61 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +17.9%, AEROUSDT -7.5%, HYPEUSDT -7.4%, XPLUSDT -6.9%, BEAMXUSDT -6.6%, QUSDT -6.3%, FARTCOINUSDT -6.1%, XMRUSDT -5.9%, 1000SHIBUSDT +5.9%, BCHUSDT +5.6%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-03 07:48 UTC)
- equity: **$10,313.71** su $10,000 (+3.14%) · aperte N3 0, E4 0 · chiuse 1, media +62.74% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-03 07:46 UTC)
- equity: **$1,045.33** su $1,000.00 (+4.53%) · posizioni 29 long, 23 short · ordini limite eseguiti 917 su 972 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,393.24
- ultima decisione 2026-12-03: 6 ordini, eseguiti a limite 6, a mercato 0; sotto il minimo 46 variazioni (9.6% del conto); monete che sul demo non ci sono: EVAAUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): EVAAUSDT -0.64%, PIEVERSEUSDT -1.90%, UAIUSDT -1.86%
- stop sul conto: si chiude tutto sotto $699.67 (il più alto fra −35% dal massimo, $1,076.42, e il 65% del capitale di partenza); ora -2.89% dal massimo
- margine (2026-12-03 07:46 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-03 07:46 UTC): 52 monete, scarto totale 9.5% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 11 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-20 | +1.88% | +1.16% | +0.72% | +0.00% | +0.82% |
| 2026-11-21 | -3.13% | -3.07% | -0.06% | +0.00% | -0.11% |
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.25% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.45% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.17% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.17% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.22% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.14% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +0.67% |
| 2026-11-29 | -0.81% | -2.72% | +1.91% | +0.00% | +0.70% |
| 2026-11-30 | -0.06% | -0.67% | +0.61% | +0.00% | -0.08% |
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.32% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | +0.01% |
| 2026-12-03 | +0.23% | +1.67% | -1.44% | +0.00% | -0.96% |

- dal 2026-11-09 (25 giorni): demo +5.04%, paper +4.89%; differenza media al giorno +0.002%, oscillazione 0.773%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno +0.085% (con quelle monete +0.166%), oscillazione 0.477% (con 0.886%); quelle di oggi pesano nel paper G1 il 4.40% lordo del conto (3 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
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
| 2026-12-01 | +0.160% | +0.105% | +0.008% | +0.024% |
| 2026-12-02 | +0.157% | +0.102% | +0.003% | +0.008% |
| 2026-12-03 | +0.065% | +0.069% | +0.001% | +0.004% |

- sul demo, dal 2026-11-07 (27 giorni): funding incassato +40.97 USDT, commissioni pagate 2.09 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-03 08:39 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 48, peso 330 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 335
Dal 2026-11-28 00:00 a 2026-12-03 08:40 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 44 monete su 44

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-28 | 126.34 | 0.0547 | 0.0433% | 8% | 92% | 7 |
| 2026-11-29 | 159.23 | 0.0440 | 0.0277% | 71% | 29% | 33 |
| 2026-11-30 | 399.63 | 0.1089 | 0.0272% | 72% | 28% | 56 |
| 2026-12-01 | 321.17 | 0.0846 | 0.0263% | 79% | 21% | 39 |
| 2026-12-02 | 101.96 | 0.0326 | 0.0319% | 52% | 48% | 17 |
| 2026-12-03 | 31.41 | 0.0100 | 0.0319% | 60% | 40% | 6 |
| 6 giorni | 1,139.73 | 0.3348 | 0.0294% | 65% | 35% | 158 |
- controllo: commissioni dagli incassi 0.3348 USDT, dalle esecuzioni 0.3348 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-28 | +0.7519 | +0.1854 | +0.0282 | +0.1947 | +0.3436 | 52/58 |
| 2026-11-29 | +1.0405 | +0.1535 | +0.2335 | +0.2485 | +0.4050 | 53/57 |
| 2026-11-30 | +1.6996 | +0.3015 | +0.4572 | +0.4902 | +0.4506 | 49/52 |
| 2026-12-01 | +1.6842 | +0.4303 | +0.3563 | +0.3174 | +0.5802 | 49/52 |
| 2026-12-02 | +1.6418 | +0.2711 | +0.3880 | +0.3653 | +0.6174 | 52/55 |
| 2026-12-03 (in corso) | +1.1951 | +0.4646 | +0.5156 | +0.0000 | +0.2149 | 52/55 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +1.2738 | +0.2321 | +0.1489 | +0.2077 | +0.6851 | -1.38% |
| ARIAUSDT | +0.9122 | +0.1244 | +0.1739 | +0.1692 | +0.4447 | -2.83% |
| APRUSDT | +0.7790 | +0.1174 | +0.1514 | +0.1080 | +0.4022 | -3.75% |
| ERAUSDT | +0.3792 | +0.0378 | +0.0768 | +0.0597 | +0.2050 | +2.81% |
| BLESSUSDT | +0.3360 | +0.0500 | +0.0626 | +0.0628 | +0.1607 | -1.32% |
| TRUMPUSDT | +0.2960 | +0.0947 | +0.0925 | +0.1088 | +0.0000 | +2.47% |
| GTCUSDT | +0.2940 | +0.1122 | +0.1309 | +0.0509 | +0.0000 | — |
| QUSDT | +0.2859 | +0.0232 | +0.0584 | +0.0406 | +0.1636 | -6.81% |
| CYBERUSDT | +0.2449 | +0.0356 | +0.1231 | +0.0861 | +0.0000 | +2.11% |
| AIOTUSDT | +0.2410 | +0.0779 | +0.0612 | +0.1018 | +0.0000 | -2.11% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): EVAAUSDT mancante sul demo 6 giorni dal 2026-11-28, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-11-28, UAIUSDT mancante sul demo 6 giorni dal 2026-11-28, IRYSUSDT mancante sul demo 5 giorni dal 2026-11-28, LITUSDT mancante sul demo 1 giorni dal 2026-11-28
- nel paper G1 di oggi ma senza funding sul demo dalle 02 UTC: 3 monete su 55, peso lordo 4.40%: PIEVERSEUSDT -1.90%, UAIUSDT -1.86%, EVAAUSDT -0.64%

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-03 08:40 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,045.33 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +16.66/+16.44 · AEROUSDT -8.11/-7.73 · HYPEUSDT -8.02/-7.71 · XPLUSDT -7.43/-7.42 · BEAMXUSDT -7.15/-7.06 · QUSDT -6.81/-7.14
- FARTCOINUSDT -6.54/-6.89 · XMRUSDT -6.40/-6.27 · GRASSUSDT -5.97/-5.26 · MEGAUSDT -5.85/-5.85 · 1000SHIBUSDT +5.47/+5.53 · BCHUSDT +5.20/+5.32
- XLMUSDT +5.14/+5.19 · DOTUSDT +4.40/+4.64 · ADAUSDT +4.36/+4.54 · OPUSDT +4.11/+4.51 · VVVUSDT -4.07/-3.51 · MAGMAUSDT -3.42/-4.07
- ATOMUSDT +4.01/+4.03 · SANDUSDT +3.98/+3.81 · APRUSDT -3.75/-3.87 · USELESSUSDT -3.51/-3.79 · WLDUSDT +3.61/+3.67 · APTUSDT +3.46/+3.58
- 1000BONKUSDT +3.48/+3.55 · 1000PEPEUSDT +3.47/+3.45 · SEIUSDT +3.16/+3.07 · LSKUSDT +3.14/+3.06 · INJUSDT +2.92/+3.10 · NIGHTUSDT +3.04/+2.76
- JUPUSDT +2.92/+2.66 · ONUSDT -2.89/-2.69 · ARIAUSDT -2.83/-2.59 · ERAUSDT +2.81/+2.83 · BMTUSDT +2.21/+2.48 · TRUMPUSDT +2.47/+2.38
- BIRBUSDT +2.38/+2.22 · ICNTUSDT -2.34/-1.67 · AIOTUSDT -2.11/-1.92 · CYBERUSDT +2.11/+1.99 · AINUSDT -2.04/-1.72 · PIEVERSEUSDT -1.90/+0.00
- IDOLUSDT -1.87/-1.84 · UAIUSDT -1.86/+0.00 · BULLAUSDT -1.38/-1.80 · AGTUSDT -0.78/-1.61 · WLFIUSDT +1.45/+1.37 · BLESSUSDT -1.32/-0.91
- SOPHUSDT +1.17/+1.07 · HUMAUSDT +1.15/+1.02 · ONEUSDT +0.96/+1.03 · INITUSDT +0.77/+0.61 · EVAAUSDT -0.64/+0.00 · JCTUSDT -0.54/-0.49
- AKEUSDT -0.46/+0.02
- monete: paper 55, demo 52; esposizione lorda paper 200.0%, demo 193.7%; somma delle differenze 16.0% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,045.33 USDT, paper 10,976.97; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-01 00 | +0.0412% | +0.0283% | +0.0128% | 49/52 |
| 2026-12-01 08 | +0.0341% | +0.0126% | +0.0215% | 49/52 |
| 2026-12-01 16 | +0.0304% | +0.0172% | +0.0131% | 49/52 |
| 2026-12-01 altre | +0.0555% | +0.0468% | +0.0088% | 51/111 |
| 2026-12-02 00 | +0.0259% | +0.0231% | +0.0029% | 49/52 |
| 2026-12-02 08 | +0.0371% | +0.0188% | +0.0183% | 52/55 |
| 2026-12-02 16 | +0.0349% | +0.0197% | +0.0153% | 52/55 |
| 2026-12-02 altre | +0.0591% | +0.0384% | +0.0207% | 57/120 |
| 2026-12-03 00 | +0.0444% | +0.0256% | +0.0188% | 52/55 |
| 2026-12-03 08 | +0.0493% | +0.0316% | +0.0177% | 52/55 |
| 2026-12-03 altre | +0.0206% | +0.0120% | +0.0085% | 19/40 |

- regolamento 2026-12-03 08, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): XMRUSDT +0.0067/+0.0024 · AIOTUSDT +0.0059/+0.0016 · MAGMAUSDT +0.0050/+0.0027 · BULLAUSDT +0.0044/+0.0021 · APRUSDT +0.0035/— · TRXUSDT -0.0016/+0.0034 · ARIAUSDT +0.0032/— · 1000PEPEUSDT +0.0024/+0.0024 · CYBERUSDT +0.0002/+0.0022 · QUSDT +0.0021/+0.0015 · XLMUSDT -0.0005/+0.0016 · WLDUSDT +0.0003/+0.0014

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
| consistency | 17 | 1.3% |
| recovery | 64 | 4.8% |
| trades | 6 | 0.5% |
| holdout | 1 | 0.1% |
| total_return | 1207 | 91.4% |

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

- ultimo giro: 2026-12-03 08:00 UTC · coppie validate: **278** · GATE 1 pronto: True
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
