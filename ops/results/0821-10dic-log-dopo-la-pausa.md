# 0821-10dic-log-dopo-la-pausa.req

_eseguito: 2026-12-10 20:23 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 07 22:09:18 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 23:09:38 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 08 00:09:37 Trading-Agent python[1956707]: [paper_g1] ribilancio del 2026-12-08: universo 100, long 34, short 23, costo 2.42, equity 11149.38; prezzi letti alle 00:09:14, ordini limite dalle 00:10
Dec 08 00:10:22 Trading-Agent python[1956707]: [demo_binance] decisione G1 del 2026-12-08: 51 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 08 00:14:36 Trading-Agent python[1956707]: [paper_g11] ribilancio del 2026-12-08: universo 100, long 31, short 21, costo 3.22, equity 11306.67; prezzi letti alle 00:14:15, ordini limite dalle 00:15
Dec 08 00:18:51 Trading-Agent python[1956707]: [paper_g1n] ribilancio del 2026-12-08: universo 100, long 34, short 23, costo 2.39, equity 11168.47; prezzi letti alle 00:18:29, ordini limite dalle 00:19
Dec 08 00:19:23 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 08 01:11:54 Trading-Agent python[1956707]: [paper_g1] ordini limite del 2026-12-08: 55 eseguiti su 59, costo 5.23 (tutto a mercato 8.46)
Dec 08 01:16:13 Trading-Agent python[1956707]: [paper_g11] ordini limite del 2026-12-08: 56 eseguiti su 56, costo 3.22 (tutto a mercato 11.28)
Dec 08 01:19:40 Trading-Agent python[1956707]: [paper_g1n] ordini limite del 2026-12-08: 58 eseguiti su 59, costo 3.00 (tutto a mercato 8.38)
Dec 08 01:20:10 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 08 02:20:32 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 08 03:20:50 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 08 04:21:20 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 08 05:21:35 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 06:21:54 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 07:22:13 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 08:22:34 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 09:22:56 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 10:23:19 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 11:23:39 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 12:24:04 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 13:24:29 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 14:24:54 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 15:25:20 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 16:25:44 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 17:26:05 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 18:26:29 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 19:26:57 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 20:27:18 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 21:27:35 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 22:27:59 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 08 23:28:14 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 00:09:49 Trading-Agent python[1956707]: [paper_g1] ribilancio del 2026-12-09: universo 100, long 32, short 23, costo 0.52, equity 10838.57; prezzi letti alle 00:09:27, ordini limite dalle 00:10
Dec 09 00:10:03 Trading-Agent python[1956707]: [demo_binance] decisione G1 del 2026-12-09: 11 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 09 00:14:20 Trading-Agent python[1956707]: [paper_g11] ribilancio del 2026-12-09: universo 100, long 30, short 21, costo 0.58, equity 10914.78; prezzi letti alle 00:14:00, ordini limite dalle 00:15
Dec 09 00:18:44 Trading-Agent python[1956707]: [paper_g1n] ribilancio del 2026-12-09: universo 100, long 32, short 23, costo 0.51, equity 10862.43; prezzi letti alle 00:18:21, ordini limite dalle 00:19
Dec 09 00:28:27 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 01:10:32 Trading-Agent python[1956707]: [paper_g1] ordini limite del 2026-12-09: 53 eseguiti su 57, costo 1.70 (tutto a mercato 1.83)
Dec 09 01:15:56 Trading-Agent python[1956707]: [paper_g11] ordini limite del 2026-12-09: 51 eseguiti su 52, costo 1.61 (tutto a mercato 2.03)
Dec 09 01:19:21 Trading-Agent python[1956707]: [paper_g1n] ordini limite del 2026-12-09: 56 eseguiti su 57, costo 0.63 (tutto a mercato 1.80)
Dec 09 01:28:32 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 02:28:48 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 03:29:10 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 04:29:10 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 05:29:24 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 06:29:39 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 07:29:55 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 08:30:11 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 09:30:28 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 10:30:47 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 11:31:04 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 12:31:26 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 13:31:43 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 14:32:05 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 15:32:25 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 16:32:44 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 17:33:05 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 18:33:25 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 19:33:49 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 20:34:08 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 21:34:24 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 22:34:41 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 09 23:35:00 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 00:09:20 Trading-Agent python[1956707]: [paper_g1] ribilancio del 2026-12-10: universo 100, long 31, short 23, costo 0.99, equity 10795.93; prezzi letti alle 00:08:59, ordini limite dalle 00:09
Dec 10 00:09:47 Trading-Agent python[1956707]: [demo_binance] decisione G1 del 2026-12-10: 28 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 10 00:14:00 Trading-Agent python[1956707]: [paper_g11] ribilancio del 2026-12-10: universo 100, long 31, short 22, costo 0.69, equity 10982.91; prezzi letti alle 00:13:41, ordini limite dalle 00:14
Dec 10 00:18:14 Trading-Agent python[1956707]: [paper_g1n] ribilancio del 2026-12-10: universo 100, long 31, short 23, costo 0.85, equity 10805.69; prezzi letti alle 00:17:53, ordini limite dalle 00:18
Dec 10 00:35:07 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 01:09:30 Trading-Agent python[1956707]: [paper_g1] ordini limite del 2026-12-10: 53 eseguiti su 56, costo 2.18 (tutto a mercato 3.47)
Dec 10 01:14:45 Trading-Agent python[1956707]: [paper_g11] ordini limite del 2026-12-10: 49 eseguiti su 53, costo 1.49 (tutto a mercato 2.42)
Dec 10 01:18:34 Trading-Agent python[1956707]: [paper_g1n] ordini limite del 2026-12-10: 54 eseguiti su 56, costo 1.68 (tutto a mercato 2.98)
Dec 10 01:35:24 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 02:35:40 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 03:35:53 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 04:35:55 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 05:36:10 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 10 06:16:38 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 10 06:16:38 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 10 06:16:38 Trading-Agent systemd[1]: trading-bot.service: Consumed 17min 39.965s CPU time, 167.4M memory peak, 0B memory swap peak.
Dec 10 06:16:38 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 10 06:16:40 Trading-Agent python[2117373]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 10 06:16:40 Trading-Agent python[2117373]: [firebase] connesso (Firestore + RTDB)
Dec 10 06:16:42 Trading-Agent python[2117373]: [main] avvio bot @ 2026-12-10T06:16:42.135699+00:00 DRY_RUN=True
Dec 10 06:16:44 Trading-Agent python[2117373]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 10 06:16:44 Trading-Agent python[2117373]: [main] versione dell'avvio: commit 8ca9ad2e, config a3508539a199
Dec 10 06:16:45 Trading-Agent python[2117373]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 10 06:16:45 Trading-Agent python[2117373]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 10 06:16:45 Trading-Agent python[2117373]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 10 06:16:45 Trading-Agent python[2117373]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 06:16:45 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 10 06:16:45 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 10 06:16:45 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 10 06:16:45 Trading-Agent systemd[1]: trading-bot.service: Consumed 6.628s CPU time, 119.2M memory peak, 0B memory swap peak.
Dec 10 06:16:45 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 10 06:16:47 Trading-Agent python[2117606]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 10 06:16:47 Trading-Agent python[2117606]: [firebase] connesso (Firestore + RTDB)
Dec 10 06:16:48 Trading-Agent python[2117606]: [main] avvio bot @ 2026-12-10T06:16:48.830078+00:00 DRY_RUN=True
Dec 10 06:16:51 Trading-Agent python[2117606]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 10 06:16:51 Trading-Agent python[2117606]: [main] versione dell'avvio: commit 8ca9ad2e, config a3508539a199
Dec 10 06:16:51 Trading-Agent python[2117606]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 10 06:16:51 Trading-Agent python[2117606]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 10 06:16:51 Trading-Agent python[2117606]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 10 06:16:51 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 06:16:52 Trading-Agent python[2117606]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 10 06:16:52 Trading-Agent python[2117606]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 10 07:17:07 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 08:17:23 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 09:17:40 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 10:17:57 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 11:18:17 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 12:18:37 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 13:18:55 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 14:19:14 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 15:19:38 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 16:19:59 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 17:20:22 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 18:20:42 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 19:21:01 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 20:21:22 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
