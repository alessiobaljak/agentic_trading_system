# 0874-24dic-log-ribilancio.req

_eseguito: 2026-12-24 04:22 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 21 07:56:12 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 08:56:32 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 09:56:46 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 10:56:59 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 11:57:14 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 21 12:57:30 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 13:57:46 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 14:58:00 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 15:58:14 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 16:58:28 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 17:58:45 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 18:58:59 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 19:59:15 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 20:59:30 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 21:59:52 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 21 23:00:08 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 00:00:21 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 00:09:15 Trading-Agent python[2767024]: [paper_g1] ribilancio del 2026-12-22: universo 100, long 31, short 29, costo 0.70, equity 10902.59; prezzi letti alle 00:08:53, ordini limite dalle 00:09
Dec 22 00:09:26 Trading-Agent python[2767024]: [demo_binance] decisione G1 del 2026-12-22: 8 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 22 00:09:36 Trading-Agent python[2767024]: [paper_g1t] ribilancio del 2026-12-22: universo 100, long 31, short 29, costo 5.00, equity 9901.51; prezzi letti alle 00:09:26, ordini limite dalle 00:10
Dec 22 00:09:59 Trading-Agent python[2767024]: [paper_g1tm] ribilancio del 2026-12-22: universo 100, long 31, short 29, costo 1.65, equity 9812.19; prezzi letti alle 00:09:37, ordini limite dalle 00:10
Dec 22 00:14:13 Trading-Agent python[2767024]: [paper_g11] ribilancio del 2026-12-22: universo 100, long 30, short 30, costo 1.39, equity 11674.65; prezzi letti alle 00:13:51, ordini limite dalle 00:14
Dec 22 00:18:25 Trading-Agent python[2767024]: [paper_g1n] ribilancio del 2026-12-22: universo 100, long 31, short 29, costo 0.71, equity 10866.96; prezzi letti alle 00:18:02, ordini limite dalle 00:19
Dec 22 01:00:56 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 01:09:28 Trading-Agent python[2767024]: [paper_g1] ordini limite del 2026-12-22: 60 eseguiti su 61, costo 0.97 (tutto a mercato 2.45)
Dec 22 01:11:21 Trading-Agent python[2767024]: [paper_g1t] ordini limite del 2026-12-22: 30 eseguiti su 31, costo 7.56 (tutto a mercato 17.50)
Dec 22 01:11:43 Trading-Agent python[2767024]: [paper_g1tm] ordini limite del 2026-12-22: 59 eseguiti su 61, costo 5.48 (tutto a mercato 5.78)
Dec 22 01:14:44 Trading-Agent python[2767024]: [paper_g11] ordini limite del 2026-12-22: 63 eseguiti su 63, costo 1.39 (tutto a mercato 4.87)
Dec 22 01:19:57 Trading-Agent python[2767024]: [paper_g1n] ordini limite del 2026-12-22: 59 eseguiti su 61, costo 5.56 (tutto a mercato 2.47)
Dec 22 02:01:05 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 03:01:16 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 04:01:31 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 05:01:47 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 06:02:00 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 07:02:14 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 08:02:28 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 09:02:42 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 10:02:58 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 11:03:14 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 12:03:31 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 13:03:51 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 14:04:08 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 15:04:25 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 16:04:49 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 17:05:08 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 18:05:28 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 19:05:47 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 20:06:09 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 21:06:25 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 22:06:43 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 22 23:07:04 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 00:09:31 Trading-Agent python[2767024]: [paper_g1] ribilancio del 2026-12-23: universo 100, long 32, short 28, costo 1.18, equity 11108.75; prezzi letti alle 00:09:09, ordini limite dalle 00:10
Dec 23 00:09:52 Trading-Agent python[2767024]: [demo_binance] decisione G1 del 2026-12-23: 20 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 23 00:10:01 Trading-Agent python[2767024]: [paper_g1t] ribilancio del 2026-12-23: universo 100, long 32, short 28, costo 6.30, equity 10313.01; prezzi letti alle 00:09:52, ordini limite dalle 00:10
Dec 23 00:10:25 Trading-Agent python[2767024]: [paper_g1tm] ribilancio del 2026-12-23: universo 100, long 32, short 28, costo 2.18, equity 10083.42; prezzi letti alle 00:10:02, ordini limite dalle 00:11
Dec 23 00:14:40 Trading-Agent python[2767024]: [paper_g11] ribilancio del 2026-12-23: universo 100, long 30, short 29, costo 0.99, equity 11992.17; prezzi letti alle 00:14:17, ordini limite dalle 00:15
Dec 23 00:18:54 Trading-Agent python[2767024]: [paper_g1n] ribilancio del 2026-12-23: universo 100, long 32, short 28, costo 1.11, equity 11122.22; prezzi letti alle 00:18:32, ordini limite dalle 00:19
Dec 23 00:19:26 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 01:11:51 Trading-Agent python[2767024]: [paper_g1] ordini limite del 2026-12-23: 62 eseguiti su 62, costo 1.18 (tutto a mercato 4.13)
Dec 23 01:12:06 Trading-Agent python[2767024]: [paper_g1t] ordini limite del 2026-12-23: 37 eseguiti su 37, costo 6.30 (tutto a mercato 22.05)
Dec 23 01:12:29 Trading-Agent python[2767024]: [paper_g1tm] ordini limite del 2026-12-23: 61 eseguiti su 62, costo 2.51 (tutto a mercato 7.62)
Dec 23 01:15:30 Trading-Agent python[2767024]: [paper_g11] ordini limite del 2026-12-23: 43 eseguiti su 61, costo 18.83 (tutto a mercato 3.46)
Dec 23 01:19:25 Trading-Agent python[2767024]: [paper_g1n] ordini limite del 2026-12-23: 43 eseguiti su 62, costo 19.97 (tutto a mercato 3.88)
Dec 23 01:19:55 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 02:20:17 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 03:20:34 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 04:20:55 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 05:21:17 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 06:21:36 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 07:21:51 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 08:22:14 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 09:22:32 Trading-Agent python[2767024]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 23 09:36:55 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 23 09:36:55 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 23 09:36:55 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 23 09:36:55 Trading-Agent systemd[1]: trading-bot.service: Consumed 24min 16.929s CPU time.
Dec 23 09:36:55 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 23 09:36:57 Trading-Agent python[2942031]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 23 09:36:57 Trading-Agent python[2942031]: [firebase] connesso (Firestore + RTDB)
Dec 23 09:36:58 Trading-Agent python[2942031]: [main] avvio bot @ 2026-12-23T09:36:58.957719+00:00 DRY_RUN=True
Dec 23 09:37:01 Trading-Agent python[2942031]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 23 09:37:02 Trading-Agent python[2942031]: [main] versione dell'avvio: commit 11ade9b58, config a3508539a199
Dec 23 09:37:02 Trading-Agent python[2942031]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 23 09:37:02 Trading-Agent python[2942031]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 23 09:37:02 Trading-Agent python[2942031]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 23 09:37:02 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 09:37:03 Trading-Agent python[2942031]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 23 09:37:03 Trading-Agent python[2942031]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 23 09:37:03 Trading-Agent python[2942031]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 23 10:37:24 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 11:37:44 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 12:38:04 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 13:38:25 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 14:11:44 Trading-Agent python[2942031]: [demo_binance_2] ora di Binance riletta: scarto -121 ms
Dec 23 14:38:54 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 15:39:19 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 16:39:41 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 17:40:03 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 18:40:25 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 19:40:46 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 20:41:07 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 21:41:30 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 22:28:43 Trading-Agent python[2942031]: [demo_binance_2] ora di Binance riletta: scarto -132 ms
Dec 23 22:41:35 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 23 23:41:56 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 00:09:40 Trading-Agent python[2942031]: [paper_g1] ribilancio del 2026-12-24: universo 100, long 32, short 26, costo 0.89, equity 10947.46; prezzi letti alle 00:09:16, ordini limite dalle 00:10
Dec 24 00:10:02 Trading-Agent python[2942031]: [demo_binance] decisione G1 del 2026-12-24: 23 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 24 00:10:15 Trading-Agent python[2942031]: [paper_g1t] ribilancio del 2026-12-24: universo 100, long 32, short 26, costo 1.50, equity 10332.43; prezzi letti alle 00:10:02, ordini limite dalle 00:11
Dec 24 00:10:43 Trading-Agent python[2942031]: [paper_g1tm] ribilancio del 2026-12-24: universo 100, long 32, short 26, costo 0.96, equity 9994.02; prezzi letti alle 00:10:15, ordini limite dalle 00:11
Dec 24 00:14:59 Trading-Agent python[2942031]: [paper_g11] ribilancio del 2026-12-24: universo 100, long 28, short 27, costo 1.49, equity 11730.81; prezzi letti alle 00:14:36, ordini limite dalle 00:15
Dec 24 00:19:19 Trading-Agent python[2942031]: [paper_g1n] ribilancio del 2026-12-24: universo 100, long 32, short 26, costo 0.85, equity 10941.78; prezzi letti alle 00:18:56, ordini limite dalle 00:19
Dec 24 00:42:01 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 01:10:22 Trading-Agent python[2942031]: [paper_g1] ordini limite del 2026-12-24: 52 eseguiti su 60, costo 4.66 (tutto a mercato 3.11)
Dec 24 01:11:27 Trading-Agent python[2942031]: [paper_g1tm] ordini limite del 2026-12-24: 56 eseguiti su 60, costo 2.17 (tutto a mercato 3.35)
Dec 24 01:12:55 Trading-Agent python[2942031]: [paper_g1t] ordini limite del 2026-12-24: 32 eseguiti su 35, costo 3.31 (tutto a mercato 5.23)
Dec 24 01:15:24 Trading-Agent python[2942031]: [paper_g11] ordini limite del 2026-12-24: 58 eseguiti su 60, costo 2.73 (tutto a mercato 5.22)
Dec 24 01:19:47 Trading-Agent python[2942031]: [paper_g1n] ordini limite del 2026-12-24: 60 eseguiti su 60, costo 0.85 (tutto a mercato 2.96)
Dec 24 01:42:26 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 02:42:38 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 03:42:50 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
