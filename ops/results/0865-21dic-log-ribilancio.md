# 0865-21dic-log-ribilancio.req

_eseguito: 2026-12-21 04:23 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 20 00:09:26 Trading-Agent python[2714663]: [demo_binance] decisione G1 del 2026-12-20: 12 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Dec 20 00:09:32 Trading-Agent python[2714663]: [paper_g1t] ribilancio del 2026-12-20: universo 100, long 30, short 25, costo 6.00, equity 9994.00; prezzi letti alle 00:09:32, ordini limite dalle 00:10
Dec 20 00:09:33 Trading-Agent python[2714663]: [paper_g1tm] ribilancio del 2026-12-20: universo 100, long 30, short 25, costo 6.00, equity 9994.00; prezzi letti alle 00:09:33, ordini limite dalle 00:10
Dec 20 00:13:45 Trading-Agent python[2714663]: [paper_g11] ribilancio del 2026-12-20: universo 100, long 30, short 25, costo 1.17, equity 11612.19; prezzi letti alle 00:13:25, ordini limite dalle 00:14
Dec 20 00:17:55 Trading-Agent python[2714663]: [paper_g1n] ribilancio del 2026-12-20: universo 100, long 30, short 25, costo 0.75, equity 11063.66; prezzi letti alle 00:17:35, ordini limite dalle 00:18
Dec 20 00:50:12 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 01:09:43 Trading-Agent python[2714663]: [paper_g1] ordini limite del 2026-12-20: 55 eseguiti su 56, costo 0.75 (tutto a mercato 2.50)
Dec 20 01:10:18 Trading-Agent python[2714663]: [paper_g1t] ordini limite del 2026-12-20: 29 eseguiti su 31, costo 13.21 (tutto a mercato 21.00)
Dec 20 01:10:51 Trading-Agent python[2714663]: [paper_g1tm] ordini limite del 2026-12-20: 53 eseguiti su 55, costo 12.02 (tutto a mercato 21.00)
Dec 20 01:14:29 Trading-Agent python[2714663]: [paper_g11] ordini limite del 2026-12-20: 54 eseguiti su 57, costo 16.73 (tutto a mercato 4.10)
Dec 20 01:18:46 Trading-Agent python[2714663]: [paper_g1n] ordini limite del 2026-12-20: 56 eseguiti su 56, costo 0.75 (tutto a mercato 2.61)
Dec 20 01:50:30 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 02:50:56 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 03:51:22 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 04:51:46 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 05:52:09 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 06:52:33 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 07:52:56 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 08:53:23 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 09:53:49 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 10:45:32 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 20 10:45:32 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 20 10:45:32 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 20 10:45:32 Trading-Agent systemd[1]: trading-bot.service: Consumed 4min 58.759s CPU time.
Dec 20 10:45:32 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 20 10:45:34 Trading-Agent python[2761233]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 20 10:45:34 Trading-Agent python[2761233]: [firebase] connesso (Firestore + RTDB)
Dec 20 10:45:36 Trading-Agent python[2761233]: [main] avvio bot @ 2026-12-20T10:45:36.422354+00:00 DRY_RUN=True
Dec 20 10:45:39 Trading-Agent python[2761233]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 20 10:45:39 Trading-Agent python[2761233]: [main] versione dell'avvio: commit 2c282d664, config a3508539a199
Dec 20 10:45:39 Trading-Agent python[2761233]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 20 10:45:39 Trading-Agent python[2761233]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 20 10:45:39 Trading-Agent python[2761233]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 20 10:45:39 Trading-Agent python[2761233]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 10:45:40 Trading-Agent python[2761233]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 20 10:45:40 Trading-Agent python[2761233]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 20 10:49:29 Trading-Agent python[2761233]: [paper_f5t] prova a secco: universo 100, long 20, short 20
Dec 20 10:53:17 Trading-Agent python[2761233]: [paper_f5tc] prova a secco: universo 100, long 20, short 20
Dec 20 10:57:04 Trading-Agent python[2761233]: [paper_f5tb] prova a secco: universo 100, long 20, short 20
Dec 20 11:46:03 Trading-Agent python[2761233]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 12:20:32 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 20 12:20:32 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 20 12:20:32 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 20 12:20:32 Trading-Agent systemd[1]: trading-bot.service: Consumed 1min 7.631s CPU time.
Dec 20 12:20:32 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 20 12:20:33 Trading-Agent python[2765690]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 20 12:20:34 Trading-Agent python[2765690]: [firebase] connesso (Firestore + RTDB)
Dec 20 12:20:35 Trading-Agent python[2765690]: [main] avvio bot @ 2026-12-20T12:20:35.682213+00:00 DRY_RUN=True
Dec 20 12:20:38 Trading-Agent python[2765690]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 20 12:20:38 Trading-Agent python[2765690]: [main] versione dell'avvio: commit c55abe145, config a3508539a199
Dec 20 12:20:38 Trading-Agent python[2765690]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 20 12:20:38 Trading-Agent python[2765690]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 20 12:20:38 Trading-Agent python[2765690]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 20 12:20:39 Trading-Agent python[2765690]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 12:20:39 Trading-Agent python[2765690]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 20 12:20:39 Trading-Agent python[2765690]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 20 12:24:29 Trading-Agent python[2765690]: [paper_f5t] prova a secco: universo 100, long 20, short 20
Dec 20 12:28:17 Trading-Agent python[2765690]: [paper_f5tc] prova a secco: universo 100, long 20, short 20
Dec 20 12:32:07 Trading-Agent python[2765690]: [paper_f5tb] prova a secco: universo 100, long 20, short 20
Dec 20 12:32:07 Trading-Agent python[2765690]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 20 12:32:07 Trading-Agent python[2765690]: [demo_binance_2] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza e il tetto al 50%, dal conto vuoto
Dec 20 12:32:11 Trading-Agent python[2765690]: [demo_binance_2] ALLARME (decisione_g1): nessuna decisione di F5 con la tendenza e il tetto al 50% nel file: niente ordini nuovi
Dec 20 12:32:11 Trading-Agent python[2765690]: [demo_binance_2] ALLARME (pesi): pesi di F5 con la tendenza e il tetto al 50% fuori dai limiti, niente ordini: pesi di G1 vuoti
Dec 20 12:49:52 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 20 12:49:52 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 20 12:49:52 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 20 12:49:52 Trading-Agent systemd[1]: trading-bot.service: Consumed 43.310s CPU time.
Dec 20 12:49:52 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 20 12:49:53 Trading-Agent python[2767024]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 20 12:49:54 Trading-Agent python[2767024]: [firebase] connesso (Firestore + RTDB)
Dec 20 12:49:55 Trading-Agent python[2767024]: [main] avvio bot @ 2026-12-20T12:49:55.627494+00:00 DRY_RUN=True
Dec 20 12:49:57 Trading-Agent python[2767024]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 20 12:49:58 Trading-Agent python[2767024]: [main] versione dell'avvio: commit 29dd4cc19, config a3508539a199
Dec 20 12:49:58 Trading-Agent python[2767024]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 20 12:49:58 Trading-Agent python[2767024]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 20 12:49:58 Trading-Agent python[2767024]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 20 12:49:58 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 12:49:58 Trading-Agent python[2767024]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 20 12:49:58 Trading-Agent python[2767024]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 20 12:53:47 Trading-Agent python[2767024]: [paper_f5t] prova a secco: universo 100, long 20, short 20
Dec 20 12:57:36 Trading-Agent python[2767024]: [paper_f5tc] prova a secco: universo 100, long 20, short 20
Dec 20 13:01:27 Trading-Agent python[2767024]: [paper_f5tb] prova a secco: universo 100, long 20, short 20
Dec 20 13:01:27 Trading-Agent python[2767024]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 20 13:50:25 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 14:50:52 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 15:50:52 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 16:51:22 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 17:51:46 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 18:52:09 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 19:52:35 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 20:53:01 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 21:53:23 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 22:53:44 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 23:54:08 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 00:09:20 Trading-Agent python[2767024]: [paper_f5] ribilancio del 2026-12-21: universo 100, long 26, short 25, costo 4.66, equity 11922.57; prezzi letti alle 00:09:00, ordini limite dalle 00:10
Dec 21 00:13:32 Trading-Agent python[2767024]: [paper_g1] ribilancio del 2026-12-21: universo 100, long 30, short 28, costo 2.33, equity 10975.79; prezzi letti alle 00:13:11, ordini limite dalle 00:14
Dec 21 00:14:18 Trading-Agent python[2767024]: [demo_binance] decisione G1 del 2026-12-21: 42 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 21 00:14:30 Trading-Agent python[2767024]: [paper_g1t] ribilancio del 2026-12-21: universo 100, long 30, short 28, costo 4.87, equity 10332.74; prezzi letti alle 00:14:19, ordini limite dalle 00:15
Dec 21 00:14:54 Trading-Agent python[2767024]: [paper_g1tm] ribilancio del 2026-12-21: universo 100, long 30, short 28, costo 2.80, equity 10005.15; prezzi letti alle 00:14:31, ordini limite dalle 00:15
Dec 21 00:14:55 Trading-Agent python[2767024]: [paper_f5t] ribilancio del 2026-12-21: universo 100, long 26, short 25, costo 6.00, equity 9994.00; prezzi letti alle 00:14:55, ordini limite dalle 00:15
Dec 21 00:14:56 Trading-Agent python[2767024]: [paper_f5tc] ribilancio del 2026-12-21: universo 100, long 26, short 25, costo 6.00, equity 9994.00; prezzi letti alle 00:14:56, ordini limite dalle 00:15
Dec 21 00:14:56 Trading-Agent python[2767024]: [paper_f5tb] ribilancio del 2026-12-21: universo 100, long 26, short 25, costo 6.00, equity 9994.00; prezzi letti alle 00:14:56, ordini limite dalle 00:15
Dec 21 00:14:59 Trading-Agent python[2767024]: [demo_binance_2] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza e il tetto al 50%
Dec 21 00:15:03 Trading-Agent python[2767024]: [demo_binance_2] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 21 00:15:55 Trading-Agent python[2767024]: [demo_binance_2] decisione F5 con la tendenza e il tetto al 50% del 2026-12-21: 21 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (EVAAUSDT, FFUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 21 00:20:11 Trading-Agent python[2767024]: [paper_g11] ribilancio del 2026-12-21: universo 100, long 30, short 28, costo 2.23, equity 11729.88; prezzi letti alle 00:19:50, ordini limite dalle 00:20
Dec 21 00:24:21 Trading-Agent python[2767024]: [paper_g1n] ribilancio del 2026-12-21: universo 100, long 30, short 28, costo 2.42, equity 10986.89; prezzi letti alle 00:24:00, ordini limite dalle 00:25
Dec 21 00:54:30 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 01:10:41 Trading-Agent python[2767024]: [paper_f5] ordini limite del 2026-12-21: 56 eseguiti su 65, costo 71.78 (tutto a mercato 16.30)
Dec 21 01:15:14 Trading-Agent python[2767024]: [paper_f5t] ordini limite del 2026-12-21: 23 eseguiti su 25, costo 29.82 (tutto a mercato 21.00)
Dec 21 01:15:34 Trading-Agent python[2767024]: [paper_f5tc] ordini limite del 2026-12-21: 23 eseguiti su 25, costo 29.72 (tutto a mercato 21.00)
Dec 21 01:15:53 Trading-Agent python[2767024]: [paper_f5tb] ordini limite del 2026-12-21: 23 eseguiti su 25, costo 29.72 (tutto a mercato 21.00)
Dec 21 01:17:48 Trading-Agent python[2767024]: [paper_g1] ordini limite del 2026-12-21: 66 eseguiti su 66, costo 2.33 (tutto a mercato 8.14)
Dec 21 01:18:03 Trading-Agent python[2767024]: [paper_g1t] ordini limite del 2026-12-21: 35 eseguiti su 37, costo 35.62 (tutto a mercato 17.06)
Dec 21 01:18:28 Trading-Agent python[2767024]: [paper_g1tm] ordini limite del 2026-12-21: 64 eseguiti su 66, costo 22.52 (tutto a mercato 9.81)
Dec 21 01:20:27 Trading-Agent python[2767024]: [paper_g11] ordini limite del 2026-12-21: 65 eseguiti su 65, costo 2.23 (tutto a mercato 7.81)
Dec 21 01:25:28 Trading-Agent python[2767024]: [paper_g1n] ordini limite del 2026-12-21: 64 eseguiti su 66, costo 7.68 (tutto a mercato 8.47)
Dec 21 01:54:58 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 02:55:09 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 03:55:22 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
