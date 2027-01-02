# 0923-2gen-log-mezzanotte.req

_eseguito: 2027-01-02 04:24 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 31 11:18:19 Trading-Agent python[3476644]: [paper_mercato/g11] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G11, file_della_decisione paper_g11.json, ripartenza_da_sola True
Dec 31 11:18:19 Trading-Agent python[3476644]: [paper_mercato/g11] massimo dello stop ripreso da Firebase: 1,062.58 (nel file: 1062.5766573326982)
Dec 31 11:18:42 Trading-Agent python[3476644]: [paper_mercato/g1n] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 neutra, file_della_decisione paper_g1n.json, ripartenza_da_sola True
Dec 31 12:18:20 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 13:18:47 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 14:19:18 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 15:19:20 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 16:19:26 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 17:20:20 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 18:20:22 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 19:20:55 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 20:21:24 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 21:21:55 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 22:21:57 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 23:22:26 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 00:09:27 Trading-Agent python[3476644]: [paper_g1] ribilancio del 2027-01-01: universo 100, long 33, short 27, costo 0.34, equity 11355.66; prezzi letti alle 00:09:05, ordini limite dalle 00:10
Jan 01 00:09:42 Trading-Agent python[3476644]: [demo_binance] decisione G1 del 2027-01-01: 12 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Jan 01 00:09:43 Trading-Agent python[3476644]: [paper_mercato/g1] decisione G1 del 2027-01-01: 11 ordini limite sul conto, 0 rifiutati
Jan 01 00:09:45 Trading-Agent python[3476644]: [paper_come_demo/g1] decisione G1 del 2027-01-01: 10 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Jan 01 00:09:56 Trading-Agent python[3476644]: [paper_g1t] ribilancio del 2027-01-01: universo 100, long 33, short 27, costo 6.82, equity 10604.12; prezzi letti alle 00:09:45, ordini limite dalle 00:10
Jan 01 00:09:57 Trading-Agent python[3476644]: [paper_mercato/g1t] decisione G1 con la tendenza del 2027-01-01: 33 ordini limite sul conto, 0 rifiutati
Jan 01 00:10:19 Trading-Agent python[3476644]: [paper_g1tm] ribilancio del 2027-01-01: universo 100, long 33, short 27, costo 1.70, equity 10288.84; prezzi letti alle 00:09:57, ordini limite dalle 00:10
Jan 01 00:10:21 Trading-Agent python[3476644]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2027-01-01: 44 ordini limite sul conto, 0 rifiutati
Jan 01 00:14:30 Trading-Agent python[3476644]: [paper_g11] ribilancio del 2027-01-01: universo 100, long 30, short 25, costo 0.72, equity 11377.70; prezzi letti alle 00:14:09, ordini limite dalle 00:15
Jan 01 00:14:31 Trading-Agent python[3476644]: [paper_mercato/g11] decisione G11 del 2027-01-01: 14 ordini limite sul conto, 0 rifiutati
Jan 01 00:18:45 Trading-Agent python[3476644]: [paper_g1n] ribilancio del 2027-01-01: universo 100, long 33, short 27, costo 0.33, equity 11327.86; prezzi letti alle 00:18:22, ordini limite dalle 00:19
Jan 01 00:18:46 Trading-Agent python[3476644]: [paper_mercato/g1n] decisione G1 neutra del 2027-01-01: 11 ordini limite sul conto, 0 rifiutati
Jan 01 00:22:33 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 01:10:35 Trading-Agent python[3476644]: [paper_g1t] ordini limite del 2027-01-01: 32 eseguiti su 33, costo 25.32 (tutto a mercato 23.86)
Jan 01 01:11:07 Trading-Agent python[3476644]: [paper_g1tm] ordini limite del 2027-01-01: 60 eseguiti su 60, costo 1.70 (tutto a mercato 5.97)
Jan 01 01:12:47 Trading-Agent python[3476644]: [paper_g1] ordini limite del 2027-01-01: 57 eseguiti su 60, costo 1.90 (tutto a mercato 1.18)
Jan 01 01:16:13 Trading-Agent python[3476644]: [paper_g11] ordini limite del 2027-01-01: 48 eseguiti su 56, costo 12.23 (tutto a mercato 2.52)
Jan 01 01:19:46 Trading-Agent python[3476644]: [paper_g1n] ordini limite del 2027-01-01: 58 eseguiti su 60, costo 1.93 (tutto a mercato 1.15)
Jan 01 01:22:59 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 02:23:27 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 03:23:50 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 04:23:52 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 04:26:00 Trading-Agent python[3476644]: [paper_mercato/tendenza] 1000LUNCUSDT entrata in lista al posto 8: si vende alle 06:00 UTC
Jan 01 05:24:18 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 06:00:09 Trading-Agent python[3476644]: [paper_mercato/tendenza] venduta 1000LUNCUSDT a 0.03322, comprate EDEN, ARKM, ATOM, BLUR, SOMI, POWER, SAND, AKE, FIL, YB
Jan 01 06:24:43 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 06:57:20 Trading-Agent python[3476644]: [paper_mercato/tendenza] VIRTUALUSDT entrata in lista al posto 15: si vende alle 08:00 UTC
Jan 01 07:24:45 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 08:00:10 Trading-Agent python[3476644]: [paper_mercato/tendenza] venduta VIRTUALUSDT a 0.2889, comprate PROVE, OP, POWER, CETUS, AGT, AIOT, AVAX, MIRA, WLD, TRX
Jan 01 08:24:18 Trading-Agent python[3476644]: [paper_mercato/tendenza] ADAUSDT entrata in lista al posto 11: si vende alle 10:00 UTC
Jan 01 08:24:18 Trading-Agent python[3476644]: [paper_mercato/tendenza] TURBOUSDT entrata in lista al posto 13: si vende alle 10:00 UTC
Jan 01 08:24:57 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 09:25:26 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 10:00:28 Trading-Agent python[3476644]: [paper_mercato/tendenza] venduta ADAUSDT a 0.1262, comprate BIGTIME, KGEN, SEI, AVAX, TIA, COLLECT, AT, ZK, FIGHT, SOMI
Jan 01 10:00:28 Trading-Agent python[3476644]: [paper_mercato/tendenza] venduta TURBOUSDT a 0.000533, comprate JELLYJELLY, ATOM, AT, SEI, XAI, WIF, AKE, TST, ZKP, AVNT
Jan 01 10:25:35 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 11:25:37 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Jan 01 12:25:37 Trading-Agent python[3476644]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Jan 01 12:27:32 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Jan 01 12:27:32 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Jan 01 12:27:32 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Jan 01 12:27:32 Trading-Agent systemd[1]: trading-bot.service: Consumed 13min 12.791s CPU time, 132.7M memory peak, 0B memory swap peak.
Jan 01 12:27:32 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Jan 01 12:27:34 Trading-Agent python[3546375]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Jan 01 12:27:34 Trading-Agent python[3546375]: [firebase] connesso (Firestore + RTDB)
Jan 01 12:27:36 Trading-Agent python[3546375]: [main] avvio bot @ 2027-01-01T12:27:36.370164+00:00 DRY_R

[... 4104 caratteri omessi (testa e coda conservate) ...]

ella_decisione paper_f5tb.json, ripartenza_da_sola True
Jan 01 12:27:40 Trading-Agent python[3546375]: [paper_mercato/f5tl] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza solo sulle comprate, file_della_decisione paper_f5tl.json, ripartenza_da_sola True
Jan 01 12:27:41 Trading-Agent python[3546375]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Jan 01 12:27:41 Trading-Agent python[3546375]: [paper_mercato/g1] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Jan 01 12:27:41 Trading-Agent python[3546375]: [paper_come_demo/g1] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Jan 01 12:27:42 Trading-Agent python[3546375]: [paper_mercato/g1t] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza, file_della_decisione paper_g1t.json, ripartenza_da_sola True
Jan 01 12:27:42 Trading-Agent python[3546375]: [paper_mercato/g1tm] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza a metà, file_della_decisione paper_g1tm.json, ripartenza_da_sola True
Jan 01 12:27:42 Trading-Agent python[3546375]: [paper_mercato/g11] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G11, file_della_decisione paper_g11.json, ripartenza_da_sola True
Jan 01 12:27:43 Trading-Agent python[3546375]: [paper_mercato/g1n] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 neutra, file_della_decisione paper_g1n.json, ripartenza_da_sola True
Jan 01 12:38:09 Trading-Agent python[3546375]: [paper_mercato/crolli] le 50 monete di 2027-01: ETH, ZEC, SOL, XRP, HYPE, MAGMA, NEAR, EVAA, BNB, BTW, DOGE, STRK…
Jan 01 13:27:54 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 13:51:45 Trading-Agent python[3546375]: [demo_binance] ora di Binance riletta: scarto -133 ms
Jan 01 14:27:59 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 15:03:44 Trading-Agent python[3546375]: [demo_binance_2] ora di Binance riletta: scarto -132 ms
Jan 01 15:28:03 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 16:25:17 Trading-Agent python[3546375]: [paper_mercato/tendenza] FARTCOINUSDT entrata in lista al posto 6: si vende alle 18:00 UTC
Jan 01 16:28:31 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 17:29:00 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 17:46:19 Trading-Agent python[3546375]: [demo_binance_2] ora di Binance riletta: scarto -132 ms
Jan 01 18:00:29 Trading-Agent python[3546375]: [paper_mercato/tendenza] venduta FARTCOINUSDT a 0.07242, comprate RIVER, EVAA, CETUS, FOGO, MIRA, WLD, DRIFT, US, COW, AVAX
Jan 01 18:29:01 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 19:29:28 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 20:29:54 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 21:30:16 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 22:30:39 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 01 23:30:57 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 02 00:09:39 Trading-Agent python[3546375]: [paper_g1] ribilancio del 2027-01-02: universo 100, long 34, short 27, costo 0.40, equity 11178.50; prezzi letti alle 00:09:16, ordini limite dalle 00:10
Jan 02 00:09:49 Trading-Agent python[3546375]: [demo_binance] decisione G1 del 2027-01-02: 6 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Jan 02 00:09:51 Trading-Agent python[3546375]: [paper_mercato/g1] decisione G1 del 2027-01-02: 6 ordini limite sul conto, 0 rifiutati
Jan 02 00:09:52 Trading-Agent python[3546375]: [paper_come_demo/g1] decisione G1 del 2027-01-02: 6 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Jan 02 00:10:04 Trading-Agent python[3546375]: [paper_g1t] ribilancio del 2027-01-02: universo 100, long 34, short 27, costo 6.50, equity 10090.34; prezzi letti alle 00:09:55, ordini limite dalle 00:10
Jan 02 00:10:05 Trading-Agent python[3546375]: [paper_mercato/g1t] decisione G1 con la tendenza del 2027-01-02: 54 ordini limite sul conto, 0 rifiutati
Jan 02 00:10:29 Trading-Agent python[3546375]: [paper_g1tm] ribilancio del 2027-01-02: universo 100, long 34, short 27, costo 1.30, equity 10073.10; prezzi letti alle 00:10:06, ordini limite dalle 00:11
Jan 02 00:10:30 Trading-Agent python[3546375]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2027-01-02: 37 ordini limite sul conto, 0 rifiutati
Jan 02 00:14:40 Trading-Agent python[3546375]: [paper_g11] ribilancio del 2027-01-02: universo 100, long 31, short 26, costo 1.14, equity 11150.63; prezzi letti alle 00:14:19, ordini limite dalle 00:15
Jan 02 00:14:41 Trading-Agent python[3546375]: [paper_mercato/g11] decisione G11 del 2027-01-02: 17 ordini limite sul conto, 0 rifiutati
Jan 02 00:19:03 Trading-Agent python[3546375]: [paper_g1n] ribilancio del 2027-01-02: universo 100, long 34, short 27, costo 0.41, equity 11035.44; prezzi letti alle 00:18:40, ordini limite dalle 00:19
Jan 02 00:19:04 Trading-Agent python[3546375]: [paper_mercato/g1n] decisione G1 neutra del 2027-01-02: 6 ordini limite sul conto, 0 rifiutati
Jan 02 00:31:08 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 02 01:10:22 Trading-Agent python[3546375]: [paper_g1t] ordini limite del 2027-01-02: 57 eseguiti su 57, costo 6.50 (tutto a mercato 22.76)
Jan 02 01:12:30 Trading-Agent python[3546375]: [paper_g1] ordini limite del 2027-01-02: 55 eseguiti su 61, costo 1.64 (tutto a mercato 1.39)
Jan 02 01:12:57 Trading-Agent python[3546375]: [paper_g1tm] ordini limite del 2027-01-02: 60 eseguiti su 61, costo 4.71 (tutto a mercato 4.57)
Jan 02 01:15:28 Trading-Agent python[3546375]: [paper_g11] ordini limite del 2027-01-02: 59 eseguiti su 59, costo 1.14 (tutto a mercato 4.00)
Jan 02 01:19:31 Trading-Agent python[3546375]: [paper_g1n] ordini limite del 2027-01-02: 51 eseguiti su 61, costo 2.94 (tutto a mercato 1.43)
Jan 02 01:31:23 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 02 02:31:36 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Jan 02 03:31:53 Trading-Agent python[3546375]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
