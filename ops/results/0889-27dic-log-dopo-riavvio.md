# 0889-27dic-log-dopo-riavvio.req

_eseguito: 2026-12-27 17:28 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 25 18:36:52 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 25 18:36:53 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 25 18:36:53 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 25 18:36:53 Trading-Agent systemd[1]: trading-bot.service: Consumed 3min 59.893s CPU time.
Dec 25 18:36:53 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 25 18:36:54 Trading-Agent python[3095140]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 25 18:36:55 Trading-Agent python[3095140]: [firebase] connesso (Firestore + RTDB)
Dec 25 18:36:56 Trading-Agent python[3095140]: [main] avvio bot @ 2026-12-25T18:36:56.409907+00:00 DRY_RUN=True
Dec 25 18:36:58 Trading-Agent python[3095140]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 25 18:36:59 Trading-Agent python[3095140]: [main] versione dell'avvio: commit 568b90d89, config a3508539a199
Dec 25 18:36:59 Trading-Agent python[3095140]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 25 18:36:59 Trading-Agent python[3095140]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 25 18:36:59 Trading-Agent python[3095140]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 25 18:36:59 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 18:36:59 Trading-Agent python[3095140]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 25 18:36:59 Trading-Agent python[3095140]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 25 18:37:00 Trading-Agent python[3095140]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 25 19:37:20 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 20:37:41 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 21:38:02 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 22:38:24 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 23:38:45 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 00:09:25 Trading-Agent python[3095140]: [paper_g1] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 0.46, equity 10741.57; prezzi letti alle 00:09:02, ordini limite dalle 00:10
Dec 26 00:09:46 Trading-Agent python[3095140]: [demo_binance] decisione G1 del 2026-12-26: 18 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 26 00:10:00 Trading-Agent python[3095140]: [paper_g1t] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 2.36, equity 10057.24; prezzi letti alle 00:09:46, ordini limite dalle 00:10
Dec 26 00:10:24 Trading-Agent python[3095140]: [paper_g1tm] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 0.87, equity 9781.08; prezzi letti alle 00:10:00, ordini limite dalle 00:11
Dec 26 00:14:35 Trading-Agent python[3095140]: [paper_g11] ribilancio del 2026-12-26: universo 100, long 31, short 24, costo 1.08, equity 11351.64; prezzi letti alle 00:14:14, ordini limite dalle 00:15
Dec 26 00:18:50 Trading-Agent python[3095140]: [paper_g1n] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 0.45, equity 10764.59; prezzi letti alle 00:18:28, ordini limite dalle 00:19
Dec 26 00:39:03 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 01:11:48 Trading-Agent python[3095140]: [paper_g1] ordini limite del 2026-12-26: 61 eseguiti su 61, costo 0.46 (tutto a mercato 1.60)
Dec 26 01:12:03 Trading-Agent python[3095140]: [paper_g1t] ordini limite del 2026-12-26: 38 eseguiti su 39, costo 2.63 (tutto a mercato 8.27)
Dec 26 01:12:25 Trading-Agent python[3095140]: [paper_g1tm] ordini limite del 2026-12-26: 58 eseguiti su 61, costo 1.01 (tutto a mercato 3.06)
Dec 26 01:15:26 Trading-Agent python[3095140]: [paper_g11] ordini limite del 2026-12-26: 58 eseguiti su 58, costo 1.08 (tutto a mercato 3.80)
Dec 26 01:19:50 Trading-Agent python[3095140]: [paper_g1n] ordini limite del 2026-12-26: 60 eseguiti su 61, costo 0.45 (tutto a mercato 1.57)
Dec 26 01:39:29 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 02:39:41 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 03:39:52 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 04:40:10 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 05:40:29 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 06:40:45 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 07:41:04 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 08:41:23 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 09:41:43 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 10:42:01 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 11:42:19 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 12:42:40 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 13:43:01 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 14:43:23 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 15:43:49 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 16:44:15 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 17:44:37 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 18:44:57 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 19:45:15 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 20:45:37 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 21:45:55 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 22:46:13 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 23:46:29 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 00:09:19 Trading-Agent python[3095140]: [paper_g1] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 0.26, equity 10590.24; prezzi letti alle 00:08:56, ordini limite dalle 00:09
Dec 27 00:09:29 Trading-Agent python[3095140]: [demo_binance] decisione G1 del 2026-12-27: 6 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 27 00:09:48 Trading-Agent python[3095140]: [paper_g1t] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 3.50, equity 9998.68; prezzi letti alle 00:09:35, ordini limite dalle 00:10
Dec 27 00:10:12 Trading-Agent python[3095140]: [paper_g1tm] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 1.16, equity 9678.85; prezzi letti alle 00:09:49, ordini limite da

[... 1792 caratteri omessi (testa e coda conservate) ...]

ec 27 06:48:40 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 07:48:58 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 08:49:27 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 09:49:44 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 10:50:01 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 11:50:19 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 12:50:40 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 13:50:56 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 14:51:15 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 15:51:33 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 16:51:54 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 17:25:52 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 27 17:25:52 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 27 17:25:52 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 27 17:25:52 Trading-Agent systemd[1]: trading-bot.service: Consumed 16min 2.256s CPU time.
Dec 27 17:25:52 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 27 17:25:53 Trading-Agent python[3234587]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 27 17:25:54 Trading-Agent python[3234587]: [firebase] connesso (Firestore + RTDB)
Dec 27 17:25:55 Trading-Agent python[3234587]: [main] avvio bot @ 2026-12-27T17:25:55.269912+00:00 DRY_RUN=True
Dec 27 17:25:57 Trading-Agent python[3234587]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 27 17:25:58 Trading-Agent python[3234587]: [main] versione dell'avvio: commit 6d9b2baf1, config a3508539a199
Dec 27 17:25:58 Trading-Agent python[3234587]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 27 17:25:58 Trading-Agent python[3234587]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 27 17:25:58 Trading-Agent python[3234587]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 27 17:25:58 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 17:25:58 Trading-Agent python[3234587]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 27 17:25:58 Trading-Agent python[3234587]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 27 17:25:59 Trading-Agent python[3234587]: [paper_come_demo/f5] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5, file_della_decisione paper_f5.json, ripartenza_da_sola True
Dec 27 17:25:59 Trading-Agent python[3234587]: [paper_come_demo/f5] capitale nuovo 1000 USDT: parte alla prossima decisione di F5, dal conto vuoto
Dec 27 17:26:00 Trading-Agent python[3234587]: [paper_come_demo/f5t] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza, file_della_decisione paper_f5t.json, ripartenza_da_sola True
Dec 27 17:26:00 Trading-Agent python[3234587]: [paper_come_demo/f5t] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza, dal conto vuoto
Dec 27 17:26:01 Trading-Agent python[3234587]: [paper_come_demo/f5tc] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 30%, file_della_decisione paper_f5tc.json, ripartenza_da_sola True
Dec 27 17:26:01 Trading-Agent python[3234587]: [paper_come_demo/f5tc] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza e il tetto al 30%, dal conto vuoto
Dec 27 17:26:01 Trading-Agent python[3234587]: [paper_come_demo/f5tb] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 27 17:26:01 Trading-Agent python[3234587]: [paper_come_demo/f5tb] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza e il tetto al 50%, dal conto vuoto
Dec 27 17:26:02 Trading-Agent python[3234587]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 27 17:26:03 Trading-Agent python[3234587]: [paper_come_demo/g1] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Dec 27 17:26:03 Trading-Agent python[3234587]: [paper_come_demo/g1] capitale nuovo 1000 USDT: parte alla prossima decisione di G1, dal conto vuoto
Dec 27 17:26:03 Trading-Agent python[3234587]: [paper_come_demo/g1t] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza, file_della_decisione paper_g1t.json, ripartenza_da_sola True
Dec 27 17:26:03 Trading-Agent python[3234587]: [paper_come_demo/g1t] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 con la tendenza, dal conto vuoto
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g1tm] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza a metà, file_della_decisione paper_g1tm.json, ripartenza_da_sola True
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g1tm] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 con la tendenza a metà, dal conto vuoto
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g11] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G11, file_della_decisione paper_g11.json, ripartenza_da_sola True
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g11] capitale nuovo 1000 USDT: parte alla prossima decisione di G11, dal conto vuoto
Dec 27 17:26:05 Trading-Agent python[3234587]: [paper_come_demo/g1n] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 neutra, file_della_decisione paper_g1n.json, ripartenza_da_sola True
Dec 27 17:26:05 Trading-Agent python[3234587]: [paper_come_demo/g1n] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 neutra, dal conto vuoto
```
