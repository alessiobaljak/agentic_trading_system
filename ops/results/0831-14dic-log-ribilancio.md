# 0831-14dic-log-ribilancio.req

_eseguito: 2026-12-14 04:20 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 11 00:18:03 Trading-Agent python[2117606]: [paper_g1n] ribilancio del 2026-12-11: universo 100, long 31, short 24, costo 0.32, equity 10887.75; prezzi letti alle 00:17:43, ordini limite dalle 00:18
Dec 11 00:22:40 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 01:09:48 Trading-Agent python[2117606]: [paper_g1] ordini limite del 2026-12-11: 55 eseguiti su 55, costo 0.32 (tutto a mercato 1.11)
Dec 11 01:15:12 Trading-Agent python[2117606]: [paper_g11] ordini limite del 2026-12-11: 55 eseguiti su 56, costo 7.64 (tutto a mercato 3.11)
Dec 11 01:18:36 Trading-Agent python[2117606]: [paper_g1n] ordini limite del 2026-12-11: 55 eseguiti su 55, costo 0.32 (tutto a mercato 1.12)
Dec 11 01:22:41 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 02:22:56 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 03:23:14 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 04:23:35 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 05:23:53 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 06:24:09 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 07:24:28 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 08:24:44 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 09:25:04 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 10:25:21 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 11:25:41 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 12:26:00 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 13:26:21 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 14:26:44 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 15:27:14 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 16:27:44 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 17:28:13 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 18:28:40 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 19:29:06 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 20:29:31 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 21:29:58 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 22:30:24 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 11 23:30:49 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 00:09:26 Trading-Agent python[2117606]: [paper_g1] ribilancio del 2026-12-12: universo 100, long 31, short 25, costo 0.50, equity 11131.66; prezzi letti alle 00:09:04, ordini limite dalle 00:10
Dec 12 00:09:41 Trading-Agent python[2117606]: [demo_binance] decisione G1 del 2026-12-12: 11 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 12 00:14:03 Trading-Agent python[2117606]: [paper_g11] ribilancio del 2026-12-12: universo 100, long 30, short 22, costo 1.03, equity 11112.07; prezzi letti alle 00:13:42, ordini limite dalle 00:14
Dec 12 00:18:26 Trading-Agent python[2117606]: [paper_g1n] ribilancio del 2026-12-12: universo 100, long 31, short 25, costo 0.48, equity 11191.51; prezzi letti alle 00:18:04, ordini limite dalle 00:19
Dec 12 00:18:27 Trading-Agent python[2117606]: [paper_eventi] chiusa E4-BULLAUSDT-20261205 (tempo): +101.05% (+521.10 $)
Dec 12 00:31:14 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 01:11:20 Trading-Agent python[2117606]: [paper_g1] ordini limite del 2026-12-12: 43 eseguiti su 56, costo 3.60 (tutto a mercato 1.74)
Dec 12 01:14:46 Trading-Agent python[2117606]: [paper_g11] ordini limite del 2026-12-12: 55 eseguiti su 56, costo 1.23 (tutto a mercato 3.61)
Dec 12 01:19:35 Trading-Agent python[2117606]: [paper_g1n] ordini limite del 2026-12-12: 54 eseguiti su 56, costo 2.42 (tutto a mercato 1.69)
Dec 12 01:31:20 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 02:31:41 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 03:32:05 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 04:32:22 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 05:32:39 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 06:33:00 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 07:33:18 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 08:33:38 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 09:33:56 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 10:34:14 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 11:34:33 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 12:34:55 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 13:35:14 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 14:35:34 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 15:35:57 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 16:36:19 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 17:36:38 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 18:37:02 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 19:37:24 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 20:37:43 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 21:38:03 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 22:38:20 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 12 23:38:37 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 00:09:20 Trading-Agent python[2117606]: [paper_g1] ribilancio del 2026-12-13: universo 100, long 31, short 25, costo 0.32, equity 10810.86; prezzi letti alle 00:08:59, ordini limite dalle 00:09
Dec 13 00:09:39 Trading-Agent python[2117606]: [demo_binance] decisione G1 del 2026-12-13: 17 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 13 00:13:58 Trading-Agent python[2117606]: [paper_g11] ribilancio del 2026-12-13: universo 100, long 28, short 24, costo 1.30, equity 10805.98; prezzi letti alle 00:13:38, ordini limite dalle 00:14
Dec 13 00:18:15 Trading-Agent python[2117606]: [paper_g1n] ribilancio del 2026-12-13: universo 100, long 31, short 25, costo 0.37, equity 10862.25; prezzi letti alle 00:17:54, ordini limite dalle 00:18
Dec 13 00:38:49 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 01:09:34 Trading-Agent python[2117606]: [paper_g1] ordini limite del 2026-12-13: 53 eseguiti su 56, costo 3.15 (tutto a mercato 1.13)
Dec 13 01:14:44 Trading-Agent python[2117606]: [paper_g11] ordini limite del 2026-12-13: 50 eseguiti su 55, costo 3.79 (tutto a mercato 4.55)
Dec 13 01:18:34 Trading-Agent python[2117606]: [paper_g1n] ordini limite del 2026-12-13: 55 eseguiti su 56, costo 0.79 (tutto a mercato 1.30)
Dec 13 01:39:07 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 02:39:24 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 03:39:43 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 04:40:00 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 05:40:19 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 13 06:27:15 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 13 06:27:15 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 13 06:27:15 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 13 06:27:15 Trading-Agent systemd[1]: trading-bot.service: Consumed 17min 58.894s CPU time, 166.4M memory peak, 0B memory swap peak.
Dec 13 06:27:15 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 13 06:27:17 Trading-Agent python[2308746]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 13 06:27:17 Trading-Agent python[2308746]: [firebase] connesso (Firestore + RTDB)
Dec 13 06:27:19 Trading-Agent python[2308746]: [main] avvio bot @ 2026-12-13T06:27:19.115372+00:00 DRY_RUN=True
Dec 13 06:27:21 Trading-Agent python[2308746]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 13 06:27:21 Trading-Agent python[2308746]: [main] versione dell'avvio: commit 27c2dcc8, config a3508539a199
Dec 13 06:27:21 Trading-Agent python[2308746]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 13 06:27:21 Trading-Agent python[2308746]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 13 06:27:22 Trading-Agent python[2308746]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 13 06:27:22 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 06:27:22 Trading-Agent python[2308746]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 13 06:27:22 Trading-Agent python[2308746]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 13 07:27:38 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 08:27:56 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 09:28:22 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 10:28:43 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 11:29:03 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 12:29:22 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 13:29:42 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 14:30:05 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 15:30:26 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 16:30:52 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 17:31:17 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 18:31:38 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 19:31:59 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 20:32:19 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 21:32:39 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 22:32:58 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 13 23:33:14 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 14 00:09:41 Trading-Agent python[2308746]: [paper_f5] ribilancio del 2026-12-14: universo 100, long 28, short 25, costo 5.19, equity 12282.55; prezzi letti alle 00:09:20, ordini limite dalle 00:10
Dec 14 00:13:54 Trading-Agent python[2308746]: [paper_g1] ribilancio del 2026-12-14: universo 100, long 35, short 24, costo 3.06, equity 10908.30; prezzi letti alle 00:13:32, ordini limite dalle 00:14
Dec 14 00:14:42 Trading-Agent python[2308746]: [demo_binance] decisione G1 del 2026-12-14: 43 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 14 00:18:53 Trading-Agent python[2308746]: [paper_g11] ribilancio del 2026-12-14: universo 100, long 30, short 20, costo 3.34, equity 11057.49; prezzi letti alle 00:18:34, ordini limite dalle 00:19
Dec 14 00:23:10 Trading-Agent python[2308746]: [paper_g1n] ribilancio del 2026-12-14: universo 100, long 35, short 24, costo 2.95, equity 10987.64; prezzi letti alle 00:22:47, ordini limite dalle 00:23
Dec 14 00:33:30 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 14 01:10:32 Trading-Agent python[2308746]: [paper_f5] ordini limite del 2026-12-14: 60 eseguiti su 64, costo 29.76 (tutto a mercato 18.18)
Dec 14 01:16:11 Trading-Agent python[2308746]: [paper_g1] ordini limite del 2026-12-14: 66 eseguiti su 67, costo 6.24 (tutto a mercato 10.71)
Dec 14 01:19:38 Trading-Agent python[2308746]: [paper_g11] ordini limite del 2026-12-14: 54 eseguiti su 59, costo 20.14 (tutto a mercato 11.68)
Dec 14 01:23:29 Trading-Agent python[2308746]: [paper_g1n] ordini limite del 2026-12-14: 63 eseguiti su 67, costo 12.84 (tutto a mercato 10.34)
Dec 14 01:33:48 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 14 02:34:07 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 14 02:46:36 Trading-Agent python[2308746]: [demo_binance] ora di Binance riletta: scarto -131 ms
Dec 14 03:34:15 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
