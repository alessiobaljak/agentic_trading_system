# Prova 255, la misura: monete che entrano nella lista di tendenza di CoinGecko

Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Script: `research/notizie/tendenza_coingecko_misura.py` (legge gli eventi da `tendenza_coingecko_lettura.py`). Generato il 2027-01-01 04:28 UTC. Seme 0.

**Giudizio: IN CORSO (30 casi o più, nessun verso serve ancora; prima di 150 non si dice «non serve»).**

* Eventi validi (ora vera dal 18 dicembre 2026): 101; scartati dalla lettura (senza perpetuo, ambigui, esclusi): 34; abbinati 67.
* Ammessi dopo il volume (almeno 5 milioni di USDT nelle 24 ore prima): 43; scartati (volume basso o perpetuo non attivo): 17; in attesa dei file del volume: 7; in attesa del commit: 0.
* Soglia del t (punto 9): 30 casi 2.76, 40 casi 2.57, 50 casi 2.41, 60 casi 2.28 (da 60 in su 2,28). Il verso serve con media netta a 72 ore almeno +1%, direzione giusta almeno 55% e t (il più basso fra t sui casi e t con i giorni insieme) sopra soglia.

## Per orizzonte e per verso (casi ammessi con l'orizzonte completo; netto = segno del verso, meno Bitcoin, meno spese, funding vero)

| ore | verso | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta | serve |
|---|---|---|---|---|---|---|---|---|
| 24 | su | 41 | +0.39% | 0.15 | 12 | -0.03 | 17/41 (+41%) | - |
| 24 | giù | 41 | -0.67% | -0.26 | 12 | -0.04 | 24/41 (+59%) | - |
| 72 (principale) | su | 36 | +25.70% | 0.83 | 10 | 0.90 | 11/36 (+31%) | no |
| 72 (principale) | giù | 36 | -25.98% | -0.84 | 10 | -0.90 | 25/36 (+69%) | no |
| 168 | su | 23 | -5.65% | -1.59 | 6 | -0.63 | 3/23 (+13%) | - |
| 168 | giù | 23 | +5.37% | 1.51 | 6 | 0.58 | 20/23 (+87%) | - |

## Solo descrittivo (punto 7), a 72 ore, non entra nel giudizio

| gruppo | verso | casi | media netta | t | direzione giusta |
|---|---|---|---|---|---|
| posizione 1-3 | su | 7 | -4.38% | -1.23 | 1/7 (+14%) |
| posizione 1-3 | giù | 7 | +4.10% | 1.16 | 6/7 (+86%) |
| posizione 4-15 | su | 29 | +32.97% | 0.86 | 10/29 (+34%) |
| posizione 4-15 | giù | 29 | -33.25% | -0.87 | 19/29 (+66%) |
| rango sotto 300 | su | 20 | -1.61% | -1.18 | 7/20 (+35%) |
| rango sotto 300 | giù | 20 | +1.33% | 0.98 | 13/20 (+65%) |
| rango 300 o più | su | 16 | +59.84% | 0.86 | 4/16 (+25%) |
| rango 300 o più | giù | 16 | -60.12% | -0.86 | 12/16 (+75%) |
| salita 24 ore prima oltre +15% | su | 10 | +100.74% | 0.90 | 2/10 (+20%) |
| salita 24 ore prima oltre +15% | giù | 10 | -101.02% | -0.91 | 8/10 (+80%) |
| salita 24 ore prima non oltre +15% | su | 26 | -3.15% | -1.85 | 9/26 (+35%) |
| salita 24 ore prima non oltre +15% | giù | 26 | +2.87% | 1.69 | 17/26 (+65%) |
| con articoli nelle 24 ore prima | su | 10 | -4.04% | -1.76 | 2/10 (+20%) |
| con articoli nelle 24 ore prima | giù | 10 | +3.76% | 1.64 | 8/10 (+80%) |
| senza articoli nelle 24 ore prima | su | 26 | +37.14% | 0.87 | 9/26 (+35%) |
| senza articoli nelle 24 ore prima | giù | 26 | -37.42% | -0.88 | 17/26 (+65%) |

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
| 12-19 04:23 | BLESS | BLESSUSDT | 10 | 769 | 254.1 mln | 12-19 06:00 | -0.54% | +3.23% | -3.51% | -3.48% | funding stimato |
| 12-19 04:23 | PHA | PHAUSDT | 14 | 679 | 1.7 mln | 12-19 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 06:17 | LUNC | 1000LUNCUSDT | 15 | 141 | 2.2 mln | 12-19 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 08:22 | SHIB | 1000SHIBUSDT | 13 | 42 | 20.1 mln | 12-19 10:00 | -1.80% | -2.54% | +2.26% | -9.27% | funding stimato |
| 12-19 12:24 | MMT | MMTUSDT | 12 | 445 | 368.8 mln | 12-19 14:00 | -31.89% | -26.43% | +26.15% | -28.34% | funding stimato |
| 12-19 16:23 | RAY | RAYUSDT | 13 | 114 | 0.0 mln | 12-19 18:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 16:23 | MORPHO | MORPHOUSDT | 14 | 58 | 19.2 mln | 12-19 18:00 | +1.71% | -9.88% | +9.60% | -13.85% | funding stimato |
| 12-20 00:22 | USELESS | USELESSUSDT | 9 | 210 | 74.3 mln | 12-20 02:00 | +12.96% | -3.33% | +3.05% | +4.35% | funding stimato |
| 12-20 00:22 | JELLYJELLY | JELLYJELLYUSDT | 12 | 607 | 114.1 mln | 12-20 02:00 | -0.19% | +1.02% | -1.30% | -5.79% | funding stimato |
| 12-20 04:23 | ATOM | ATOMUSDT | 8 | 91 | 7.2 mln | 12-20 06:00 | -2.66% | -0.69% | +0.41% | -9.01% | funding stimato |
| 12-20 04:23 | VET | VETUSDT | 11 | 101 | 27.0 mln | 12-20 06:00 | +3.25% | -11.23% | +10.95% | -15.26% | funding stimato |
| 12-20 06:17 | AKE | AKEUSDT | 13 | 929 | 19.6 mln | 12-20 08:00 | -26.69% | -32.10% | +31.82% | -34.30% | funding stimato |
| 12-21 12:22 | HOME | HOMEUSDT | 5 | 565 | 142.4 mln | 12-21 14:00 | -15.81% | +1.10% | -1.38% | +52.71% | funding stimato |
| 12-21 12:22 | S | SUSDT | 12 | 214 | 2.2 mln | 12-21 14:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-21 16:22 | APT | APTUSDT | 13 | 117 | 16.7 mln | 12-21 18:00 | -4.02% | -6.39% | +6.11% | -14.36% | funding stimato |
| 12-22 00:23 | BTT | BTTUSDT | 3 | 104 | n/d | 12-22 02:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-22 00:23 | TAC | TACUSDT | 13 | 604 | 34.0 mln | 12-22 02:00 | -20.69% | -18.20% | +17.92% | -22.34% | funding stimato |
| 12-22 04:23 | HBAR | HBARUSDT | 7 | 38 | 15.3 mln | 12-22 06:00 | -3.32% | -2.58% | +2.30% | -5.45% | funding stimato |
| 12-22 04:23 | XVG | XVGUSDT | 14 | 631 | 1.3 mln | 12-22 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-22 06:16 | RENDER | RENDERUSDT | 11 | 88 | 5.9 mln | 12-22 08:00 | -3.44% | -3.87% | +3.59% | -7.44% | funding stimato |
| 12-22 06:16 | OP | OPUSDT | 14 | 180 | 21.2 mln | 12-22 08:00 | +0.56% | +2.22% | -2.50% | -3.02% | funding stimato |
| 12-23 00:22 | JTO | JTOUSDT | 9 | 264 | 7.1 mln | 12-23 02:00 | +7.89% | +12.64% | -12.92% | +14.49% | funding stimato |
| 12-23 04:27 | POL | POLUSDT | 15 | 86 | 11.5 mln | 12-23 06:00 | -0.30% | -2.93% | +2.65% | -4.88% | funding stimato |
| 12-23 08:23 | DIA | DIAUSDT | 1 | 490 | 82.5 mln | 12-23 10:00 | +29.78% | +6.59% | -6.87% | +13.03% | funding stimato |
| 12-23 08:23 | SKY | SKYUSDT | 8 | 62 | 10.8 mln | 12-23 10:00 | -0.43% | -5.23% | +4.95% | -1.84% | funding stimato |
| 12-24 00:23 | TRUMP | TRUMPUSDT | 1 | 121 | 51.7 mln | 12-24 02:00 | -4.80% | -6.12% | +5.84% | n/c | funding stimato |
| 12-24 04:22 | TOSHI | TOSHIUSDT | 1 | 499 | 24.3 mln | 12-24 06:00 | -8.19% | -6.93% | +6.65% | n/c | funding stimato |
| 12-24 04:22 | RUNE | RUNEUSDT | 15 | 171 | 1.8 mln | 12-24 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-24 06:16 | SOMI | SOMIUSDT | 13 | 556 | 6.7 mln | 12-24 08:00 | +2.95% | +1.72% | -2.00% | n/c | funding stimato |
| 12-24 12:23 | ZIL | ZILUSDT | 1 | 627 | 83.3 mln | 12-24 14:00 | -13.01% | -17.27% | +16.99% | n/c | funding stimato |
| 12-24 20:22 | XPL | XPLUSDT | 9 | 186 | 13.8 mln | 12-24 22:00 | -2.96% | -9.27% | +8.99% | n/c | funding stimato |
| 12-24 20:22 | BIRB | BIRBUSDT | 14 | 534 | 130.0 mln | 12-24 22:00 | -0.40% | -14.83% | +14.55% | n/c | funding stimato |
| 12-25 04:22 | ZK | ZKUSDT | 7 | 290 | 4.1 mln | 12-25 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-25 16:23 | CATI | CATIUSDT | 6 | 428 | 172.4 mln | 12-25 18:00 | -23.00% | -16.84% | +16.56% | n/c | funding stimato |
| 12-26 04:23 | SUSHI | SUSHIUSDT | 12 | 440 | 1.4 mln | 12-26 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-26 04:23 | AZTEC | AZTECUSDT | 15 | 480 | 1.0 mln | 12-26 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-26 06:16 | MOVE | MOVEUSDT | 1 | 603 | 99.3 mln | 12-26 08:00 | -2.54% | -8.21% | +7.93% | n/c | funding stimato |
| 12-26 12:23 | ID | IDUSDT | 7 | 453 | 24.9 mln | 12-26 14:00 | -2.93% | -10.12% | +9.84% | n/c | funding stimato |
| 12-26 12:23 | LDO | LDOUSDT | 12 | 153 | 5.5 mln | 12-26 14:00 | +0.11% | +2.96% | -3.24% | n/c | funding stimato |
| 12-26 20:23 | SHIB | 1000SHIBUSDT | 14 | 41 | 15.8 mln | 12-26 22:00 | -1.13% | -1.51% | +1.23% | n/c | funding stimato |
| 12-27 00:23 | PNUT | PNUTUSDT | 13 | 908 | 0.0 mln | 12-27 02:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-27 06:16 | MAGMA | MAGMAUSDT | 4 | 302 | 104.9 mln | 12-27 08:00 | +54.53% | +1103.25% | -1103.53% | n/c | funding stimato |
| 12-27 12:23 | PIEVERSE | PIEVERSEUSDT | 14 | 56 | 77.9 mln | 12-27 14:00 | +0.65% | +1.64% | -1.92% | n/c | funding stimato |
| 12-27 20:23 | AR | ARUSDT | 14 | 179 | 3.9 mln | 12-27 22:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-28 00:26 | DOT | DOTUSDT | 9 | 67 | 19.9 mln | 12-28 02:00 | -2.59% | n/c | n/c | n/c | funding stimato |
| 12-28 00:26 | ICP | ICPUSDT | 15 | 69 | 13.7 mln | 12-28 02:00 | +0.67% | n/c | n/c | n/c | funding stimato |
| 12-28 08:23 | ICNT | ICNTUSDT | 11 | 314 | 54.2 mln | 12-28 10:00 | +60.41% | n/c | n/c | n/c | funding stimato |
| 12-28 12:24 | GRASS | GRASSUSDT | 13 | 136 | 5.3 mln | 12-28 14:00 | +13.18% | n/c | n/c | n/c | funding stimato |
| 12-29 06:17 | PHA | PHAUSDT | 11 | 627 | 1.7 mln | 12-29 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-29 08:23 | CAKE | CAKEUSDT | 7 | 98 | 3.7 mln | 12-29 10:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-29 12:24 | MMT | MMTUSDT | 12 | 515 | 19.8 mln | 12-29 14:00 | +0.12% | n/c | n/c | n/c | funding stimato |
| 12-29 16:23 | AKT | AKTUSDT | 15 | 218 | 1.2 mln | 12-29 18:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-29 20:24 | XTZ | XTZUSDT | 2 | 144 | 1.0 mln | 12-29 22:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-30 12:23 | RED | REDUSDT | 4 | 239 | 187.2 mln | 12-30 14:00 | n/c | n/c | n/c | n/c |  |
| 12-30 20:24 | ENJ | ENJUSDT | 10 | 403 | 20.0 mln | 12-30 22:00 | n/c | n/c | n/c | n/c |  |
| 12-31 04:24 | ACU | ACUUSDT | 11 | 344 | n/d | 12-31 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-31 06:18 | POPCAT | POPCATUSDT | 5 | 571 | n/d | 12-31 08:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-31 08:23 | MINA | MINAUSDT | 11 | 319 | n/d | 12-31 10:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-31 12:23 | DASH | DASHUSDT | 15 | 100 | n/d | 12-31 14:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-31 20:24 | XLM | XLMUSDT | 14 | 22 | n/d | 12-31 22:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 01-01 04:24 | LUNC | 1000LUNCUSDT | 8 | 150 | n/d | 01-01 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |

## Come ho letto le regole (scelte da controllare)

* Eventi, ora vera e abbinamento: gli stessi di `tendenza_coingecko_lettura.py` (vedi `LETTURA.md`).
* Volume: somma del volume in USDT (campo «quote asset volume») delle 24 candele a un'ora complete che finiscono all'ora piena dell'evento. «Perpetuo attivo alla data»: i file delle candele esistono per quelle 24 ore; se mancano perché il giorno non è ancora uscito l'evento resta «in attesa», se mancano perché il perpetuo non c'era è scartato.
* Ingresso: apertura della prima ora intera strettamente dopo l'ora vera, più un'ora; uscita 24, 72, 168 ore dopo l'ingresso (apertura della candela del mark).
* Rendimento: mark della moneta meno mark di Bitcoin; verso giù = segno girato. Spese 0,14% (0,12% per BTC, ETH, SOL) una volta, come nei fatti gravi.
* Funding: la mossa è «moneta contro Bitcoin», quindi il funding si prende su tutte e due le gambe: per «su» si paga il funding della moneta e si incassa quello di Bitcoin (somma dei tassi dei settlement fra ingresso, incluso, e uscita, escluso); per «giù» il contrario. Il json tiene anche il netto senza la gamba Bitcoin. Il funding si prende dal file mensile di data.binance.vision, e per il mese in corso dal registro del funding di Binance se raggiungibile; dove manca (mese in corso) si usa la stima dal premio orario del paper del programma 6 (`premio_ore` e `funding_da_premio`, importate senza cambiarle), e quei casi sono segnati «funding stimato» (colonna «nota» e campo `funding_stimato` del json): quando esce il file del mese si rilancia e il numero diventa vero. Se manca anche il premio, l'orizzonte resta incompleto.
* Direzione giusta: rendimento lordo (con segno, meno Bitcoin, senza spese e senza funding) maggiore di zero.
* Il giudizio considera solo i casi con le 72 ore complete (e funding disponibile); la soglia del t usa n = i casi del verso; 150 casi: il conteggio per il verdetto «non serve» usa il verso con più casi.
* Articoli (punto 7): quelli dell'archivio con ora «visto» nelle 24 ore prima dell'ora vera, con la regola di `raccolta.citatore`.
