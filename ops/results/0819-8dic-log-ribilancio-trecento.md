# 0819-8dic-log-ribilancio-trecento.req

_eseguito: 2026-12-08 04:23 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 05 06:23:44 Trading-Agent python[1837709]: [firebase] connesso (Firestore + RTDB)
Dec 05 06:23:45 Trading-Agent python[1837709]: [main] avvio bot @ 2026-12-05T06:23:45.466640+00:00 DRY_RUN=True
Dec 05 06:23:48 Trading-Agent python[1837709]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 05 06:23:48 Trading-Agent python[1837709]: [main] versione dell'avvio: commit 2776ad66, config a3508539a199
Dec 05 06:23:48 Trading-Agent python[1837709]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 05 06:23:48 Trading-Agent python[1837709]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 05 06:23:48 Trading-Agent python[1837709]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 05 06:23:48 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 06:23:49 Trading-Agent python[1837709]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 05 06:23:49 Trading-Agent python[1837709]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-11-06, somma_pesi_massima 2.5, peso_massimo_moneta 0.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 05 07:23:49 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 08:24:08 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 09:24:29 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 10:24:52 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 11:25:19 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 12:25:44 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 13:26:05 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 14:26:27 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 15:26:29 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 16:26:51 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 17:27:14 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 18:27:31 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 19:27:52 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 20:28:11 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 21:28:29 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 22:28:46 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 05 23:29:04 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 00:09:23 Trading-Agent python[1837709]: [paper_g1] ribilancio del 2026-12-06: universo 100, long 31, short 27, costo 0.69, equity 11545.33; prezzi letti alle 00:09:01, ordini limite dalle 00:10
Dec 06 00:09:26 Trading-Agent python[1837709]: [demo_binance] ALLARME (filtri_veri): i filtri del conto vero (filtri_conto_vero.json) sono del 2026-11-06, 30 giorni fa (oltre 30): vanno riscaricati dal conto vero
Dec 06 00:09:46 Trading-Agent python[1837709]: [demo_binance] decisione G1 del 2026-12-06: 22 ordini limite sul conto, 0 rifiutati, 2 saltati perché non disponibili sul demo (PIEVERSEUSDT, UAIUSDT)
Dec 06 00:14:03 Trading-Agent python[1837709]: [paper_g11] ribilancio del 2026-12-06: universo 100, long 30, short 25, costo 1.78, equity 11812.33; prezzi letti alle 00:13:44, ordini limite dalle 00:14
Dec 06 00:18:20 Trading-Agent python[1837709]: [paper_g1n] ribilancio del 2026-12-06: universo 100, long 31, short 27, costo 0.71, equity 11577.17; prezzi letti alle 00:17:59, ordini limite dalle 00:18
Dec 06 00:29:06 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 01:11:21 Trading-Agent python[1837709]: [paper_g1] ordini limite del 2026-12-06: 59 eseguiti su 60, costo 0.86 (tutto a mercato 2.42)
Dec 06 01:14:48 Trading-Agent python[1837709]: [paper_g11] ordini limite del 2026-12-06: 60 eseguiti su 60, costo 1.78 (tutto a mercato 6.24)
Dec 06 01:18:39 Trading-Agent python[1837709]: [paper_g1n] ordini limite del 2026-12-06: 60 eseguiti su 60, costo 0.71 (tutto a mercato 2.47)
Dec 06 01:29:23 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 02:29:45 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 03:30:04 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 04:30:21 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 05:30:37 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 06 06:30:56 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 07:31:13 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 08:31:32 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 09:31:50 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 10:32:11 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 11:32:31 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 12:32:52 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 13:33:13 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 14:33:35 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 15:33:55 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 16:34:14 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 17:34:35 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 18:34:57 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 19:35:18 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 20:35:37 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 21:35:57 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 22:36:16 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 06 23:36:34 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 07 00:09:20 Trading-Agent python[1837709]: [paper_g1] ribilancio del 2026-12-07: universo 100, long 34, short 24, costo 2.00, equity 11383.14; prezzi letti alle 00:08:57, ordini limite dalle 00:09
Dec 07 00:09:22 Trading-Agent python[1837709]: [demo_binance] ALLARME (filtri_veri): i filtri del conto vero (filtri_conto_vero.json) sono del 2026-11-06, 31 giorni fa (oltre 30): vanno riscaricati dal conto vero
Dec 07 00:09:56 Trading-Agent python[1837709]: [demo_binance] decisione G1 del 2026-12-07: 32 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 07 00:14:10 Trading-Agent python[1837709]: [paper_g11] ribilancio del 2026-12-07: universo 100, long 33, short 22, costo 2.29, equity 11572.95; prezzi letti alle 00:13:50, ordini limite dalle 00:14
Dec 07 00:18:27 Trading-Agent python[1837709]: [paper_g1n] ribilancio del 2026-12-07: universo 100, long 34, short 24, costo 2.02, equity 11436.91; prezzi letti alle 00:18:05, ordini limite dalle 00:19
Dec 07 00:23:12 Trading-Agent python[1837709]: [paper_f5] ribilancio del 2026-12-07: universo 100, long 29, short 25, costo 2.79, equity 12334.43; prezzi letti alle 00:22:52, ordini limite dalle 00:23
Dec 07 00:36:35 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 07 01:09:38 Trading-Agent python[1837709]: [paper_g1] ordini limite del 2026-12-07: 64 eseguiti su 66, costo 4.12 (tutto a mercato 7.01)
Dec 07 01:14:29 Trading-Agent python[1837709]: [paper_g11] ordini limite del 2026-12-07: 63 eseguiti su 63, costo 2.29 (tutto a mercato 8.03)
Dec 07 01:20:14 Trading-Agent python[1837709]: [paper_g1n] ordini limite del 2026-12-07: 65 eseguiti su 66, costo 3.67 (tutto a mercato 7.08)
Dec 07 01:23:41 Trading-Agent python[1837709]: [paper_f5] ordini limite del 2026-12-07: 64 eseguiti su 65, costo 6.35 (tutto a mercato 9.78)
Dec 07 01:37:05 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 07 02:37:26 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 07 03:37:46 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 07 04:38:08 Trading-Agent python[1837709]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 07 05:03:11 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 07 05:03:11 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 07 05:03:11 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 07 05:03:11 Trading-Agent systemd[1]: trading-bot.service: Consumed 11min 43.387s CPU time, 152.4M memory peak, 0B memory swap peak.
Dec 07 05:03:11 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 07 05:03:13 Trading-Agent python[1956707]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 07 05:03:13 Trading-Agent python[1956707]: [firebase] connesso (Firestore + RTDB)
Dec 07 05:03:14 Trading-Agent python[1956707]: [main] avvio bot @ 2026-12-07T05:03:14.818987+00:00 DRY_RUN=True
Dec 07 05:03:17 Trading-Agent python[1956707]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 07 05:03:17 Trading-Agent python[1956707]: [main] versione dell'avvio: commit 4ecc0e06, config a3508539a199
Dec 07 05:03:17 Trading-Agent python[1956707]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 07 05:03:17 Trading-Agent python[1956707]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 07 05:03:18 Trading-Agent python[1956707]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 07 05:03:18 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 05:03:18 Trading-Agent python[1956707]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 07 05:03:18 Trading-Agent python[1956707]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 07 06:03:36 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 07:03:56 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 08:04:16 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 09:04:39 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 10:04:59 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 11:05:21 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 12:05:44 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 13:06:03 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 14:06:27 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 15:06:47 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 16:07:10 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 17:07:31 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 18:07:53 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 19:08:15 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 20:08:36 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 07 21:08:56 Trading-Agent python[1956707]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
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
```
