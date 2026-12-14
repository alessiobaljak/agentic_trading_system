# 0830-14dic-stato-ribilancio.req

_eseguito: 2026-12-14 04:20 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 70.5s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-12-14 04:19 UTC_
- macchina: disco / libero 60G su 75G (usato 17%) · memoria disponibile 14648 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-12-14 04:19 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-12-14 04:06 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$12,551.68** su $10,000 (+25.52%) · costi $51.14 · funding pagato $-851.87
- posizioni: 28 long, 25 short · ultimo ribilancio 2026-12-14
- ordini limite: 495 eseguiti su 500 · tutto a mercato sarebbe costato $80.32 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -13.4%, SKYUSDT -9.9%, LITUSDT -9.7%, ZROUSDT -9.2%, FARTCOINUSDT -9.1%, ASTERUSDT -9.1%, PROMUSDT -8.3%, VVVUSDT -8.0%, ATOMUSDT +8.0%, XLMUSDT +7.8%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-12-14 04:11 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,138.31** su $10,000 (+11.38%) · costi $75.82 · funding pagato $-876.94
- posizioni: 35 long, 24 short · ultimo ribilancio 2026-12-14
- ordini limite: 2846 eseguiti su 2910 · tutto a mercato sarebbe costato $157.96 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -14.5%, HYPEUSDT -13.8%, SKYUSDT -10.2%, LITUSDT -10.0%, FARTCOINUSDT -9.4%, PROMUSDT -8.6%, VVVUSDT -8.3%, XMRUSDT -8.0%, USELESSUSDT -7.1%, LABUSDT -6.6%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-12-14 04:15 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,220.60** su $10,000 (+12.21%) · costi $102.83 · funding pagato $-868.49
- posizioni: 30 long, 20 short · ultimo ribilancio 2026-12-14
- ordini limite: 2925 eseguiti su 2959 · tutto a mercato sarebbe costato $214.24 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -18.8%, SKYUSDT -13.2%, LITUSDT -12.9%, PROMUSDT -11.1%, VVVUSDT -10.7%, XMRUSDT -10.3%, LABUSDT -8.5%, ARIAUSDT -8.5%, ELSAUSDT -7.1%, ADAUSDT +7.0%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-12-14 03:19 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,168.30** su $10,000 (+11.68%) · costi $91.15 · funding pagato $-875.96
- posizioni: 35 long, 24 short · ultimo ribilancio 2026-12-14
- ordini limite: 2765 eseguiti su 2802 · tutto a mercato sarebbe costato $148.77 · in attesa del controllo dell'ora: 0
- pesi maggiori: AEROUSDT -14.9%, HYPEUSDT -14.2%, SKYUSDT -10.4%, LITUSDT -10.2%, FARTCOINUSDT -9.6%, PROMUSDT -8.8%, VVVUSDT -8.5%, XMRUSDT -8.2%, USELESSUSDT -7.3%, LABUSDT -6.7%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-12-14 03:34 UTC)
- equity: **$10,834.81** su $10,000 (+8.35%) · aperte N3 0, E4 0 · chiuse 2, media +81.90% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-12-14 03:27 UTC)
- equity: **$1,094.73** su $1,000.00 (+9.47%) · posizioni 34 long, 20 short · ordini limite eseguiti 1175 su 1242 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,442.64
- ultima decisione 2026-12-14: 43 ordini, eseguiti a limite 37, a mercato 6; sotto il minimo 18 variazioni (4.6% del conto); monete che sul demo non ci sono: ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): ELSAUSDT -5.49%, EVAAUSDT -1.17%, LITUSDT -9.98%, MMTUSDT +1.39%, PIEVERSEUSDT -4.11%
- stop sul conto: si chiude tutto sotto $725.12 (il più alto fra −35% dal massimo, $1,115.56, e il 65% del capitale di partenza); ora -1.87% dal massimo
- margine (2026-12-14 03:27 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-12-14 03:27 UTC): 54 monete, scarto totale 4.8% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 22 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-12-01 | -0.51% | -0.45% | -0.06% | +0.00% | +0.96% |
| 2026-12-02 | -0.94% | -1.17% | +0.23% | +0.00% | -0.24% |
| 2026-12-03 | +2.11% | +3.28% | -1.17% | +0.00% | -0.41% |
| 2026-12-04 | +0.16% | +0.22% | -0.06% | +0.00% | -0.39% |
| 2026-12-05 | +3.53% | +2.85% | +0.69% | +4.53% | +0.29% |
| 2026-12-06 | -0.93% | -1.36% | +0.43% | +0.20% | -0.16% |
| 2026-12-07 | -0.45% | -1.69% | +1.25% | +0.30% | -0.25% |
| 2026-12-08 | -2.83% | -2.91% | +0.08% | -0.03% | +0.15% |
| 2026-12-09 | +0.04% | +0.19% | -0.15% | +0.37% | -0.52% |
| 2026-12-10 | +0.50% | -0.11% | +0.60% | -0.35% | +0.67% |
| 2026-12-11 | +2.25% | +2.69% | -0.45% | -0.03% | -1.59% |
| 2026-12-12 | -2.67% | -2.74% | +0.07% | +0.05% | +0.23% |
| 2026-12-13 | +1.11% | +0.95% | +0.16% | +0.00% | -0.20% |
| 2026-12-14 | +2.25% | +2.01% | +0.24% | +0.00% | -0.21% |

- dal 2026-11-09 (36 giorni): demo +10.00%, paper +6.44%; differenza media al giorno +0.089%, oscillazione 0.681%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.119% (con quelle monete +0.134%), oscillazione 0.599% (con 0.560%); quelle di oggi pesano nel paper G1 il 22.13% lordo del conto (5 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: IRYSUSDT, UAIUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-12-01 | +0.160% | +0.105% | +0.008% | +0.024% |
| 2026-12-02 | +0.157% | +0.102% | +0.003% | +0.008% |
| 2026-12-03 | +0.206% | +0.119% | +0.001% | +0.004% |
| 2026-12-04 | +0.331% | +0.233% | +0.004% | +0.015% |
| 2026-12-05 | +0.309% | +0.200% | +0.008% | +0.008% |
| 2026-12-06 | +0.280% | +0.184% | +0.007% | +0.008% |
| 2026-12-07 | +0.321% | +0.216% | +0.020% | +0.037% |
| 2026-12-08 | +0.278% | +0.133% | +0.024% | +0.048% |
| 2026-12-09 | +0.273% | +0.167% | +0.003% | +0.016% |
| 2026-12-10 | +0.304% | +0.133% | +0.012% | +0.020% |
| 2026-12-11 | +0.451% | +0.514% | +0.004% | +0.003% |
| 2026-12-12 | +0.543% | +0.337% | +0.004% | +0.033% |
| 2026-12-13 | +0.453% | +0.308% | +0.003% | +0.029% |
| 2026-12-14 | +0.064% | +0.062% | +0.023% | +0.056% |

- sul demo, dal 2026-11-07 (38 giorni): funding incassato +81.26 USDT, commissioni pagate 3.29 USDT

## F5 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-12-13 06:27 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 58, peso 380 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 175
Dal 2026-12-09 00:00 a 2026-12-14 04:19 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 54 monete su 54

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-12-09 | 107.50 | 0.0279 | 0.0260% | 60% | 40% | 19 |
| 2026-12-10 | 425.49 | 0.1303 | 0.0306% | 50% | 50% | 48 |
| 2026-12-11 | 111.86 | 0.0470 | 0.0420% | 19% | 81% | 10 |
| 2026-12-12 | 140.26 | 0.0447 | 0.0319% | 59% | 41% | 21 |
| 2026-12-13 | 115.85 | 0.0304 | 0.0262% | 63% | 37% | 22 |
| 2026-12-14 | 975.64 | 0.2510 | 0.0257% | 72% | 28% | 102 |
| 6 giorni | 1,876.60 | 0.5313 | 0.0283% | 62% | 38% | 222 |
- controllo: commissioni dagli incassi 0.5313 USDT, dalle esecuzioni 0.5313 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-12-09 | +2.8896 | +0.6713 | +0.7936 | +0.5941 | +0.8307 | 50/55 |
| 2026-12-10 | +3.2305 | +0.8428 | +0.6562 | +0.7108 | +1.0207 | 49/54 |
| 2026-12-11 | +4.9043 | +0.5276 | +0.8434 | +1.2019 | +2.3314 | 50/55 |
| 2026-12-12 | +5.7468 | +1.1496 | +1.2040 | +1.2197 | +2.1735 | 51/56 |
| 2026-12-13 | +4.8547 | +0.8733 | +1.1475 | +0.8950 | +1.9388 | 51/56 |
| 2026-12-14 (in corso) | +1.1132 | +0.6954 | +0.0000 | +0.0000 | +0.4178 | —/59 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BARDUSDT | +5.2253 | +0.5955 | +0.9868 | +1.0721 | +2.5709 | +2.99% |
| ONUSDT | +2.9891 | +0.4546 | +0.4295 | +0.4738 | +1.6312 | — |
| ARIAUSDT | +2.7530 | +0.4938 | +0.3996 | +0.4533 | +1.4063 | -6.55% |
| HUSDT | +1.7939 | +0.2868 | +0.3182 | +0.3197 | +0.8693 | — |
| AIOTUSDT | +1.4178 | +0.7662 | +0.4116 | +0.2400 | +0.0000 | — |
| ATOMUSDT | +0.7519 | +0.2407 | +0.2557 | +0.2554 | +0.0000 | +6.12% |
| AINUSDT | +0.7208 | +0.1313 | +0.1850 | +0.0692 | +0.3352 | — |
| JCTUSDT | +0.6092 | +0.0843 | +0.1273 | +0.1167 | +0.2808 | -4.84% |
| 1000BONKUSDT | +0.6075 | +0.1807 | +0.2314 | +0.1954 | +0.0000 | +5.01% |
| KAVAUSDT | +0.5985 | +0.2178 | +0.1748 | +0.2059 | +0.0000 | +2.13% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): ELSAUSDT mancante sul demo 6 giorni dal 2026-12-09, EVAAUSDT mancante sul demo 6 giorni dal 2026-12-09, MMTUSDT mancante sul demo 6 giorni dal 2026-12-09, PIEVERSEUSDT mancante sul demo 6 giorni dal 2026-12-09, UAIUSDT mancante sul demo 5 giorni dal 2026-12-09, LITUSDT mancante sul demo 1 giorni dal 2026-12-14
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-12-14 04:20 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,094.73 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- AEROUSDT -14.53/-14.29 · HYPEUSDT -13.81/-13.38 · SKYUSDT -10.16/-9.89 · LITUSDT -9.98/+0.00 · FARTCOINUSDT -9.36/-9.30 · PROMUSDT -8.57/-8.19
- VVVUSDT -8.26/-7.71 · XMRUSDT -7.98/-7.30 · USELESSUSDT -7.10/-7.02 · LABUSDT -6.57/-6.39 · ARIAUSDT -6.55/-6.34 · ADAUSDT +6.35/+6.29
- AVAXUSDT +6.31/+6.28 · 1000SHIBUSDT +6.27/+6.18 · ATOMUSDT +6.12/+6.03 · XLMUSDT +5.95/+5.81 · NIGHTUSDT +5.30/+5.67 · ELSAUSDT -5.49/+0.00
- SOPHUSDT -5.33/-5.30 · SANDUSDT +5.29/+5.23 · STXUSDT +4.96/+5.17 · APTUSDT +4.74/+5.14 · DOTUSDT +5.11/+5.06 · BCHUSDT +5.07/+4.70
- FETUSDT +5.05/+4.87 · 1000BONKUSDT +5.01/+4.95 · WLDUSDT +4.95/+4.83 · JCTUSDT -4.84/-4.70 · RAYSOLUSDT +4.51/+4.84 · TIAUSDT +4.70/+4.83
- SEIUSDT +4.77/+4.73 · 1000PEPEUSDT +4.76/+4.69 · 1000LUNCUSDT +4.73/+4.65 · ONEUSDT +4.46/+4.71 · INJUSDT +4.29/+4.53 · EIGENUSDT +4.37/+4.36
- BERAUSDT +4.29/+4.23 · JUPUSDT +4.28/+4.22 · TRUMPUSDT +4.17/+4.24 · IDOLUSDT -4.19/-4.01 · PIEVERSEUSDT -4.11/+0.00 · INITUSDT -4.08/-3.20
- AGTUSDT -4.08/-3.95 · AKEUSDT -4.07/-4.06 · RIVERUSDT -3.66/-3.45 · ERAUSDT +3.51/+3.46 · ALGOUSDT +3.39/+3.39 · BARDUSDT +2.99/+3.03
- ACEUSDT +2.97/+2.94 · BLESSUSDT -2.56/-2.06 · BLURUSDT +2.49/+2.46 · BULLAUSDT -2.34/-1.96 · KAVAUSDT +2.13/+2.25 · WLFIUSDT +2.22/+2.07
- ICNTUSDT +1.80/+1.69 · STRKUSDT +1.30/+1.45 · MMTUSDT +1.39/+0.00 · FIGHTUSDT -1.22/-1.21 · EVAAUSDT -1.17/+0.00
- monete: paper 59, demo 54; esposizione lorda paper 300.0%, demo 272.7%; somma delle differenze 31.9% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,094.73 USDT, paper 11,138.31; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-12-12 00 | +0.1050% | +0.0251% | +0.0799% | 50/55 |
| 2026-12-12 08 | +0.1100% | +0.0463% | +0.0637% | 51/56 |
| 2026-12-12 16 | +0.1114% | +0.0469% | +0.0645% | 51/56 |
| 2026-12-12 altre | +0.1985% | +0.2086% | -0.0100% | 54/135 |
| 2026-12-13 00 | +0.0798% | +0.0286% | +0.0512% | 51/56 |
| 2026-12-13 08 | +0.1048% | +0.0398% | +0.0651% | 51/56 |
| 2026-12-13 16 | +0.0818% | +0.0309% | +0.0509% | 51/56 |
| 2026-12-13 altre | +0.1771% | +0.2026% | -0.0254% | 54/135 |
| 2026-12-14 00 | +0.0635% | +0.0341% | +0.0295% | 51/56 |
| 2026-12-14 altre | +0.0382% | +0.0284% | +0.0098% | 16/44 |

- regolamento 2026-12-14 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): XMRUSDT -0.0279/— · BARDUSDT +0.0234/+0.0064 · SOPHUSDT +0.0083/+0.0014 · ARIAUSDT +0.0082/— · ONUSDT +0.0068/— · HUSDT +0.0047/— · ATOMUSDT +0.0032/+0.0009 · SANDUSDT +0.0029/+0.0017 · PIEVERSEUSDT +0.0000/+0.0024 · ADAUSDT +0.0018/+0.0013 · WLDUSDT -0.0003/+0.0016 · ERAUSDT -0.0002/+0.0013 · FETUSDT +0.0003/+0.0013 · SEIUSDT -0.0005/+0.0009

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
| recovery | 64 | 4.8% |
| consistency | 17 | 1.3% |
| total_return | 1207 | 91.4% |
| pf_ex_top | 3 | 0.2% |
| trades | 6 | 0.5% |
| regime | 22 | 1.7% |
| holdout | 1 | 0.1% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| recovery | 2737 | 8.1% |
| consistency | 589 | 1.7% |
| holdout | 153 | 0.5% |
| pf_ex_top | 242 | 0.7% |
| trades | 936 | 2.8% |
| regime | 2815 | 8.3% |
| total_return | 26463 | 78.0% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-12-14 04:01 UTC · coppie validate: **278** · GATE 1 pronto: True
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
