# 0855-20dic-log-dopo-riavvio-secondo-demo.req

_eseguito: 2026-12-20 10:46 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 18 10:34:10 Trading-Agent python[2606974]: [demo_binance] ora di Binance riletta: scarto -122 ms
Dec 18 11:12:18 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 12:12:34 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 13:12:49 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 14:13:04 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 14:41:26 Trading-Agent python[2606974]: [demo_binance] ora di Binance riletta: scarto -132 ms
Dec 18 15:13:27 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 16:13:42 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 17:14:00 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 18:14:13 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 19:14:27 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 20:14:40 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 21:14:55 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 22:15:09 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 23:15:20 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 00:09:40 Trading-Agent python[2606974]: [paper_g1] ribilancio del 2026-12-19: universo 100, long 29, short 26, costo 0.73, equity 10938.46; prezzi letti alle 00:09:19, ordini limite dalle 00:10
Dec 19 00:09:59 Trading-Agent python[2606974]: [demo_binance] decisione G1 del 2026-12-19: 17 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Dec 19 00:14:07 Trading-Agent python[2606974]: [paper_g11] ribilancio del 2026-12-19: universo 100, long 28, short 25, costo 2.57, equity 11416.43; prezzi letti alle 00:13:49, ordini limite dalle 00:14
Dec 19 00:18:20 Trading-Agent python[2606974]: [paper_g1n] ribilancio del 2026-12-19: universo 100, long 29, short 26, costo 0.76, equity 10966.35; prezzi letti alle 00:18:00, ordini limite dalle 00:19
Dec 19 00:18:53 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 01:11:14 Trading-Agent python[2606974]: [paper_g1] ordini limite del 2026-12-19: 54 eseguiti su 56, costo 5.43 (tutto a mercato 2.55)
Dec 19 01:14:40 Trading-Agent python[2606974]: [paper_g11] ordini limite del 2026-12-19: 55 eseguiti su 56, costo 9.46 (tutto a mercato 9.00)
Dec 19 01:19:10 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 01:19:31 Trading-Agent python[2606974]: [paper_g1n] ordini limite del 2026-12-19: 52 eseguiti su 56, costo 3.69 (tutto a mercato 2.65)
Dec 19 02:19:18 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 03:19:29 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 04:19:43 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 05:19:54 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 06:20:07 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 07:20:21 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 08:20:35 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 09:20:48 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 10:21:04 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 11:21:16 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 12:21:31 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 13:21:45 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 14:21:59 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 15:22:10 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 16:22:25 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 17:22:39 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 18:22:52 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 19 18:40:22 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 19 18:40:22 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 19 18:40:22 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 19 18:40:22 Trading-Agent systemd[1]: trading-bot.service: Consumed 8min 53.440s CPU time, 124.3M memory peak, 0B memory swap peak.
Dec 19 18:40:22 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 19 18:40:23 Trading-Agent python[2708947]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 19 18:40:24 Trading-Agent python[2708947]: [firebase] connesso (Firestore + RTDB)
Dec 19 18:40:25 Trading-Agent python[2708947]: [main] avvio bot @ 2026-12-19T18:40:25.548763+00:00 DRY_RUN=True
Dec 19 18:40:28 Trading-Agent python[2708947]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 19 18:40:28 Trading-Agent python[2708947]: [main] versione dell'avvio: commit 393af7232, config a3508539a199
Dec 19 18:40:28 Trading-Agent python[2708947]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 19 18:40:28 Trading-Agent python[2708947]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 19 18:40:28 Trading-Agent python[2708947]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 19 18:40:28 Trading-Agent python[2708947]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 18:40:29 Trading-Agent python[2708947]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 19 18:40:29 Trading-Agent python[2708947]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 19 18:44:17 Trading-Agent python[2708947]: [paper_g1t] prova a secco: universo 100, long 20, short 20
Dec 19 18:48:04 Trading-Agent python[2708947]: [paper_g1tm] prova a secco: universo 100, long 20, short 20
Dec 19 19:40:57 Trading-Agent python[2708947]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 20:41:00 Trading-Agent python[2708947]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 20:48:43 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 19 20:48:43 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 19 20:48:43 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 19 20:48:43 Trading-Agent systemd[1]: trading-bot.service: Consumed 1min 1.450s CPU time.
Dec 19 20:48:43 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 19 20:48:44 Trading-Agent python[2714663]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 19 20:48:45 Trading-Agent python[2714663]: [firebase] connesso (Firestore + RTDB)
Dec 19 20:48:46 Trading-Agent python[2714663]: [main] avvio bot @ 2026-12-19T20:48:46.311769+00:00 DRY_RUN=True
Dec 19 20:48:48 Trading-Agent python[2714663]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 19 20:48:49 Trading-Agent python[2714663]: [main] versione dell'avvio: commit 7f90de5be, config a3508539a199
Dec 19 20:48:49 Trading-Agent python[2714663]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 19 20:48:49 Trading-Agent python[2714663]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 19 20:48:49 Trading-Agent python[2714663]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 19 20:48:49 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 20:48:49 Trading-Agent python[2714663]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 19 20:48:49 Trading-Agent python[2714663]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 19 20:52:40 Trading-Agent python[2714663]: [paper_g1t] prova a secco: universo 100, long 20, short 20
Dec 19 20:56:27 Trading-Agent python[2714663]: [paper_g1tm] prova a secco: universo 100, long 20, short 20
Dec 19 21:00:16 Trading-Agent python[2714663]: [paper_f5t] prova a secco: universo 100, long 20, short 20
Dec 19 21:49:12 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 22:49:26 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 19 23:49:45 Trading-Agent python[2714663]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 20 00:09:11 Trading-Agent python[2714663]: [paper_g1] ribilancio del 2026-12-20: universo 100, long 30, short 25, costo 0.71, equity 11100.37; prezzi letti alle 00:08:50, ordini limite dalle 00:09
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
```
