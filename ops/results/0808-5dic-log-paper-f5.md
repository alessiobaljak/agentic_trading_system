# 0808-5dic-log-paper-f5.req

_eseguito: 2026-12-05 00:24 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 02 06:01:19 Trading-Agent python[1554702]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 02 06:01:19 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 06:01:20 Trading-Agent python[1554702]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 02 06:01:20 Trading-Agent python[1554702]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 02 07:01:36 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 08:01:52 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 09:02:12 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 10:02:29 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 11:02:52 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 12:03:10 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 13:03:30 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 14:03:52 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 15:04:11 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 16:04:32 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 17:04:52 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 18:05:13 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 19:05:34 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 20:05:58 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 21:06:17 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 22:06:35 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 23:06:53 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 00:09:22 Trading-Agent python[1554702]: [paper_g1] ribilancio del 2026-12-03: universo 100, long 28, short 27, costo 0.22, equity 10799.19; prezzi letti alle 00:09:01, ordini limite dalle 00:10
Dec 03 00:09:33 Trading-Agent python[1554702]: [demo_binance] decisione G1 del 2026-12-03: 6 ordini limite sul conto, 0 rifiutati, 3 saltati perché non disponibili sul demo (EVAAUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 03 00:13:48 Trading-Agent python[1554702]: [paper_g11] ribilancio del 2026-12-03: universo 100, long 28, short 27, costo 0.36, equity 10863.74; prezzi letti alle 00:13:28, ordini limite dalle 00:14
Dec 03 00:18:01 Trading-Agent python[1554702]: [paper_g1n] ribilancio del 2026-12-03: universo 100, long 28, short 27, costo 0.24, equity 11090.52; prezzi letti alle 00:17:41, ordini limite dalle 00:18
Dec 03 00:18:32 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 01:10:50 Trading-Agent python[1554702]: [paper_g1] ordini limite del 2026-12-03: 54 eseguiti su 56, costo 0.42 (tutto a mercato 0.76)
Dec 03 01:15:06 Trading-Agent python[1554702]: [paper_g11] ordini limite del 2026-12-03: 55 eseguiti su 55, costo 0.36 (tutto a mercato 1.25)
Dec 03 01:18:31 Trading-Agent python[1554702]: [paper_g1n] ordini limite del 2026-12-03: 55 eseguiti su 56, costo 0.26 (tutto a mercato 0.85)
Dec 03 01:19:01 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 02:19:20 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 03:19:37 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 04:19:55 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 05:20:12 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 06:20:32 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 03 07:20:50 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 03 08:21:13 Trading-Agent python[1554702]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 03 08:39:01 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 03 08:39:01 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 03 08:39:01 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 03 08:39:01 Trading-Agent systemd[1]: trading-bot.service: Consumed 6min 45.590s CPU time.
Dec 03 08:39:01 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 03 08:39:03 Trading-Agent python[1673517]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 03 08:39:03 Trading-Agent python[1673517]: [firebase] connesso (Firestore + RTDB)
Dec 03 08:39:05 Trading-Agent python[1673517]: [main] avvio bot @ 2026-12-03T08:39:05.107539+00:00 DRY_RUN=True
Dec 03 08:39:07 Trading-Agent python[1673517]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 03 08:39:07 Trading-Agent python[1673517]: [main] versione dell'avvio: commit d4ce6c0a, config a3508539a199
Dec 03 08:39:07 Trading-Agent python[1673517]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 03 08:39:07 Trading-Agent python[1673517]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 03 08:39:07 Trading-Agent python[1673517]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 03 08:39:08 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 08:39:08 Trading-Agent python[1673517]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 03 08:39:08 Trading-Agent python[1673517]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 03 09:39:29 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 10:39:50 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 11:40:09 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 12:40:33 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 13:40:56 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 14:41:22 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 15:41:45 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 16:42:10 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 17:42:30 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 18:42:55 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 19:43:16 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 20:43:37 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 21:44:01 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 22:44:20 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 03 23:44:37 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 00:09:30 Trading-Agent python[1673517]: [paper_g1] ribilancio del 2026-12-04: universo 100, long 31, short 26, costo 0.47, equity 11112.58; prezzi letti alle 00:09:08, ordini limite dalle 00:10
Dec 04 00:09:48 Trading-Agent python[1673517]: [demo_binance] decisione G1 del 2026-12-04: 11 ordini limite sul conto, 0 rifiutati, 2 saltati perché non disponibili sul demo (PIEVERSEUSDT, UAIUSDT)
Dec 04 00:14:04 Trading-Agent python[1673517]: [paper_g11] ribilancio del 2026-12-04: universo 100, long 27, short 27, costo 0.59, equity 11160.91; prezzi letti alle 00:13:43, ordini limite dalle 00:14
Dec 04 00:18:26 Trading-Agent python[1673517]: [paper_g1n] ribilancio del 2026-12-04: universo 100, long 31, short 26, costo 0.53, equity 11357.23; prezzi letti alle 00:18:04, ordini limite dalle 00:19
Dec 04 00:44:50 Trading-Agent python[1673517]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 01:11:23 Trading-Agent python[1673517]: [paper_g1] ordini limite del 2026-12-04: 54 eseguiti su 57, costo 1.73 (tutto a mercato 1.65)
Dec 04 01:14:49 Trading-Agent python[1673517]: [paper_g11] ordini limite del 2026-12-04: 57 eseguiti su 57, costo 0.59 (tutto a mercato 2.05)
Dec 04 01:16:37 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 04 01:16:37 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 04 01:16:37 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 04 01:16:37 Trading-Agent systemd[1]: trading-bot.service: Consumed 4min 20.270s CPU time.
Dec 04 01:16:37 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 04 01:16:39 Trading-Agent python[1745388]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 04 01:16:39 Trading-Agent python[1745388]: [firebase] connesso (Firestore + RTDB)
Dec 04 01:16:41 Trading-Agent python[1745388]: [main] avvio bot @ 2026-12-04T01:16:41.109199+00:00 DRY_RUN=True
Dec 04 01:16:43 Trading-Agent python[1745388]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 04 01:16:44 Trading-Agent python[1745388]: [main] versione dell'avvio: commit afa7c947, config a3508539a199
Dec 04 01:16:44 Trading-Agent python[1745388]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 04 01:16:44 Trading-Agent python[1745388]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 04 01:16:44 Trading-Agent python[1745388]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 04 01:16:44 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 01:16:44 Trading-Agent python[1745388]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 04 01:16:44 Trading-Agent python[1745388]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 04 01:19:39 Trading-Agent python[1745388]: [paper_g1n] ordini limite del 2026-12-04: 56 eseguiti su 57, costo 1.03 (tutto a mercato 1.86)
Dec 04 02:16:55 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 03:17:18 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 04:17:38 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 05:17:57 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 06:18:18 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 07:18:35 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 08:18:55 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 09:19:19 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 10:19:40 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 11:20:04 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 12:20:30 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 13:20:57 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 13:58:45 Trading-Agent python[1745388]: [paper_eventi] evento E4 BULLAUSDT: intervallo 1 ore, funding positivo
Dec 04 14:21:25 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 15:21:51 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 16:22:17 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 17:22:40 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 18:23:01 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 19:23:30 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 20:23:53 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 21:24:14 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 22:24:32 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 04 23:24:56 Trading-Agent python[1745388]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 00:09:52 Trading-Agent python[1745388]: [paper_g1] ribilancio del 2026-12-05: universo 100, long 32, short 26, costo 0.94, equity 11213.18; prezzi letti alle 00:09:29, ordini limite dalle 00:10
Dec 05 00:10:28 Trading-Agent python[1745388]: [demo_binance] decisione G1 del 2026-12-05: 35 ordini limite sul conto, 0 rifiutati, 2 saltati perché non disponibili sul demo (PIEVERSEUSDT, UAIUSDT)
Dec 05 00:15:09 Trading-Agent python[1745388]: [paper_g11] ribilancio del 2026-12-05: universo 100, long 26, short 26, costo 1.55, equity 11365.21; prezzi letti alle 00:14:37, ordini limite dalle 00:15
Dec 05 00:19:58 Trading-Agent python[1745388]: [paper_g1n] ribilancio del 2026-12-05: universo 100, long 32, short 26, costo 0.90, equity 11275.30; prezzi letti alle 00:19:36, ordini limite dalle 00:20
Dec 05 00:19:59 Trading-Agent python[1745388]: [paper_eventi] aperta E4-BULLAUSDT-20261205: short a 0.05800368, long BTC a 45435.4660787
```
