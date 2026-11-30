# 0792-30nov-log-ribilancio-1000.req

_eseguito: 2026-11-30 04:21 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Nov 27 13:10:59 Trading-Agent python[1171922]: [main] versione dell'avvio: commit 2e2b7dc5, config a3508539a199
Nov 27 13:10:59 Trading-Agent python[1171922]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Nov 27 13:10:59 Trading-Agent python[1171922]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Nov 27 13:10:59 Trading-Agent python[1171922]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Nov 27 13:10:59 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 13:10:59 Trading-Agent python[1171922]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Nov 27 13:11:00 Trading-Agent python[1171922]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Nov 27 13:57:17 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 14:11:01 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 14:57:43 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 15:11:27 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 15:58:09 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 16:11:54 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 16:58:37 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 17:12:19 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 17:59:02 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 18:12:44 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 18:59:23 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 19:13:04 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 19:59:46 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 20:13:28 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 21:00:11 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 21:13:51 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 22:00:32 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 22:14:12 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 27 23:00:52 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 27 23:14:31 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 00:01:15 Trading-Agent python[1171922]: [demo_binance] posizioni diverse da quelle volute: ['LITUSDT']
Nov 28 00:09:36 Trading-Agent python[1171922]: [paper_g1] ribilancio del 2026-11-28: universo 100, long 29, short 29, costo 0.49, equity 11156.22; prezzi letti alle 00:09:14, ordini limite dalle 00:10
Nov 28 00:09:51 Trading-Agent python[1171922]: [demo_binance] decisione G1 del 2026-11-28: 10 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (EVAAUSDT, LITUSDT, PIEVERSEUSDT, UAIUSDT)
Nov 28 00:14:07 Trading-Agent python[1171922]: [paper_g11] ribilancio del 2026-11-28: universo 100, long 29, short 26, costo 0.87, equity 11234.63; prezzi letti alle 00:13:47, ordini limite dalle 00:14
Nov 28 00:18:30 Trading-Agent python[1171922]: [paper_g1n] ribilancio del 2026-11-28: universo 100, long 29, short 29, costo 0.51, equity 11469.04; prezzi letti alle 00:18:07, ordini limite dalle 00:19
Nov 28 00:19:01 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 01:11:28 Trading-Agent python[1171922]: [paper_g1] ordini limite del 2026-11-28: 56 eseguiti su 59, costo 2.05 (tutto a mercato 1.71)
Nov 28 01:14:24 Trading-Agent python[1171922]: [paper_g11] ordini limite del 2026-11-28: 57 eseguiti su 58, costo 4.75 (tutto a mercato 3.04)
Nov 28 01:19:22 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 01:19:45 Trading-Agent python[1171922]: [paper_g1n] ordini limite del 2026-11-28: 56 eseguiti su 59, costo 3.21 (tutto a mercato 1.78)
Nov 28 02:19:38 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 03:20:02 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 04:20:22 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 05:20:46 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 06:21:06 Trading-Agent python[1171922]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 06:33:40 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Nov 28 06:33:40 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Nov 28 06:33:40 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Nov 28 06:33:40 Trading-Agent systemd[1]: trading-bot.service: Consumed 4min 55.046s CPU time, 155.6M memory peak, 0B memory swap peak.
Nov 28 06:33:40 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Nov 28 06:33:41 Trading-Agent python[1223742]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Nov 28 06:33:42 Trading-Agent python[1223742]: [firebase] connesso (Firestore + RTDB)
Nov 28 06:33:43 Trading-Agent python[1223742]: [main] avvio bot @ 2026-11-28T06:33:43.796556+00:00 DRY_RUN=True
Nov 28 06:33:46 Trading-Agent python[1223742]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Nov 28 06:33:46 Trading-Agent python[1223742]: [main] versione dell'avvio: commit a107ac29, config a3508539a199
Nov 28 06:33:46 Trading-Agent python[1223742]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Nov 28 06:33:46 Trading-Agent python[1223742]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Nov 28 06:33:46 Trading-Agent python[1223742]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Nov 28 06:33:46 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 06:33:47 Trading-Agent python[1223742]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Nov 28 06:33:47 Trading-Agent python[1223742]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Nov 28 06:33:47 Trading-Agent python[1223742]: [demo_binance] massimo dello stop ripreso da Firebase: 1,070.46 (nel file: 1070.4583607200002)
Nov 28 07:34:05 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 08:34:26 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 09:34:46 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 10:35:07 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 11:35:31 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 12:35:55 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 13:36:17 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 14:36:41 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 15:37:05 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 16:37:27 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 17:37:50 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 18:38:11 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 19:38:33 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 20:38:55 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 21:39:17 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 22:39:37 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 28 23:39:58 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 00:09:33 Trading-Agent python[1223742]: [paper_g1] ribilancio del 2026-11-29: universo 100, long 29, short 28, costo 0.67, equity 11343.14; prezzi letti alle 00:09:12, ordini limite dalle 00:10
Nov 29 00:09:59 Trading-Agent python[1223742]: [demo_binance] decisione G1 del 2026-11-29: 25 ordini limite sul conto, 0 rifiutati, 3 saltati perché non disponibili sul demo (EVAAUSDT, PIEVERSEUSDT, UAIUSDT)
Nov 29 00:14:16 Trading-Agent python[1223742]: [paper_g11] ribilancio del 2026-11-29: universo 100, long 29, short 25, costo 0.75, equity 11464.40; prezzi letti alle 00:13:55, ordini limite dalle 00:14
Nov 29 00:18:31 Trading-Agent python[1223742]: [paper_g1n] ribilancio del 2026-11-29: universo 100, long 29, short 28, costo 0.70, equity 11669.05; prezzi letti alle 00:18:09, ordini limite dalle 00:19
Nov 29 00:39:59 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 01:11:37 Trading-Agent python[1223742]: [paper_g1] ordini limite del 2026-11-29: 52 eseguiti su 58, costo 3.01 (tutto a mercato 2.33)
Nov 29 01:14:31 Trading-Agent python[1223742]: [paper_g11] ordini limite del 2026-11-29: 54 eseguiti su 55, costo 1.91 (tutto a mercato 2.61)
Nov 29 01:19:53 Trading-Agent python[1223742]: [paper_g1n] ordini limite del 2026-11-29: 55 eseguiti su 58, costo 1.40 (tutto a mercato 2.44)
Nov 29 01:40:16 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 02:40:33 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 03:40:52 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 04:41:09 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 05:41:25 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Nov 29 06:41:46 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 07:42:07 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 08:42:26 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 09:42:49 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 10:43:11 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 11:43:31 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 12:43:51 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 13:44:12 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 14:44:35 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 15:44:43 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 16:45:08 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 17:45:32 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 18:45:57 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 19:46:18 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 20:46:38 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 21:47:01 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 22:47:22 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 29 23:47:45 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 30 00:09:19 Trading-Agent python[1223742]: [paper_f5] ribilancio del 2026-11-30: universo 100, long 27, short 25, costo 2.38, equity 11454.45; prezzi letti alle 00:08:55, ordini limite dalle 00:09
Nov 30 00:13:37 Trading-Agent python[1223742]: [paper_g1] ribilancio del 2026-11-30: universo 100, long 26, short 26, costo 1.16, equity 10963.08; prezzi letti alle 00:13:14, ordini limite dalle 00:14
Nov 30 00:14:11 Trading-Agent python[1223742]: [demo_binance] decisione G1 del 2026-11-30: 31 ordini limite sul conto, 0 rifiutati, 3 saltati perché non disponibili sul demo (EVAAUSDT, PIEVERSEUSDT, UAIUSDT)
Nov 30 00:18:27 Trading-Agent python[1223742]: [paper_g11] ribilancio del 2026-11-30: universo 100, long 27, short 26, costo 1.01, equity 10989.17; prezzi letti alle 00:18:07, ordini limite dalle 00:19
Nov 30 00:22:48 Trading-Agent python[1223742]: [paper_g1n] ribilancio del 2026-11-30: universo 100, long 26, short 26, costo 1.21, equity 11258.57; prezzi letti alle 00:22:27, ordini limite dalle 00:23
Nov 30 00:47:56 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 30 01:09:38 Trading-Agent python[1223742]: [paper_f5] ordini limite del 2026-11-30: 62 eseguiti su 62, costo 2.38 (tutto a mercato 8.33)
Nov 30 01:14:25 Trading-Agent python[1223742]: [paper_g1] ordini limite del 2026-11-30: 56 eseguiti su 59, costo 1.41 (tutto a mercato 4.07)
Nov 30 01:20:05 Trading-Agent python[1223742]: [paper_g11] ordini limite del 2026-11-30: 57 eseguiti su 58, costo 1.05 (tutto a mercato 3.52)
Nov 30 01:23:31 Trading-Agent python[1223742]: [paper_g1n] ordini limite del 2026-11-30: 54 eseguiti su 59, costo 2.22 (tutto a mercato 4.23)
Nov 30 01:48:07 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 30 02:48:18 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Nov 30 03:48:31 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
```
