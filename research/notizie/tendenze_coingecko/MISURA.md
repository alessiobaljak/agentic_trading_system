# Prova 255, la misura: monete che entrano nella lista di tendenza di CoinGecko

Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Script: `research/notizie/tendenza_coingecko_misura.py` (legge gli eventi da `tendenza_coingecko_lettura.py`). Generato il 2027-01-02 04:31 UTC. Seme 0.

**Giudizio: IN CORSO (30 casi o più, nessun verso serve ancora; prima di 150 non si dice «non serve»).**

* Eventi validi (ora vera dal 18 dicembre 2026): 108; scartati dalla lettura (senza perpetuo, ambigui, esclusi): 37; abbinati 71.
* Ammessi dopo il volume (almeno 5 milioni di USDT nelle 24 ore prima): 48; scartati (volume basso o perpetuo non attivo): 17; in attesa dei file del volume: 6; in attesa del commit: 0.
* Soglia del t (punto 9): 30 casi 2.76, 40 casi 2.57, 50 casi 2.41, 60 casi 2.28 (da 60 in su 2,28). Il verso serve con media netta a 72 ore almeno +1%, direzione giusta almeno 55% e t (il più basso fra t sui casi e t con i giorni insieme) sopra soglia.

## Per orizzonte e per verso (casi ammessi con l'orizzonte completo; netto = segno del verso, meno Bitcoin, meno spese, funding vero)

| ore | verso | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta | serve |
|---|---|---|---|---|---|---|---|---|
| 24 | su | 43 | -0.58% | -0.23 | 13 | -0.42 | 17/43 (+40%) | - |
| 24 | giù | 43 | +0.30% | 0.12 | 13 | 0.35 | 26/43 (+60%) | - |
| 72 (principale) | su | 40 | +23.48% | 0.85 | 11 | 0.90 | 12/40 (+30%) | no |
| 72 (principale) | giù | 40 | -23.76% | -0.86 | 11 | -0.91 | 28/40 (+70%) | no |
| 168 | su | 29 | -6.23% | -2.10 | 7 | -0.89 | 4/29 (+14%) | - |
| 168 | giù | 29 | +5.95% | 2.00 | 7 | 0.83 | 25/29 (+86%) | - |

## Solo descrittivo (punto 7), a 72 ore, non entra nel giudizio

| gruppo | verso | casi | media netta | t | direzione giusta |
|---|---|---|---|---|---|
| posizione 1-3 | su | 7 | -4.86% | -1.27 | 1/7 (+14%) |
| posizione 1-3 | giù | 7 | +4.58% | 1.20 | 6/7 (+86%) |
| posizione 4-15 | su | 33 | +29.50% | 0.88 | 11/33 (+33%) |
| posizione 4-15 | giù | 33 | -29.78% | -0.89 | 22/33 (+67%) |
| rango sotto 300 | su | 23 | -0.83% | -0.60 | 8/23 (+35%) |
| rango sotto 300 | giù | 23 | +0.55% | 0.40 | 15/23 (+65%) |
| rango 300 o più | su | 17 | +56.38% | 0.86 | 4/17 (+24%) |
| rango 300 o più | giù | 17 | -56.66% | -0.87 | 13/17 (+76%) |
| salita 24 ore prima oltre +15% | su | 10 | +100.46% | 0.90 | 2/10 (+20%) |
| salita 24 ore prima oltre +15% | giù | 10 | -100.74% | -0.90 | 8/10 (+80%) |
| salita 24 ore prima non oltre +15% | su | 30 | -2.18% | -1.34 | 10/30 (+33%) |
| salita 24 ore prima non oltre +15% | giù | 30 | +1.90% | 1.17 | 20/30 (+67%) |
| con articoli nelle 24 ore prima | su | 10 | -3.87% | -1.62 | 2/10 (+20%) |
| con articoli nelle 24 ore prima | giù | 10 | +3.59% | 1.50 | 8/10 (+80%) |
| senza articoli nelle 24 ore prima | su | 30 | +32.60% | 0.88 | 10/30 (+33%) |
| senza articoli nelle 24 ore prima | giù | 30 | -32.88% | -0.89 | 20/30 (+67%) |

Non calcolati in questa versione: la quota degli eventi nel lato venduto di G1 quel giorno (serve leggere `ops/results`) e la correlazione fra i casi dello stesso giorno (il t con i giorni insieme la tiene già in conto).

## Ogni caso

| ora vera | sigla | perpetuo | pos. | rango | volume 24 h (USDT) | ingresso | 24 ore su | 72 ore su | 72 ore giù | 168 ore su | nota |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-18 00:23 | EIGEN | EIGENUSDT | 10 | 272 | 23.4 mln | 12-18 02:00 | -0.05% | +3.56% | -3.84% | -12.88% |  |
| 12-18 04:23 | AXL | AXLUSDT | 11 | 481 | 1.5 mln | 12-18 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-18 06:18 | AKT | AKTUSDT | 10 | 209 | 2.8 mln | 12-18 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-18 08:25 | EGLD | EGLDUSDT | 2 | 270 | 166.8 mln | 12-18 10:00 | +1.78% | +9.35% | -9.63% | -1.15% |  |
| 12-18 12:23 | FIL | FILUSDT | 14 | 104 | 128.5 mln | 12-18 14:00 | +2.90% | +0.53% | -0.81% | -6.04% |  |
| 12-18 20:23 | GALA | GALAUSDT | 2 | 349 | 36.8 mln | 12-18 22:00 | -4.49% | -8.39% | +8.11% | -16.50% |  |
| 12-19 04:23 | BLESS | BLESSUSDT | 10 | 769 | 254.1 mln | 12-19 06:00 | -0.53% | +3.25% | -3.53% | -3.45% |  |
| 12-19 04:23 | PHA | PHAUSDT | 14 | 679 | 1.7 mln | 12-19 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 06:17 | LUNC | 1000LUNCUSDT | 15 | 141 | 2.2 mln | 12-19 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 08:22 | SHIB | 1000SHIBUSDT | 13 | 42 | 20.1 mln | 12-19 10:00 | -1.79% | -2.59% | +2.31% | -9.32% |  |
| 12-19 12:24 | MMT | MMTUSDT | 12 | 445 | 368.8 mln | 12-19 14:00 | -31.57% | -26.17% | +25.89% | -28.09% |  |
| 12-19 16:23 | RAY | RAYUSDT | 13 | 114 | 0.0 mln | 12-19 18:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-19 16:23 | MORPHO | MORPHOUSDT | 14 | 58 | 19.2 mln | 12-19 18:00 | +1.71% | -9.89% | +9.61% | -13.84% |  |
| 12-20 00:22 | USELESS | USELESSUSDT | 9 | 210 | 74.3 mln | 12-20 02:00 | +12.97% | -3.32% | +3.04% | +4.39% |  |
| 12-20 00:22 | JELLYJELLY | JELLYJELLYUSDT | 12 | 607 | 114.1 mln | 12-20 02:00 | +0.05% | +1.37% | -1.65% | -5.45% |  |
| 12-20 04:23 | ATOM | ATOMUSDT | 8 | 91 | 7.2 mln | 12-20 06:00 | -2.68% | -0.75% | +0.47% | -9.09% |  |
| 12-20 04:23 | VET | VETUSDT | 11 | 101 | 27.0 mln | 12-20 06:00 | +3.18% | -11.33% | +11.05% | -15.44% |  |
| 12-20 06:17 | AKE | AKEUSDT | 13 | 929 | 19.6 mln | 12-20 08:00 | -26.69% | -32.11% | +31.83% | -34.25% |  |
| 12-21 12:22 | HOME | HOMEUSDT | 5 | 565 | 142.4 mln | 12-21 14:00 | -15.67% | +1.27% | -1.55% | +52.95% |  |
| 12-21 12:22 | S | SUSDT | 12 | 214 | 2.2 mln | 12-21 14:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-21 16:22 | APT | APTUSDT | 13 | 117 | 16.7 mln | 12-21 18:00 | -4.03% | -6.47% | +6.19% | -14.51% |  |
| 12-22 00:23 | BTT | BTTUSDT | 3 | 104 | n/d | 12-22 02:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-22 00:23 | TAC | TACUSDT | 13 | 604 | 34.0 mln | 12-22 02:00 | -20.71% | -18.25% | +17.97% | -22.27% |  |
| 12-22 04:23 | HBAR | HBARUSDT | 7 | 38 | 15.3 mln | 12-22 06:00 | -3.31% | -2.57% | +2.29% | -5.42% |  |
| 12-22 04:23 | XVG | XVGUSDT | 14 | 631 | 1.3 mln | 12-22 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-22 06:16 | RENDER | RENDERUSDT | 11 | 88 | 5.9 mln | 12-22 08:00 | -3.41% | -3.85% | +3.57% | -7.40% |  |
| 12-22 06:16 | OP | OPUSDT | 14 | 180 | 21.2 mln | 12-22 08:00 | +0.54% | +2.18% | -2.46% | -3.04% |  |
| 12-23 00:22 | JTO | JTOUSDT | 9 | 264 | 7.1 mln | 12-23 02:00 | +7.89% | +12.65% | -12.93% | +14.51% |  |
| 12-23 04:27 | POL | POLUSDT | 15 | 86 | 11.5 mln | 12-23 06:00 | -0.31% | -2.94% | +2.66% | -4.87% |  |
| 12-23 08:23 | DIA | DIAUSDT | 1 | 490 | 82.5 mln | 12-23 10:00 | +31.44% | +8.48% | -8.76% | +14.59% |  |
| 12-23 08:23 | SKY | SKYUSDT | 8 | 62 | 10.8 mln | 12-23 10:00 | -0.43% | -5.23% | +4.95% | -1.82% |  |
| 12-24 00:23 | TRUMP | TRUMPUSDT | 1 | 121 | 51.7 mln | 12-24 02:00 | -4.78% | -6.11% | +5.83% | -5.30% |  |
| 12-24 04:22 | TOSHI | TOSHIUSDT | 1 | 499 | 24.3 mln | 12-24 06:00 | -8.37% | -7.85% | +7.57% | -5.94% |  |
| 12-24 04:22 | RUNE | RUNEUSDT | 15 | 171 | 1.8 mln | 12-24 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-24 06:16 | SOMI | SOMIUSDT | 13 | 556 | 6.7 mln | 12-24 08:00 | +2.95% | +1.72% | -2.00% | +9.75% |  |
| 12-24 12:23 | ZIL | ZILUSDT | 1 | 627 | 83.3 mln | 12-24 14:00 | -13.09% | -17.29% | +17.01% | -20.74% |  |
| 12-24 20:22 | XPL | XPLUSDT | 9 | 186 | 13.8 mln | 12-24 22:00 | -2.95% | -9.26% | +8.98% | -7.77% |  |
| 12-24 20:22 | BIRB | BIRBUSDT | 14 | 534 | 130.0 mln | 12-24 22:00 | -0.40% | -14.82% | +14.54% | -22.37% |  |
| 12-25 04:22 | ZK | ZKUSDT | 7 | 290 | 4.1 mln | 12-25 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-25 16:23 | CATI | CATIUSDT | 6 | 428 | 172.4 mln | 12-25 18:00 | -23.01% | -16.81% | +16.53% | n/c |  |
| 12-26 04:23 | SUSHI | SUSHIUSDT | 12 | 440 | 1.4 mln | 12-26 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-26 04:23 | AZTEC | AZTECUSDT | 15 | 480 | 1.0 mln | 12-26 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-26 06:16 | MOVE | MOVEUSDT | 1 | 603 | 99.3 mln | 12-26 08:00 | -6.31% | -12.23% | +11.95% | n/c |  |
| 12-26 12:23 | ID | IDUSDT | 7 | 453 | 24.9 mln | 12-26 14:00 | -2.71% | -11.28% | +11.00% | n/c |  |
| 12-26 12:23 | LDO | LDOUSDT | 12 | 153 | 5.5 mln | 12-26 14:00 | +0.12% | +2.96% | -3.24% | n/c |  |
| 12-26 20:23 | SHIB | 1000SHIBUSDT | 14 | 41 | 15.8 mln | 12-26 22:00 | -1.16% | -1.52% | +1.24% | n/c |  |
| 12-27 00:23 | PNUT | PNUTUSDT | 13 | 908 | 0.0 mln | 12-27 02:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-27 06:16 | MAGMA | MAGMAUSDT | 4 | 302 | 104.9 mln | 12-27 08:00 | +54.79% | +1103.37% | -1103.65% | n/c |  |
| 12-27 12:23 | PIEVERSE | PIEVERSEUSDT | 14 | 56 | 77.9 mln | 12-27 14:00 | +0.60% | +1.57% | -1.85% | n/c |  |
| 12-27 20:23 | AR | ARUSDT | 14 | 179 | 3.9 mln | 12-27 22:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-28 00:26 | DOT | DOTUSDT | 9 | 67 | 19.9 mln | 12-28 02:00 | -2.60% | -1.21% | +0.93% | n/c |  |
| 12-28 00:26 | ICP | ICPUSDT | 15 | 69 | 13.7 mln | 12-28 02:00 | +0.66% | -0.52% | +0.24% | n/c |  |
| 12-28 08:23 | ICNT | ICNTUSDT | 11 | 314 | 54.2 mln | 12-28 10:00 | +57.00% | +4.19% | -4.47% | n/c |  |
| 12-28 12:24 | GRASS | GRASSUSDT | 13 | 136 | 5.3 mln | 12-28 14:00 | +13.19% | +15.67% | -15.95% | n/c |  |
| 12-29 06:17 | PHA | PHAUSDT | 11 | 627 | 1.7 mln | 12-29 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-29 08:23 | CAKE | CAKEUSDT | 7 | 98 | 3.7 mln | 12-29 10:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-29 12:24 | MMT | MMTUSDT | 12 | 515 | 19.8 mln | 12-29 14:00 | +0.14% | n/c | n/c | n/c |  |
| 12-29 16:23 | AKT | AKTUSDT | 15 | 218 | 1.2 mln | 12-29 18:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-29 20:24 | XTZ | XTZUSDT | 2 | 144 | 1.0 mln | 12-29 22:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-30 12:23 | RED | REDUSDT | 4 | 239 | 187.2 mln | 12-30 14:00 | -23.83% | n/c | n/c | n/c |  |
| 12-30 20:24 | ENJ | ENJUSDT | 10 | 403 | 20.0 mln | 12-30 22:00 | -12.19% | n/c | n/c | n/c |  |
| 12-31 04:24 | ACU | ACUUSDT | 11 | 344 | 118.8 mln | 12-31 06:00 | n/c | n/c | n/c | n/c |  |
| 12-31 06:18 | POPCAT | POPCATUSDT | 5 | 571 | 31.0 mln | 12-31 08:00 | n/c | n/c | n/c | n/c |  |
| 12-31 08:23 | MINA | MINAUSDT | 11 | 319 | 40.9 mln | 12-31 10:00 | n/c | n/c | n/c | n/c |  |
| 12-31 12:23 | DASH | DASHUSDT | 15 | 100 | 60.6 mln | 12-31 14:00 | n/c | n/c | n/c | n/c |  |
| 12-31 20:24 | XLM | XLMUSDT | 14 | 22 | 34.5 mln | 12-31 22:00 | n/c | n/c | n/c | n/c |  |
| 01-01 04:24 | LUNC | 1000LUNCUSDT | 8 | 150 | n/d | 01-01 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 01-01 06:17 | VIRTUAL | VIRTUALUSDT | 15 | 147 | n/d | 01-01 08:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 01-01 08:23 | ADA | ADAUSDT | 11 | 19 | n/d | 01-01 10:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 01-01 08:23 | TURBO | TURBOUSDT | 13 | 447 | n/d | 01-01 10:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 01-01 16:24 | FARTCOIN | FARTCOINUSDT | 6 | 292 | n/d | 01-01 18:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |

## Come ho letto le regole (scelte da controllare)

* Eventi, ora vera e abbinamento: gli stessi di `tendenza_coingecko_lettura.py` (vedi `LETTURA.md`).
* Volume: somma del volume in USDT (campo «quote asset volume») delle 24 candele a un'ora complete che finiscono all'ora piena dell'evento. «Perpetuo attivo alla data»: i file delle candele esistono per quelle 24 ore; se mancano perché il giorno non è ancora uscito l'evento resta «in attesa», se mancano perché il perpetuo non c'era è scartato.
* Ingresso: apertura della prima ora intera strettamente dopo l'ora vera, più un'ora; uscita 24, 72, 168 ore dopo l'ingresso (apertura della candela del mark).
* Rendimento: mark della moneta meno mark di Bitcoin; verso giù = segno girato. Spese 0,14% (0,12% per BTC, ETH, SOL) una volta, come nei fatti gravi.
* Funding: la mossa è «moneta contro Bitcoin», quindi il funding si prende su tutte e due le gambe: per «su» si paga il funding della moneta e si incassa quello di Bitcoin (somma dei tassi dei settlement fra ingresso, incluso, e uscita, escluso); per «giù» il contrario. Il json tiene anche il netto senza la gamba Bitcoin. Il funding si prende dal file mensile di data.binance.vision, e per il mese in corso dal registro del funding di Binance se raggiungibile; dove manca (mese in corso) si usa la stima dal premio orario del paper del programma 6 (`premio_ore` e `funding_da_premio`, importate senza cambiarle), e quei casi sono segnati «funding stimato» (colonna «nota» e campo `funding_stimato` del json): quando esce il file del mese si rilancia e il numero diventa vero. Se manca anche il premio, l'orizzonte resta incompleto.
* Direzione giusta: rendimento lordo (con segno, meno Bitcoin, senza spese e senza funding) maggiore di zero.
* Il giudizio considera solo i casi con le 72 ore complete (e funding disponibile); la soglia del t usa n = i casi del verso; 150 casi: il conteggio per il verdetto «non serve» usa il verso con più casi.
* Articoli (punto 7): quelli dell'archivio con ora «visto» nelle 24 ore prima dell'ora vera, con la regola di `raccolta.citatore`.
