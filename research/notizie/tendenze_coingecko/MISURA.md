# Prova 255, la misura: monete che entrano nella lista di tendenza di CoinGecko

Regole: `research/programma7/DUECENTOCINQUANTACINQUESIMA.md`. Script: `research/notizie/tendenza_coingecko_misura.py` (legge gli eventi da `tendenza_coingecko_lettura.py`). Generato il 2026-12-25 04:25 UTC. Seme 0.

**Giudizio: IN CORSO (13 casi con le 72 ore complete: il giudizio comincia da 30).**

* Eventi validi (ora vera dal 18 dicembre 2026): 58; scartati dalla lettura (senza perpetuo, ambigui, esclusi): 19; abbinati 39.
* Ammessi dopo il volume (almeno 5 milioni di USDT nelle 24 ore prima): 24; scartati (volume basso o perpetuo non attivo): 7; in attesa dei file del volume: 8; in attesa del commit: 0.
* Soglia del t (punto 9): 30 casi 2.76, 40 casi 2.57, 50 casi 2.41, 60 casi 2.28 (da 60 in su 2,28). Il verso serve con media netta a 72 ore almeno +1%, direzione giusta almeno 55% e t (il più basso fra t sui casi e t con i giorni insieme) sopra soglia.

## Per orizzonte e per verso (casi ammessi con l'orizzonte completo; netto = segno del verso, meno Bitcoin, meno spese, funding vero)

| ore | verso | casi | media netta | t sui casi | giorni | t con i giorni insieme | direzione giusta | serve |
|---|---|---|---|---|---|---|---|---|
| 24 | su | 19 | -4.84% | -1.90 | 5 | -2.96 | 7/19 (+37%) | - |
| 24 | giù | 19 | +4.56% | 1.79 | 5 | 2.81 | 12/19 (+63%) | - |
| 72 (principale) | su | 13 | -5.88% | -1.78 | 3 | -1.61 | 4/13 (+31%) | no |
| 72 (principale) | giù | 13 | +5.60% | 1.69 | 3 | 1.53 | 9/13 (+69%) | no |
| 168 | su | 0 | n/d | n/d | 0 | n/d | n/d | - |
| 168 | giù | 0 | n/d | n/d | 0 | n/d | n/d | - |

## Solo descrittivo (punto 7), a 72 ore, non entra nel giudizio

| gruppo | verso | casi | media netta | t | direzione giusta |
|---|---|---|---|---|---|
| posizione 1-3 | su | 2 | +0.64% | 0.07 | 1/2 (+50%) |
| posizione 1-3 | giù | 2 | -0.92% | -0.10 | 1/2 (+50%) |
| posizione 4-15 | su | 11 | -7.07% | -1.95 | 3/11 (+27%) |
| posizione 4-15 | giù | 11 | +6.79% | 1.87 | 8/11 (+73%) |
| rango sotto 300 | su | 8 | -1.71% | -0.71 | 3/8 (+38%) |
| rango sotto 300 | giù | 8 | +1.43% | 0.59 | 5/8 (+62%) |
| rango 300 o più | su | 5 | -12.56% | -1.75 | 1/5 (+20%) |
| rango 300 o più | giù | 5 | +12.28% | 1.72 | 4/5 (+80%) |
| salita 24 ore prima oltre +15% | su | 2 | -18.16% | -2.19 | 0/2 (+0%) |
| salita 24 ore prima oltre +15% | giù | 2 | +17.88% | 2.16 | 2/2 (+100%) |
| salita 24 ore prima non oltre +15% | su | 11 | -3.65% | -1.10 | 4/11 (+36%) |
| salita 24 ore prima non oltre +15% | giù | 11 | +3.37% | 1.01 | 7/11 (+64%) |
| con articoli nelle 24 ore prima | su | 4 | -4.32% | -1.40 | 1/4 (+25%) |
| con articoli nelle 24 ore prima | giù | 4 | +4.04% | 1.31 | 3/4 (+75%) |
| senza articoli nelle 24 ore prima | su | 9 | -6.58% | -1.40 | 3/9 (+33%) |
| senza articoli nelle 24 ore prima | giù | 9 | +6.30% | 1.34 | 6/9 (+67%) |

Non calcolati in questa versione: la quota degli eventi nel lato venduto di G1 quel giorno (serve leggere `ops/results`) e la correlazione fra i casi dello stesso giorno (il t con i giorni insieme la tiene già in conto).

## Ogni caso

| ora vera | sigla | perpetuo | pos. | rango | volume 24 h (USDT) | ingresso | 24 ore su | 72 ore su | 72 ore giù | 168 ore su | nota |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 12-18 00:23 | EIGEN | EIGENUSDT | 10 | 272 | 23.4 mln | 12-18 02:00 | -0.05% | +3.64% | -3.92% | n/c | funding stimato |
| 12-18 04:23 | AXL | AXLUSDT | 11 | 481 | 1.5 mln | 12-18 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-18 06:18 | AKT | AKTUSDT | 10 | 209 | 2.8 mln | 12-18 08:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-18 08:25 | EGLD | EGLDUSDT | 2 | 270 | 166.8 mln | 12-18 10:00 | +2.31% | +9.79% | -10.07% | n/c | funding stimato |
| 12-18 12:23 | FIL | FILUSDT | 14 | 104 | 128.5 mln | 12-18 14:00 | +2.88% | +0.52% | -0.80% | n/c | funding stimato |
| 12-18 20:23 | GALA | GALAUSDT | 2 | 349 | 36.8 mln | 12-18 22:00 | -4.54% | -8.50% | +8.22% | n/c | funding stimato |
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
| 12-21 12:22 | HOME | HOMEUSDT | 5 | 565 | 142.4 mln | 12-21 14:00 | -15.81% | n/c | n/c | n/c | funding stimato |
| 12-21 12:22 | S | SUSDT | 12 | 214 | 2.2 mln | 12-21 14:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-21 16:22 | APT | APTUSDT | 13 | 117 | 16.7 mln | 12-21 18:00 | -4.02% | n/c | n/c | n/c | funding stimato |
| 12-22 00:23 | BTT | BTTUSDT | 3 | 104 | n/d | 12-22 02:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-22 00:23 | TAC | TACUSDT | 13 | 604 | 34.0 mln | 12-22 02:00 | -20.69% | n/c | n/c | n/c | funding stimato |
| 12-22 04:23 | HBAR | HBARUSDT | 7 | 38 | 15.3 mln | 12-22 06:00 | -3.32% | n/c | n/c | n/c | funding stimato |
| 12-22 04:23 | XVG | XVGUSDT | 14 | 631 | 1.3 mln | 12-22 06:00 | n/c | n/c | n/c | n/c | scartato: volume sotto 5 milioni o perpetuo non attivo |
| 12-22 06:16 | RENDER | RENDERUSDT | 11 | 88 | 5.9 mln | 12-22 08:00 | -3.44% | n/c | n/c | n/c | funding stimato |
| 12-22 06:16 | OP | OPUSDT | 14 | 180 | 21.2 mln | 12-22 08:00 | +0.56% | n/c | n/c | n/c | funding stimato |
| 12-23 00:22 | JTO | JTOUSDT | 9 | 264 | 7.1 mln | 12-23 02:00 | n/c | n/c | n/c | n/c |  |
| 12-23 04:27 | POL | POLUSDT | 15 | 86 | 11.5 mln | 12-23 06:00 | n/c | n/c | n/c | n/c |  |
| 12-23 08:23 | DIA | DIAUSDT | 1 | 490 | 82.5 mln | 12-23 10:00 | n/c | n/c | n/c | n/c |  |
| 12-23 08:23 | SKY | SKYUSDT | 8 | 62 | 10.8 mln | 12-23 10:00 | n/c | n/c | n/c | n/c |  |
| 12-24 00:23 | TRUMP | TRUMPUSDT | 1 | 121 | 51.7 mln | 12-24 02:00 | n/c | n/c | n/c | n/c |  |
| 12-24 04:22 | TOSHI | TOSHIUSDT | 1 | 499 | n/d | 12-24 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-24 04:22 | RUNE | RUNEUSDT | 15 | 171 | n/d | 12-24 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-24 06:16 | SOMI | SOMIUSDT | 13 | 556 | n/d | 12-24 08:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-24 12:23 | ZIL | ZILUSDT | 1 | 627 | n/d | 12-24 14:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-24 20:22 | XPL | XPLUSDT | 9 | 186 | n/d | 12-24 22:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-24 20:22 | BIRB | BIRBUSDT | 14 | 534 | n/d | 12-24 22:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |
| 12-25 04:22 | ZK | ZKUSDT | 7 | 290 | n/d | 12-25 06:00 | n/c | n/c | n/c | n/c | in attesa del file del volume |

## Come ho letto le regole (scelte da controllare)

* Eventi, ora vera e abbinamento: gli stessi di `tendenza_coingecko_lettura.py` (vedi `LETTURA.md`).
* Volume: somma del volume in USDT (campo «quote asset volume») delle 24 candele a un'ora complete che finiscono all'ora piena dell'evento. «Perpetuo attivo alla data»: i file delle candele esistono per quelle 24 ore; se mancano perché il giorno non è ancora uscito l'evento resta «in attesa», se mancano perché il perpetuo non c'era è scartato.
* Ingresso: apertura della prima ora intera strettamente dopo l'ora vera, più un'ora; uscita 24, 72, 168 ore dopo l'ingresso (apertura della candela del mark).
* Rendimento: mark della moneta meno mark di Bitcoin; verso giù = segno girato. Spese 0,14% (0,12% per BTC, ETH, SOL) una volta, come nei fatti gravi.
* Funding: la mossa è «moneta contro Bitcoin», quindi il funding si prende su tutte e due le gambe: per «su» si paga il funding della moneta e si incassa quello di Bitcoin (somma dei tassi dei settlement fra ingresso, incluso, e uscita, escluso); per «giù» il contrario. Il json tiene anche il netto senza la gamba Bitcoin. Il funding si prende dal file mensile di data.binance.vision, e per il mese in corso dal registro del funding di Binance se raggiungibile; dove manca (mese in corso) si usa la stima dal premio orario del paper del programma 6 (`premio_ore` e `funding_da_premio`, importate senza cambiarle), e quei casi sono segnati «funding stimato» (colonna «nota» e campo `funding_stimato` del json): quando esce il file del mese si rilancia e il numero diventa vero. Se manca anche il premio, l'orizzonte resta incompleto.
* Direzione giusta: rendimento lordo (con segno, meno Bitcoin, senza spese e senza funding) maggiore di zero.
* Il giudizio considera solo i casi con le 72 ore complete (e funding disponibile); la soglia del t usa n = i casi del verso; 150 casi: il conteggio per il verdetto «non serve» usa il verso con più casi.
* Articoli (punto 7): quelli dell'archivio con ora «visto» nelle 24 ore prima dell'ora vera, con la regola di `raccolta.citatore`.
