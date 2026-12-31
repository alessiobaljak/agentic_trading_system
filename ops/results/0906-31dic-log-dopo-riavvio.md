# 0906-31dic-log-dopo-riavvio.req

_eseguito: 2026-12-31 09:26 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 29 14:23:34 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 15:00:29 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -122 ms
Dec 29 15:00:40 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -123 ms
Dec 29 15:22:28 Trading-Agent python[3269617]: [demo_binance_2] ora di Binance riletta: scarto -125 ms
Dec 29 15:22:34 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}
Dec 29 15:22:46 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -125 ms
Dec 29 15:23:54 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 15:47:59 Trading-Agent python[3269617]: [demo_binance_2] ora di Binance riletta: scarto -126 ms
Dec 29 15:48:11 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}
Dec 29 16:24:20 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 17:24:24 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 17:48:47 Trading-Agent python[3269617]: [paper_come_demo/oac] comprate 1: HYPE
Dec 29 17:49:21 Trading-Agent python[3269617]: [paper_come_demo/oac] comprate 1: LIT
Dec 29 18:24:49 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 19:25:14 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 20:07:02 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -130 ms
Dec 29 20:25:25 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 21:25:45 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 22:26:09 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 23:26:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 00:09:40 Trading-Agent python[3269617]: [paper_g1] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 0.89, equity 11076.54; prezzi letti alle 00:09:17, ordini limite dalle 00:10
Dec 30 00:10:03 Trading-Agent python[3269617]: [demo_binance] decisione G1 del 2026-12-30: 24 ordini limite sul conto, 0 rifiutati, 7 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, PIEVERSEUSDT)
Dec 30 00:10:05 Trading-Agent python[3269617]: [paper_mercato/g1] decisione G1 del 2026-12-30: 34 ordini limite sul conto, 0 rifiutati
Dec 30 00:10:08 Trading-Agent python[3269617]: [paper_come_demo/g1] decisione G1 del 2026-12-30: 30 ordini limite sul conto, 0 rifiutati, 7 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, PIEVERSEUSDT)
Dec 30 00:10:17 Trading-Agent python[3269617]: [paper_g1t] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 4.29, equity 11206.22; prezzi letti alle 00:10:08, ordini limite dalle 00:11
Dec 30 00:10:18 Trading-Agent python[3269617]: [paper_mercato/g1t] decisione G1 con la tendenza del 2026-12-30: 25 ordini limite sul conto, 0 rifiutati
Dec 30 00:10:40 Trading-Agent python[3269617]: [paper_g1tm] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 1.47, equity 10296.33; prezzi letti alle 00:10:18, ordini limite dalle 00:11
Dec 30 00:10:42 Trading-Agent python[3269617]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2026-12-30: 44 ordini limite sul conto, 0 rifiutati
Dec 30 00:14:53 Trading-Agent python[3269617]: [paper_g11] ribilancio del 2026-12-30: universo 100, long 31, short 27, costo 1.25, equity 11204.42; prezzi letti alle 00:14:32, ordini limite dalle 00:15
Dec 30 00:14:54 Trading-Agent python[3269617]: [paper_mercato/g11] decisione G11 del 2026-12-30: 24 ordini limite sul conto, 0 rifiutati
Dec 30 00:19:13 Trading-Agent python[3269617]: [paper_g1n] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 0.91, equity 11049.57; prezzi letti alle 00:18:50, ordini limite dalle 00:19
Dec 30 00:19:14 Trading-Agent python[3269617]: [paper_mercato/g1n] decisione G1 neutra del 2026-12-30: 36 ordini limite sul conto, 0 rifiutati
Dec 30 00:26:49 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 01:12:01 Trading-Agent python[3269617]: [paper_g1] ordini limite del 2026-12-30: 60 eseguiti su 60, costo 0.89 (tutto a mercato 3.10)
Dec 30 01:12:12 Trading-Agent python[3269617]: [paper_g1t] ordini limite del 2026-12-30: 24 eseguiti su 26, costo 31.41 (tutto a mercato 15.01)
Dec 30 01:12:36 Trading-Agent python[3269617]: [paper_g1tm] ordini limite del 2026-12-30: 57 eseguiti su 60, costo 7.53 (tutto a mercato 5.15)
Dec 30 01:15:40 Trading-Agent python[3269617]: [paper_g11] ordini limite del 2026-12-30: 59 eseguiti su 59, costo 1.25 (tutto a mercato 4.38)
Dec 30 01:19:39 Trading-Agent python[3269617]: [paper_g1n] ordini limite del 2026-12-30: 60 eseguiti su 60, costo 0.91 (tutto a mercato 3.17)
Dec 30 01:27:08 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 02:27:34 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 03:27:56 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 04:28:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 05:28:48 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 06:29:07 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 07:29:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 08:29:57 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 09:30:24 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 10:30:44 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 11:31:15 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 12:31:38 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 13:32:10 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 14:32:23 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 15:32:54 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 16:33:15 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 17:33:38 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 18:33:59 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 19:34:20 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 20:34:43 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 21:35:04 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 22:35:25 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 23:35:45 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 00:09:18 Trading-Agent python[3269617]: [paper_g1] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 1.52, equity 11198.87; prezzi letti alle 00:08:56, ordini limite dalle 00:09
Dec 31 00:09:43 Trading-Agent python[3269617]: [demo_binance] decisione G1 del 2026-12-31: 22 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Dec 31 00:09:44 Trading-Agent python[3269617]: [paper_mercato/g1] decisione G1 del 2026-12-31: 26 ordini limite sul conto, 0 rifiutati
Dec 31 00:09:46 Trading-Agent python[3269617]: [paper_come_demo/g1] decisione G1 del 2026-12-31: 22 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Dec 31 00:09:55 Trading-Agent python[3269617]: [paper_g1t] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 6.76, equity 10902.34; prezzi letti alle 00:09:47, ordini limite dalle 00:10
Dec 31 00:09:56 Trading-Agent python[3269617]: [paper_mercato/g1t] decisione G1 con la tendenza del 2026-12-31: 32 ordini limite sul conto, 0 rifiutati
Dec 31 00:10:19 Trading-Agent python[3269617]: [paper_g1tm] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 2.37, equity 10268.55; prezzi letti alle 00:09:56, ordini limite dalle 00:10
Dec 31 00:10:21 Trading-Agent python[3269617]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2026-12-31: 49 ordini limite sul conto, 0 rifiutati
Dec 31 00:14:31 Trading-Agent python[3269617]: [paper_g11] ribilancio del 2026-12-31: universo 100, long 29, short 25, costo 1.46, equity 11299.98; prezzi letti alle 00:14:09, ordini limite dalle 00:15
Dec 31 00:14:32 Trading-Agent python[3269617]: [paper_mercato/g11] decisione G11 del 2026-12-31: 30 ordini limite sul conto, 0 rifiutati
Dec 31 00:18:50 Trading-Agent python[3269617]: [paper_g1n] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 1.53, equity 11196.72; prezzi letti alle 00:18:29, ordini

[... 1268 caratteri omessi (testa e coda conservate) ...]

tture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 04:38:01 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 05:38:23 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 06:38:52 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 07:39:16 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 08:39:41 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 09:22:29 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 31 09:22:29 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 31 09:22:29 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 31 09:22:29 Trading-Agent systemd[1]: trading-bot.service: Consumed 42min 33.855s CPU time, 204.9M memory peak, 0B memory swap peak.
Dec 31 09:22:29 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 31 09:22:31 Trading-Agent python[3471418]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 31 09:22:31 Trading-Agent python[3471418]: [firebase] connesso (Firestore + RTDB)
Dec 31 09:22:33 Trading-Agent python[3471418]: [main] avvio bot @ 2026-12-31T09:22:33.157735+00:00 DRY_RUN=True
Dec 31 09:22:35 Trading-Agent python[3471418]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 31 09:22:35 Trading-Agent python[3471418]: [main] versione dell'avvio: commit f02ca47eb, config a3508539a199
Dec 31 09:22:35 Trading-Agent python[3471418]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 31 09:22:35 Trading-Agent python[3471418]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 31 09:22:36 Trading-Agent python[3471418]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 31 09:22:36 Trading-Agent python[3471418]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 31 09:22:36 Trading-Agent python[3471418]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 31 09:22:36 Trading-Agent python[3471418]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 31 09:22:37 Trading-Agent python[3471418]: [paper_mercato/f5] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5, file_della_decisione paper_f5.json, ripartenza_da_sola True
Dec 31 09:22:37 Trading-Agent python[3471418]: [paper_mercato/f5] massimo dello stop ripreso da Firebase: 1,090.62 (nel file: 1090.6194205871652)
Dec 31 09:22:38 Trading-Agent python[3471418]: [paper_mercato/f5t] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza, file_della_decisione paper_f5t.json, ripartenza_da_sola True
Dec 31 09:22:38 Trading-Agent python[3471418]: [paper_mercato/f5t] massimo dello stop ripreso da Firebase: 1,169.09 (nel file: 1169.0867502468263)
Dec 31 09:22:38 Trading-Agent python[3471418]: [paper_mercato/f5tc] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 30%, file_della_decisione paper_f5tc.json, ripartenza_da_sola True
Dec 31 09:22:39 Trading-Agent python[3471418]: [paper_mercato/f5tb] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 31 09:22:39 Trading-Agent python[3471418]: [paper_mercato/f5tb] massimo dello stop ripreso da Firebase: 1,169.09 (nel file: 1169.0867502468263)
Dec 31 09:22:39 Trading-Agent python[3471418]: [paper_come_demo/f5tb] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 31 09:22:40 Trading-Agent python[3471418]: [paper_mercato/f5tl] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza solo sulle comprate, file_della_decisione paper_f5tl.json, ripartenza_da_sola True
Dec 31 09:22:40 Trading-Agent python[3471418]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 31 09:22:41 Trading-Agent python[3471418]: [paper_mercato/g1] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Dec 31 09:22:41 Trading-Agent python[3471418]: [paper_mercato/g1] massimo dello stop ripreso da Firebase: 1,101.22 (nel file: 1101.2172988479151)
Dec 31 09:22:42 Trading-Agent python[3471418]: [paper_come_demo/g1] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Dec 31 09:22:42 Trading-Agent python[3471418]: [paper_mercato/g1t] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza, file_della_decisione paper_g1t.json, ripartenza_da_sola True
Dec 31 09:22:42 Trading-Agent python[3471418]: [paper_mercato/g1tm] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza a metà, file_della_decisione paper_g1tm.json, ripartenza_da_sola True
Dec 31 09:22:42 Trading-Agent python[3471418]: [paper_mercato/g11] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G11, file_della_decisione paper_g11.json, ripartenza_da_sola True
Dec 31 09:22:43 Trading-Agent python[3471418]: [paper_mercato/g1n] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 neutra, file_della_decisione paper_g1n.json, ripartenza_da_sola True
```
