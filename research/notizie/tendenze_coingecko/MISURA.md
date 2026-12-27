# Prova 255, la misura: monete che entrano nella lista di tendenza di CoinGecko

Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Script: `research/notizie/tendenza_coingecko_misura.py` (legge gli eventi da `tendenza_coingecko_lettura.py`). Generato il 2026-12-27 04:24 UTC. Seme 0.

**Giudizio: IN CORSO (19 casi con le 72 ore complete: il giudizio comincia da 30).**

* Eventi validi (ora vera dal 18 dicembre 2026): 69; scartati dalla lettura (senza perpetuo, ambigui, esclusi): 22; abbinati 47.
* Ammessi dopo il volume (almeno 5 milioni di USDT nelle 24 ore prima): 30; scartati (volume basso o perpetuo non attivo): 9; in attesa dei file del volume: 8; in attesa del commit: 0.
* Soglia del t (punto 9): 30 casi 2.76, 40 casi 2.57, 50 casi 2.41, 60 casi 2.28 (da 60 in su 2,28). Il verso serve con media netta a 72 ore almeno +1%, direzione giusta almeno 55% e t (il più basso fra t sui casi e t con i giorni insieme) sopra soglia.

## Per orizzonte e per verso (casi ammessi con l'orizzonte completo; netto = segno del verso, meno Bitcoin, meno spese, funding vero)

| ore | verso | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta | serve |
|---|---|---|---|---|---|---|---|---|
| 24 | su | 29 | -2.81% | -1.32 | 7 | -1.32 | 10/29 (+34%) | - |
| 24 | giù | 29 | +2.53% | 1.19 | 7 | 1.20 | 19/29 (+66%) | - |
| 72 (principale) | su | 19 | -5.48% | -2.27 | 5 | -2.51 | 6/19 (+32%) | no |
| 72 (principale) | giù | 19 | +5.20% | 2.16 | 5 | 2.37 | 13/19 (+68%) | no |
| 168 | su | 4 | -8.96% | -2.53 | 1 | n/d | 0/4 (+0%) | - |
| 168 | giù | 4 | +8.68% | 2.45 | 1 | n/d | 4/4 (+100%) | - |

## Solo descrittivo (punto 7), a 72 ore, non entra nel giudizio

| gruppo | verso | casi | media netta | t | direzione giusta |
|---|---|---|---|---|---|
| posizione 1-3 | su | 2 | +0.64% | 0.07 | 1/2 (+50%) |
| posizione 1-3 | giù | 2 | -0.92% | -0.10 | 1/2 (+50%) |
| posizione 4-15 | su | 17 | -6.21% | -2.45 | 5/17 (+29%) |
| posizione 4-15 | giù | 17 | +5.93% | 2.34 | 12/17 (+71%) |
| rango sotto 300 | su | 12 | -2.03% | -1.21 | 4/12 (+33%) |
| rango sotto 300 | giù | 12 | +1.75% | 1.05 | 8/12 (+67%) |
| rango 300 o più | su | 7 | -11.41% | -2.11 | 2/7 (+29%) |
| rango 300 o più | giù | 7 | +11.13% | 2.05 | 5/7 (+71%) |
| salita 24 ore prima oltre +15% | su | 3 | -11.74% | -1.47 | 1/3 (+33%) |
| salita 24 ore prima oltre +15% | giù | 3 | +11.46% | 1.43 | 2/3 (+67%) |
| salita 24 ore prima non oltre +15% | su | 16 | -4.31% | -1.74 | 5/16 (+31%) |
| salita 24 ore prima non oltre +15% | giù | 16 | +4.03% | 1.63 | 11/16 (+69%) |
| con articoli nelle 24 ore prima | su | 6 | -6.98% | -2.33 | 1/6 (+17%) |
| con articoli nelle 24 ore prima | giù | 6 | +6.70% | 2.23 | 5/6 (+83%) |
| senza articoli nelle 24 ore prima | su | 13 | -4.80% | -1.45 | 5/13 (+38%) |
| senza articoli nelle 24 ore prima | giù | 13 | +4.52% | 1.37 | 8/13 (+62%) |

Non calcolati in questa versione: la quota degli eventi nel lato venduto di G1 quel giorno (serve leggere `ops/results`) e la correlazione fra i casi dello stesso giorno (il t con i giorni insieme la tiene già in conto).

## Ogni caso

| ora vera | sigla | perpetuo | pos. | rango | volume 24 h (USDT) | ingresso | 24 ore su | 72 ore su | 72 ore giù | 168 ore su | nota |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-18 00:23 | EIGEN | EIGENUSDT | 10 | 272 | 23.4 mln | 12-18 02:00 | -0.05% | +3.64% | -3.92% | -12.78% | funding stimato |
| 12-18 04:23 | AXL | AXLUSDT | 11 | 481 | 1.5 mln | 12-18 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-18 06:18 | AKT | AKTUSDT | 10 | 209 | 2.8 mln | 12-18 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-18 08:25 | EGLD | EGLDUSDT | 2 | 270 | 166.8 mln | 12-18 10:00 | +2.31% | +9.79% | -10.07% | -0.58% | funding stimato |
| 12-18 12:23 | FIL | FILUSDT | 14 | 104 | 128.5 mln | 12-18 14:00 | +2.88% | +0.52% | -0.80% | -5.99% | funding stimato |
| 12-18 20:23 | GALA | GALAUSDT | 2 | 349 | 36.8 mln | 12-18 22:00 | -4.54% | -8.50% | +8.22% | -16.49% | funding stimato |
| 12-19 04:23 | BLESS | BLESSUSDT | 10 | 769 | 254.1 mln | 12-19 06:00 | -0.54% | +3.23% | -3.51% | n/c | funding stimato |
| 12-19 04:23 | PHA | PHAUSDT | 14 | 679 | 1.7 mln | 12-19 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 06:17 | LUNC | 1000LUNCUSDT | 15 | 141 | 2.2 mln | 12-19 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 08:22 | SHIB | 1000SHIBUSDT | 13 | 42 | 20.1 mln | 12-19 10:00 | -1.80% | -2.54% | +2.26% | n/c | funding stimato |
| 12-19 12:24 | MMT | MMTUSDT | 12 | 445 | 368.8 mln | 12-19 14:00 | -31.89% | -26.43% | +26.15% | n/c | funding stimato |
| 12-19 16:23 | RAY | RAYUSDT | 13 | 114 | 0.0 mln | 12-19 18:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 16:23 | MORPHO | MORPHOUSDT | 14 | 58 | 19.2 mln | 12-19 18:00 | +1.71% | -9.88% | +9.60% | n/c | funding stimato |
| 12-20 00:22 | USELESS | USELESSUSDT | 9 | 210 | 74.3 mln | 12-20 02:00 | +12.96% | -3.33% | +3.05% | n/c | funding stimato |
| 12-20 00:22 | JELLYJELLY | JELLYJELLYUSDT | 12 | 607 | 114.1 mln | 12-20 02:00 | -0.19% | +1.02% | -1.30% | n/c | funding stimato |
| 12-20 04:23 | ATOM | ATOMUSDT | 8 | 91 | 7.2 mln | 12-20 06:00 | -2.66% | -0.69% | +0.41% | n/c | funding stimato |
| 12-20 04:23 | VET | VETUSDT | 11 | 101 | 27.0 mln | 12-20 06:00 | +3.25% | -11.23% | +10.95% | n/c | funding stimato |
| 12-20 06:17 | AKE | AKEUSDT | 13 | 929 | 19.6 mln | 12-20 08:00 | -26.69% | -32.10% | +31.82% | n/c | funding stimato |
| 12-21 12:22 | HOME | HOMEUSDT | 5 | 565 | 142.4 mln | 12-21 14:00 | -15.81% | +1.10% | -1.38% | n/c | funding stimato |
| 12-21 12:22 | S | SUSDT | 12 | 214 | 2.2 mln | 12-21 14:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-21 16:22 | APT | APTUSDT | 13 | 117 | 16.7 mln | 12-21 18:00 | -4.02% | -6.39% | +6.11% | n/c | funding stimato |
| 12-22 00:23 | BTT | BTTUSDT | 3 | 104 | n/d | 12-22 02:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-22 00:23 | TAC | TACUSDT | 13 | 604 | 34.0 mln | 12-22 02:00 | -20.69% | -18.20% | +17.92% | n/c | funding stimato |
| 12-22 04:23 | HBAR | HBARUSDT | 7 | 38 | 15.3 mln | 12-22 06:00 | -3.32% | -2.58% | +2.30% | n/c | funding stimato |
| 12-22 04:23 | XVG | XVGUSDT | 14 | 631 | 1.3 mln | 12-22 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-22 06:16 | RENDER | RENDERUSDT | 11 | 88 | 5.9 mln | 12-22 08:00 | -3.44% | -3.87% | +3.59% | n/c | funding stimato |
| 12-22 06:16 | OP | OPUSDT | 14 | 180 | 21.2 mln | 12-22 08:00 | +0.56% | +2.22% | -2.50% | n/c | funding stimato |
| 12-23 00:22 | JTO | JTOUSDT | 9 | 264 | 7.1 mln | 12-23 02:00 | +7.89% | n/c | n/c | n/c | funding stimato |
| 12-23 04:27 | POL | POLUSDT | 15 | 86 | 11.5 mln | 12-23 06:00 | -0.30% | n/c | n/c | n/c | funding stimato |
| 12-23 08:23 | DIA | DIAUSDT | 1 | 490 | 82.5 mln | 12-23 10:00 | +29.78% | n/c | n/c | n/c | funding stimato |
| 12-23 08:23 | SKY | SKYUSDT | 8 | 62 | 10.8 mln | 12-23 10:00 | -0.43% | n/c | n/c | n/c | funding stimato |
| 12-24 00:23 | TRUMP | TRUMPUSDT | 1 | 121 | 51.7 mln | 12-24 02:00 | -4.80% | n/c | n/c | n/c | funding stimato |
| 12-24 04:22 | TOSHI | TOSHIUSDT | 1 | 499 | 24.3 mln | 12-24 06:00 | -8.19% | n/c | n/c | n/c | funding stimato |
| 12-24 04:22 | RUNE | RUNEUSDT | 15 | 171 | 1.8 mln | 12-24 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-24 06:16 | SOMI | SOMIUSDT | 13 | 556 | 6.7 mln | 12-24 08:00 | +2.95% | n/c | n/c | n/c | funding stimato |
| 12-24 12:23 | ZIL | ZILUSDT | 1 | 627 | 83.3 mln | 12-24 14:00 | -13.01% | n/c | n/c | n/c | funding stimato |
| 12-24 20:22 | XPL | XPLUSDT | 9 | 186 | 13.8 mln | 12-24 22:00 | -2.96% | n/c | n/c | n/c | funding stimato |
| 12-24 20:22 | BIRB | BIRBUSDT | 14 | 534 | 130.0 mln | 12-24 22:00 | -0.40% | n/c | n/c | n/c | funding stimato |
| 12-25 04:22 | ZK | ZKUSDT | 7 | 290 | 4.1 mln | 12-25 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-25 16:23 | CATI | CATIUSDT | 6 | 428 | 172.4 mln | 12-25 18:00 | n/c | n/c | n/c | n/c |  |
| 12-26 04:23 | SUSHI | SUSHIUSDT | 12 | 440 | n/d | 12-26 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-26 04:23 | AZTEC | AZTECUSDT | 15 | 480 | n/d | 12-26 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-26 06:16 | MOVE | MOVEUSDT | 1 | 603 | n/d | 12-26 08:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-26 12:23 | ID | IDUSDT | 7 | 453 | n/d | 12-26 14:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-26 12:23 | LDO | LDOUSDT | 12 | 153 | n/d | 12-26 14:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-26 20:23 | SHIB | 1000SHIBUSDT | 14 | 41 | n/d | 12-26 22:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-27 00:23 | PNUT | PNUTUSDT | 13 | 908 | n/d | 12-27 02:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |

## Come ho letto le regole (scelte da controllare)

* Eventi, ora vera e abbinamento: gli stessi di `tendenza_coingecko_lettura.py` (vedi `LETTURA.md`).
* Volume: somma del volume in USDT (campo «quote asset volume») delle 24 candele a un'ora complete che finiscono all'ora piena dell'evento. «Perpetuo attivo alla data»: i file delle candele esistono per quelle 24 ore; se mancano perché il giorno non è ancora uscito l'evento resta «in attesa», se mancano perché il perpetuo non c'era è scartato.
* Ingresso: apertura della prima ora intera strettamente dopo l'ora vera, più un'ora; uscita 24, 72, 168 ore dopo l'ingresso (apertura della candela del mark).
* Rendimento: mark della moneta meno mark di Bitcoin; verso giù = segno girato. Spese 0,14% (0,12% per BTC, ETH, SOL) una volta, come nei fatti gravi.
* Funding: la mossa è «moneta contro Bitcoin», quindi il funding si prende su tutte e due le gambe: per «su» si paga il funding della moneta e si incassa quello di Bitcoin (somma dei tassi dei settlement fra ingresso, incluso, e uscita, escluso); per «giù» il contrario. Il json tiene anche il netto senza la gamba Bitcoin. Il funding si prende dal file mensile di data.binance.vision, e per il mese in corso dal registro del funding di Binance se raggiungibile; dove manca (mese in corso) si usa la stima dal premio orario del paper del programma 6 (`premio_ore` e `funding_da_premio`, importate senza cambiarle), e quei casi sono segnati «funding stimato» (colonna «nota» e campo `funding_stimato` del json): quando esce il file del mese si rilancia e il numero diventa vero. Se manca anche il premio, l'orizzonte resta incompleto.
* Direzione giusta: rendimento lordo (con segno, meno Bitcoin, senza spese e senza funding) maggiore di zero.
* Il giudizio considera solo i casi con le 72 ore complete (e funding disponibile); la soglia del t usa n = i casi del verso; 150 casi: il conteggio per il verdetto «non serve» usa il verso con più casi.
* Articoli (punto 7): quelli dell'archivio con ora «visto» nelle 24 ore prima dell'ora vera, con la regola di `raccolta.citatore`.
