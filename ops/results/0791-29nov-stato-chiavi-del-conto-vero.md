# 0791-29nov-stato-chiavi-del-conto-vero.req

_eseguito: 2026-11-29 05:40 UTC_

**richiesta:** `stato`
**eseguito:** `.venv/bin/python -m scripts.state_snapshot --no-write`
**esito:** codice 0 in 45.7s

```
[firebase] connesso (Firestore + RTDB)
# Stato sistema (snapshot)
_Generato: 2026-11-29 05:40 UTC_
- macchina: disco / libero 59G su 75G (usato 19%) · memoria disponibile 14625 MB su 15609, swap usata 0 MB su 0 · orologio sincronizzato (NTP active)

## Il bot (un solo processo: paper, demo e conto vero)
- stato: **running** (🟢 online)
- ultimo heartbeat: 2026-11-29 05:39 UTC
- DRY_RUN: True

## Paper F5 (strategie nuove, eseguito dal bot)
- stato: **acceso** (2026-11-29 04:53 UTC)
- prova a secco (2026-10-25 08:29 UTC, pesi del 2026-10-19): universo 100, 20 long, 20 short; pesi maggiori CRVUSDT -6.3%, ETHFIUSDT -6.2%, LITUSDT -6.0%, MORPHOUSDT -7.9%, POLUSDT +6.3%, TRXUSDT +38.1%, WLFIUSDT -14.2%, XMRUSDT -11.7%, ZECUSDT -5.8%, ZENUSDT -6.6%
- equity: **$11,782.62** su $10,000 (+17.83%) · costi $12.65 · funding pagato $-561.82
- posizioni: 31 long, 28 short · ultimo ribilancio 2026-11-23
- ordini limite: 309 eseguiti su 309 · tutto a mercato sarebbe costato $44.04 · in attesa del controllo dell'ora: 0
- pesi maggiori: WLFIUSDT -14.2%, XMRUSDT -7.3%, HYPEUSDT -7.0%, TRXUSDT +7.0%, RENDERUSDT -6.3%, FARTCOINUSDT -5.9%, XPLUSDT -5.6%, XLMUSDT +5.6%, ASTERUSDT -5.5%, BCHUSDT +5.2%

## Paper G1 (F5 decisa ogni giorno, eseguito dal bot)
- stato: **acceso** (2026-11-29 05:06 UTC)
- prova a secco (2026-10-23 20:32 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori 1000BONKUSDT +8.6%, ACEUSDT +7.3%, ALGOUSDT +7.5%, ASTERUSDT -11.2%, ATOMUSDT +7.4%, PENGUUSDT -6.6%, POLUSDT +9.6%, STXUSDT +6.4%, WLFIUSDT -10.5%, XMRUSDT -11.2%
- equity: **$11,444.63** su $10,000 (+14.45%) · costi $40.41 · funding pagato $-542.44
- posizioni: 29 long, 28 short · ultimo ribilancio 2026-11-29
- ordini limite: 2022 eseguiti su 2038 · tutto a mercato sarebbe costato $105.46 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +8.4%, HYPEUSDT -7.7%, AEROUSDT -7.2%, RENDERUSDT -6.4%, 1000SHIBUSDT +6.3%, FARTCOINUSDT -6.1%, XMRUSDT -5.8%, XLMUSDT +5.7%, GRASSUSDT -5.4%, BCHUSDT +5.4%

## Paper G11 (G1 con il funding fresco, a confronto con G1)
- stato: **acceso** (2026-11-29 05:11 UTC)
- prova a secco (2026-10-23 20:36 UTC, pesi del 2026-10-23): universo 100, 20 long, 20 short; pesi maggiori ACEUSDT +7.4%, ADAUSDT +9.6%, ASTERUSDT -11.3%, ATOMUSDT +7.4%, AVAXUSDT +8.8%, PENGUUSDT -6.6%, POLUSDT +9.7%, WLFIUSDT -10.5%, XMRUSDT -11.3%, ZENUSDT -6.2%
- equity: **$11,591.98** su $10,000 (+15.92%) · costi $49.58 · funding pagato $-514.56
- posizioni: 29 long, 25 short · ultimo ribilancio 2026-11-29
- ordini limite: 2104 eseguiti su 2112 · tutto a mercato sarebbe costato $144.94 · in attesa del controllo dell'ora: 0
- pesi maggiori: HYPEUSDT -9.3%, AEROUSDT -8.7%, TRXUSDT +8.2%, FARTCOINUSDT -7.3%, XMRUSDT -7.0%, GRASSUSDT -6.5%, XPLUSDT -6.4%, MEGAUSDT -6.3%, BEATUSDT -5.9%, XLMUSDT +5.5%

## Paper G1N (G1 neutra al mercato, a confronto con G1; per i soldi veri resta G1, revisione del 29 ottobre)
- stato: **acceso** (2026-11-29 05:15 UTC)
- prova a secco (2026-10-25 08:33 UTC, pesi del 2026-10-25): universo 100, 20 long, 20 short; pesi maggiori ALGOUSDT +6.1%, ASTERUSDT -8.9%, ATOMUSDT +5.7%, BTCUSDT -15.2%, LABUSDT -4.9%, POLUSDT +8.3%, TRXUSDT +45.0%, WLFIUSDT -9.4%, XMRUSDT -7.8%, ZENUSDT -5.2%
- equity: **$11,772.52** su $10,000 (+17.73%) · costi $39.23 · funding pagato $-546.61
- posizioni: 29 long, 28 short · ultimo ribilancio 2026-11-29
- ordini limite: 1920 eseguiti su 1930 · tutto a mercato sarebbe costato $96.72 · in attesa del controllo dell'ora: 0
- pesi maggiori: TRXUSDT +8.7%, HYPEUSDT -7.5%, AEROUSDT -7.1%, 1000SHIBUSDT +6.4%, RENDERUSDT -6.2%, FARTCOINUSDT -5.9%, XLMUSDT +5.8%, XMRUSDT -5.7%, BCHUSDT +5.6%, GRASSUSDT -5.3%

## Paper N3 ed E4 (eventi, eseguito dal bot)
- stato: **acceso** (2026-11-29 05:19 UTC)
- equity: **$10,313.71** su $10,000 (+3.14%) · aperte N3 0, E4 0 · chiuse 1, media +62.74% a operazione · E4 in attesa 0

## G1 sul conto demo di Binance (ordini veri, soldi finti)
- stato: **acceso** (2026-11-29 05:11 UTC)
- equity: **$1,072.68** su $1,000.00 (+7.27%) · posizioni 28 long, 25 short · ordini limite eseguiti 849 su 902 · in attesa 0
- conto ridotto: il demo lavora come un conto di $1,000 (prova 148, il capitale del proprietario); valore vero del conto demo $5,420.59
- ultima decisione 2026-11-29: 25 ordini, eseguiti a limite 24, a mercato 1; sotto il minimo 28 variazioni (7.2% del conto); monete che sul demo non ci sono: EVAAUSDT, IRYSUSDT, PIEVERSEUSDT, UAIUSDT
- peso nel paper G1 delle monete rifiutate o mancanti sul demo (MIGLIORARE_G1.md, voce 4): EVAAUSDT -0.88%, IRYSUSDT +2.14%, PIEVERSEUSDT -1.81%, UAIUSDT -1.47%
- stop sul conto: si chiude tutto sotto $699.67 (il più alto fra −35% dal massimo, $1,076.42, e il 65% del capitale di partenza); ora -0.35% dal massimo
- margine (2026-11-29 05:11 UTC): unico su tutte le monete
- posizioni vere contro volute (2026-11-29 05:11 UTC): 53 monete, scarto totale 7.2% del conto; nessuna moneta oltre il 2%
- ultimo errore (2026-11-25 17:36 UTC): `HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Read timed out. (read timeout=15)`

## G1: il demo contro il paper, giorno per giorno
Equity a fine giorno (l'ultimo valore scritto). Dal 6 novembre il demo lavora come un conto ridotto (280 USDT, dall'8 novembre 1.000), senza gli eventi; le fasi di prima sono in /demo_binance/fasi; con i minimi di Binance la differenza con il paper oscilla di più (prova 148). Gli ultimi 14 giorni: i 7 prima sono nelle risposte «stato» di prima e su Firebase.

| giorno | demo | paper G1 | demo meno paper | eventi nel paper | senza le monete che il demo non ha |
|---|---|---|---|---|---|
| 2026-11-16 | +1.37% | +1.49% | -0.12% | +0.00% | -0.31% |
| 2026-11-17 | -0.79% | -0.17% | -0.62% | +0.00% | -0.56% |
| 2026-11-18 | -0.99% | -1.50% | +0.51% | +0.00% | +0.31% |
| 2026-11-19 | -1.11% | -1.13% | +0.02% | +0.00% | +0.24% |
| 2026-11-20 | +1.88% | +1.16% | +0.72% | +0.00% | +0.69% |
| 2026-11-21 | -3.13% | -3.07% | -0.06% | +0.00% | -0.40% |
| 2026-11-22 | -2.09% | -1.33% | -0.76% | +0.00% | -0.10% |
| 2026-11-23 | +1.71% | +0.96% | +0.74% | +0.00% | +0.18% |
| 2026-11-24 | -0.59% | +0.23% | -0.82% | +0.00% | -0.21% |
| 2026-11-25 | -1.39% | -2.07% | +0.68% | +0.00% | +0.07% |
| 2026-11-26 | +2.87% | +3.01% | -0.14% | +0.00% | -0.23% |
| 2026-11-27 | +2.69% | +3.17% | -0.48% | +0.00% | -0.03% |
| 2026-11-28 | +3.65% | +2.47% | +1.18% | +0.00% | +0.20% |
| 2026-11-29 | +0.49% | +0.77% | -0.28% | +0.00% | +0.12% |

- dal 2026-11-09 (21 giorni): demo +7.79%, paper +9.36%; differenza media al giorno -0.071%, oscillazione 0.638%
- demo meno paper senza le monete che il demo non ha (ultima colonna; stima: pesi del paper di oggi, prezzi mark giornalieri di Binance, senza funding): in 14 giorni media al giorno -0.001% (con quelle monete +0.041%), oscillazione 0.329% (con 0.628%); quelle di oggi pesano nel paper G1 il 6.29% lordo del conto (4 monete, elenco nella sezione del demo); senza un peso di oggi, non contate: LITUSDT

Funding e spese veri, in % dell'equity del giorno (funding: + incassato; spese: + pagate; nel paper dal 6 novembre); gli ultimi 14 giorni.

| giorno | funding demo | funding paper | spese demo | spese paper |
|---|---|---|---|---|
| 2026-11-16 | +0.128% | +0.220% | +0.017% | +0.017% |
| 2026-11-17 | +0.140% | +0.139% | +0.009% | +0.008% |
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
| 2026-11-29 | +0.028% | +0.036% | +0.004% | +0.026% |

- sul demo, dal 2026-11-07 (23 giorni): funding incassato +34.53 USDT, commissioni pagate 1.86 USDT

## G1 sul conto vero di Binance (soldi veri; nasce spento, si accende solo con il gesto del proprietario)
- stato: **spento: manca l'interruttore ops/conto_vero_acceso** (2026-11-28 06:33 UTC)
- chiavi del conto vero nell'ambiente del bot (`BINANCE_API_KEY`, `BINANCE_API_SECRET`): **presenti** (solo la presenza: non dice se valgono né quali permessi hanno)

## G1 sul demo: esecuzioni, commissioni e funding letti da Binance (sola lettura)
- richieste a Binance di questa sezione: 35, peso 265 (userTrades 5, income 30, commissionRate 20); peso usato dall'indirizzo nel minuto 270
Dal 2026-11-24 00:00 a 2026-11-29 05:40 UTC; USDT; funding: + incassato; maker = ordine rimasto nel libro (commissione bassa).
- commissione del conto (BTCUSDT): maker 0.0200%, taker 0.0400%
Esecuzioni (`userTrades`) lette per 31 monete su 31

| giorno | valore scambiato | commissione | in % del valore | maker | taker | esecuzioni |
|---|---|---|---|---|---|---|
| 2026-11-24 | 48.68 | 0.0135 | 0.0277% | 74% | 26% | 11 |
| 2026-11-25 | 75.67 | 0.0350 | 0.0462% | 0% | 100% | 16 |
| 2026-11-26 | 22.67 | 0.0098 | 0.0430% | 23% | 77% | 4 |
| 2026-11-27 | 61.95 | 0.0211 | 0.0340% | 53% | 47% | 8 |
| 2026-11-28 | 126.34 | 0.0547 | 0.0433% | 8% | 92% | 7 |
| 2026-11-29 | 168.27 | 0.0440 | 0.0262% | 73% | 27% | 35 |
| 6 giorni | 503.57 | 0.1780 | 0.0354% | 41% | 59% | 81 |
- controllo: commissioni dagli incassi 0.1780 USDT, dalle esecuzioni 0.1780 USDT

Funding (`income`, FUNDING_FEE) per regolamento UTC; monete: pagate alle 16 (o alle 08) sul demo / nel paper G1.

| giorno | totale | 00 | 08 | 16 | altre ore | monete demo/paper |
|---|---|---|---|---|---|---|
| 2026-11-24 | +1.4174 | +0.5758 | +0.3850 | +0.2770 | +0.1796 | 53/59 |
| 2026-11-25 | +1.1032 | +0.2652 | +0.2787 | +0.2331 | +0.3262 | 53/59 |
| 2026-11-26 | +1.1537 | +0.2842 | +0.1818 | +0.3731 | +0.3146 | 52/58 |
| 2026-11-27 | +1.4250 | +0.3193 | +0.3491 | +0.2410 | +0.5156 | 52/58 |
| 2026-11-28 | +0.7519 | +0.1854 | +0.0282 | +0.1947 | +0.3436 | 52/58 |
| 2026-11-29 (in corso) | +0.3034 | +0.1535 | +0.0000 | +0.0000 | +0.1498 | —/57 |

Le 10 monete con il funding più grande nei 5 giorni chiusi (peso nel paper G1 di oggi).

| moneta | 5 giorni | 00 | 08 | 16 | altre ore | peso paper |
|---|---|---|---|---|---|---|
| BULLAUSDT | +1.4361 | +0.3257 | +0.2121 | +0.2003 | +0.6980 | -1.27% |
| ARIAUSDT | +0.7638 | +0.1280 | +0.1256 | +0.1245 | +0.3857 | -2.56% |
| ONEUSDT | +0.5163 | +0.1894 | +0.1643 | +0.1626 | +0.0000 | +1.12% |
| APRUSDT | +0.4938 | +0.0686 | +0.0805 | +0.0875 | +0.2572 | -3.48% |
| GTCUSDT | +0.4704 | +0.1680 | +0.2086 | +0.0938 | +0.0000 | +4.33% |
| BLESSUSDT | +0.2932 | +0.0287 | +0.0616 | +0.0589 | +0.1439 | -1.17% |
| BMTUSDT | +0.2291 | +0.0830 | +0.0716 | +0.0745 | +0.0000 | +2.59% |
| INITUSDT | +0.1900 | +0.0811 | +0.1121 | -0.0033 | +0.0000 | +0.87% |
| JUPUSDT | +0.1776 | +0.0570 | +0.0404 | +0.0803 | +0.0000 | +3.41% |
| 1000BONKUSDT | +0.1737 | +0.0622 | +0.0455 | +0.0660 | +0.0000 | +3.92% |

- monete del paper G1 che il demo non ha avuto (ribilanciamenti del demo): IRYSUSDT mancante sul demo 6 giorni dal 2026-11-24, EVAAUSDT rifiutata 4 giorni dal 2026-11-24, LITUSDT rifiutata 4 giorni dal 2026-11-24, PIEVERSEUSDT rifiutata 4 giorni dal 2026-11-24, UAIUSDT rifiutata 4 giorni dal 2026-11-24, EVAAUSDT mancante sul demo 2 giorni dal 2026-11-28, PIEVERSEUSDT mancante sul demo 2 giorni dal 2026-11-28, UAIUSDT mancante sul demo 2 giorni dal 2026-11-28, LITUSDT mancante sul demo 1 giorni dal 2026-11-28
- il paper G1 di oggi contro il funding del demo, per nome: dopo il regolamento delle 08 UTC (i pesi dei giorni passati del paper non sono su Firebase)

## G1 oggi, moneta per moneta: paper e demo (sola lettura)
Letto il 2026-11-29 05:40 UTC. In % del conto, paper/demo; + comprato, − venduto. Paper G1: `/paper_g1/posizioni` (l'ultimo ribilancio, ai prezzi di allora); demo: `positionRisk`, valore della posizione ai prezzi di adesso sull'equity del conto ridotto (1,072.68 USDT). La differenza mescola esecuzione e movimento dei prezzi dal ribilancio (problema 87): lo scarto di esecuzione allo stesso prezzo è il confronto del bot, nella sezione del demo.
- TRXUSDT +8.43/+8.44 · HYPEUSDT -7.71/-7.62 · AEROUSDT -7.25/-7.15 · RENDERUSDT -6.37/-6.29 · 1000SHIBUSDT +6.28/+6.22 · FARTCOINUSDT -6.08/-5.99
- XMRUSDT -5.81/-5.36 · XLMUSDT +5.67/+5.60 · GRASSUSDT -5.43/-5.31 · BCHUSDT +5.41/+5.40 · XPLUSDT -5.35/-5.30 · ETHFIUSDT -5.30/-5.30
- ASTERUSDT -5.28/-4.83 · MEGAUSDT -5.25/-5.21 · ADAUSDT +5.13/+4.63 · BEATUSDT -4.88/-4.78 · SANDUSDT +4.51/+4.32 · GTCUSDT +4.33/+4.04
- WLDUSDT +4.03/+3.58 · 1000PEPEUSDT +3.94/+3.89 · APTUSDT +3.93/+3.49 · 1000BONKUSDT +3.92/+3.46 · TIAUSDT +3.85/+3.92 · VVVUSDT -3.70/-3.36
- SEIUSDT +3.66/+3.21 · FETUSDT +3.66/+3.49 · QUSDT -3.54/-3.51 · OPUSDT +3.46/+3.52 · APRUSDT -3.48/-3.41 · ERAUSDT +3.28/+3.42
- INJUSDT +3.42/+3.11 · JUPUSDT +3.41/+3.36 · USELESSUSDT -3.41/-3.31 · BEAMXUSDT -3.06/-3.05 · TRUMPUSDT +3.02/+2.54 · ARIAUSDT -2.56/-2.69
- BMTUSDT +2.59/+2.52 · MAGMAUSDT -2.57/-2.22 · LSKUSDT +2.49/+2.43 · ICNTUSDT -2.35/-2.41 · IRYSUSDT +2.14/+0.00 · HOTUSDT +2.06/+1.76
- BIRBUSDT +1.97/+1.83 · WLFIUSDT +1.79/+1.86 · PIEVERSEUSDT -1.81/+0.00 · AINUSDT -1.61/-1.46 · UAIUSDT -1.47/+0.00 · IDOLUSDT -1.22/-1.37
- HUMAUSDT +1.35/+1.01 · BULLAUSDT -1.27/-0.97 · BLESSUSDT -1.17/-0.89 · ONEUSDT +1.12/+1.04 · EVAAUSDT -0.88/+0.00 · INITUSDT +0.87/+0.54
- AGTUSDT -0.72/-0.34 · JCTUSDT -0.49/-0.47 · AKEUSDT +0.26/+0.02
- monete: paper 57, demo 53; esposizione lorda paper 200.0%, demo 185.2%; somma delle differenze 16.1% del conto

## G1: il funding per regolamento, demo contro paper (sola lettura)
Equity di oggi: demo 1,072.68 USDT, paper 11,444.63; + incassato. Paper da `/paper_g1/funding` (dalla fase 2 del 16 novembre 2026), demo dagli incassi di Binance.

| regolamento | demo | paper | demo meno paper | pagamenti demo/paper |
|---|---|---|---|---|
| 2026-11-27 00 | +0.0298% | +0.0206% | +0.0091% | 52/58 |
| 2026-11-27 08 | +0.0325% | +0.0169% | +0.0157% | 52/58 |
| 2026-11-27 16 | +0.0225% | +0.0094% | +0.0131% | 52/58 |
| 2026-11-27 altre | +0.0481% | +0.0396% | +0.0084% | 51/140 |
| 2026-11-28 00 | +0.0173% | +0.0113% | +0.0059% | 52/58 |
| 2026-11-28 08 | +0.0026% | -0.0099% | +0.0125% | 52/58 |
| 2026-11-28 16 | +0.0182% | +0.0241% | -0.0060% | 52/58 |
| 2026-11-28 altre | +0.0320% | +0.0331% | -0.0011% | 54/132 |
| 2026-11-29 00 | +0.0143% | +0.0175% | -0.0031% | 52/58 |
| 2026-11-29 altre | +0.0140% | +0.0184% | -0.0045% | 19/43 |

- regolamento 2026-11-29 00, le monete più grandi in % del conto, demo/paper (— = non fra le 10 più grandi pubblicate dal paper): XMRUSDT -0.0155/— · GTCUSDT +0.0037/— · BULLAUSDT +0.0030/+0.0015 · APRUSDT +0.0027/— · ARIAUSDT +0.0025/— · 1000PEPEUSDT +0.0021/+0.0022 · OPUSDT +0.0009/+0.0017 · BCHUSDT +0.0017/+0.0007 · TRXUSDT +0.0014/+0.0016 · LSKUSDT +0.0016/+0.0010 · WLFIUSDT -0.0003/-0.0016 · ERAUSDT +0.0010/+0.0010 · WLDUSDT +0.0007/+0.0009 · EVAAUSDT +0.0000/+0.0007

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
| pf_ex_top | 3 | 0.2% |
| total_return | 1207 | 91.4% |
| trades | 6 | 0.5% |
| consistency | 17 | 1.3% |
| regime | 22 | 1.7% |
| holdout | 1 | 0.1% |

- quasi-passaggi (un solo criterio, di poco): **1** — sono i semi delle mutazioni del run successivo

**strategie generate** — 34048 valutazioni, 113 passate (0.33%) · 2026-10-13 18:40 UTC

| Criterio che ferma | Casi | Quota |
|---|---|---|
| pf_ex_top | 242 | 0.7% |
| recovery | 2737 | 8.1% |
| total_return | 26463 | 78.0% |
| trades | 936 | 2.8% |
| consistency | 589 | 1.7% |
| regime | 2815 | 8.3% |
| holdout | 153 | 0.5% |

- quasi-passaggi (un solo criterio, di poco): **40** — sono i semi delle mutazioni del run successivo

## Supervisore (taratura automatica)

- ultimo giro: 2026-11-29 05:02 UTC · coppie validate: **278** · GATE 1 pronto: True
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
