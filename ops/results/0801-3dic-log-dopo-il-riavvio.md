# 0801-3dic-log-dopo-il-riavvio.req

_eseguito: 2026-12-03 08:40 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 01 00:53:54 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 01:10:26 Trading-Agent python[1223742]: [paper_g1] ordini limite del 2026-12-01: 48 eseguiti su 54, costo 2.65 (tutto a mercato 3.32)
Dec 01 01:15:57 Trading-Agent python[1223742]: [paper_g11] ordini limite del 2026-12-01: 50 eseguiti su 55, costo 1.61 (tutto a mercato 2.64)
Dec 01 01:19:22 Trading-Agent python[1223742]: [paper_g1n] ordini limite del 2026-12-01: 48 eseguiti su 54, costo 6.64 (tutto a mercato 3.18)
Dec 01 01:54:01 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 02:54:12 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 03:54:24 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 04:54:39 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 05:54:50 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 06:55:05 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 07:55:16 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 08:55:30 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 09:55:47 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 10:56:05 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 11:56:20 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 12:56:39 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 13:56:55 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 14:57:14 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 15:57:31 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 16:57:49 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 17:58:06 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 18:58:25 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 19:58:40 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 20:59:10 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 21:59:31 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 01 22:59:47 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 00:00:03 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 00:09:25 Trading-Agent python[1223742]: [paper_g1] ribilancio del 2026-12-02: universo 100, long 29, short 26, costo 0.43, equity 10891.19; prezzi letti alle 00:09:05, ordini limite dalle 00:10
Dec 02 00:09:41 Trading-Agent python[1223742]: [demo_binance] decisione G1 del 2026-12-02: 12 ordini limite sul conto, 0 rifiutati, 3 saltati perché non disponibili sul demo (EVAAUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 02 00:13:55 Trading-Agent python[1223742]: [paper_g11] ribilancio del 2026-12-02: universo 100, long 26, short 27, costo 0.42, equity 10934.04; prezzi letti alle 00:13:34, ordini limite dalle 00:14
Dec 02 00:18:12 Trading-Agent python[1223742]: [paper_g1n] ribilancio del 2026-12-02: universo 100, long 29, short 26, costo 0.46, equity 11197.07; prezzi letti alle 00:17:51, ordini limite dalle 00:18
Dec 02 01:00:33 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 01:11:07 Trading-Agent python[1223742]: [paper_g1] ordini limite del 2026-12-02: 52 eseguiti su 55, costo 0.86 (tutto a mercato 1.52)
Dec 02 01:14:32 Trading-Agent python[1223742]: [paper_g11] ordini limite del 2026-12-02: 54 eseguiti su 55, costo 3.41 (tutto a mercato 1.47)
Dec 02 01:18:50 Trading-Agent python[1223742]: [paper_g1n] ordini limite del 2026-12-02: 54 eseguiti su 55, costo 0.78 (tutto a mercato 1.62)
Dec 02 02:00:39 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 03:00:57 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 04:01:13 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 05:01:26 Trading-Agent python[1223742]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 02 06:00:42 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 02 06:00:42 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 02 06:00:42 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 02 06:00:42 Trading-Agent systemd[1]: trading-bot.service: Consumed 22min 56.700s CPU time, 172.1M memory peak, 0B memory swap peak.
Dec 02 06:00:42 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 02 06:00:43 Trading-Agent python[1553797]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 02 06:00:44 Trading-Agent python[1553797]: [firebase] connesso (Firestore + RTDB)
Dec 02 06:00:45 Trading-Agent python[1553797]: [main] avvio bot @ 2026-12-02T06:00:45.416433+00:00 DRY_RUN=True
Dec 02 06:00:48 Trading-Agent python[1553797]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 02 06:00:48 Trading-Agent python[1553797]: [main] versione dell'avvio: commit 1ad9dc24, config a3508539a199
Dec 02 06:00:48 Trading-Agent python[1553797]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 02 06:00:48 Trading-Agent python[1553797]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 02 06:00:48 Trading-Agent python[1553797]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 02 06:00:48 Trading-Agent python[1553797]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 02 06:00:49 Trading-Agent python[1553797]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 02 06:00:49 Trading-Agent python[1553797]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 02 06:01:13 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 02 06:01:13 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 02 06:01:13 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 02 06:01:13 Trading-Agent systemd[1]: trading-bot.service: Consumed 6.534s CPU time, 119.1M memory peak, 0B memory swap peak.
Dec 02 06:01:13 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 02 06:01:14 Trading-Agent python[1554702]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 02 06:01:15 Trading-Agent python[1554702]: [firebase] connesso (Firestore + RTDB)
Dec 02 06:01:16 Trading-Agent python[1554702]: [main] avvio bot @ 2026-12-02T06:01:16.550925+00:00 DRY_RUN=True
Dec 02 06:01:19 Trading-Agent python[1554702]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 02 06:01:19 Trading-Agent python[1554702]: [main] versione dell'avvio: commit 1ad9dc24, config a3508539a199
Dec 02 06:01:19 Trading-Agent python[1554702]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 02 06:01:19 Trading-Agent python[1554702]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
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
```
