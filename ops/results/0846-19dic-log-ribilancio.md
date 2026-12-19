# 0846-19dic-log-ribilancio.req

_eseguito: 2026-12-19 04:22 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 16 01:11:12 Trading-Agent python[2308746]: [paper_g1] ordini limite del 2026-12-16: 56 eseguiti su 58, costo 1.02 (tutto a mercato 2.44)
Dec 16 01:14:37 Trading-Agent python[2308746]: [paper_g11] ordini limite del 2026-12-16: 54 eseguiti su 54, costo 1.39 (tutto a mercato 4.85)
Dec 16 01:19:27 Trading-Agent python[2308746]: [paper_g1n] ordini limite del 2026-12-16: 55 eseguiti su 58, costo 2.27 (tutto a mercato 2.67)
Dec 16 01:48:29 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 02:48:43 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 03:48:58 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 04:49:15 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 05:49:30 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 06:49:47 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 07:50:05 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 08:50:24 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 09:50:25 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 09:51:58 Trading-Agent python[2308746]: [paper_eventi] evento E4 LYNUSDT: intervallo 1 ore, funding positivo
Dec 16 10:50:47 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 11:51:06 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 12:51:25 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 13:51:47 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 14:52:06 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 15:52:23 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 16:52:44 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 17:53:06 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 18:53:27 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 19:53:47 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 20:54:04 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 21:54:21 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 22:54:35 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 23:54:49 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 00:09:18 Trading-Agent python[2308746]: [paper_g1] ribilancio del 2026-12-17: universo 100, long 32, short 25, costo 0.77, equity 10699.98; prezzi letti alle 00:08:57, ordini limite dalle 00:09
Dec 17 00:09:37 Trading-Agent python[2308746]: [demo_binance] decisione G1 del 2026-12-17: 15 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 17 00:13:48 Trading-Agent python[2308746]: [paper_g11] ribilancio del 2026-12-17: universo 100, long 28, short 22, costo 1.68, equity 11229.32; prezzi letti alle 00:13:27, ordini limite dalle 00:14
Dec 17 00:18:00 Trading-Agent python[2308746]: [paper_g1n] ribilancio del 2026-12-17: universo 100, long 32, short 25, costo 0.80, equity 10769.85; prezzi letti alle 00:17:39, ordini limite dalle 00:18
Dec 17 00:18:01 Trading-Agent python[2308746]: [paper_eventi] E4 LYNUSDT saltato: il contratto chiude prima della fine della tenuta
Dec 17 00:55:11 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 01:09:44 Trading-Agent python[2308746]: [paper_g1] ordini limite del 2026-12-17: 56 eseguiti su 58, costo 1.03 (tutto a mercato 2.68)
Dec 17 01:15:13 Trading-Agent python[2308746]: [paper_g11] ordini limite del 2026-12-17: 54 eseguiti su 55, costo 1.72 (tutto a mercato 5.90)
Dec 17 01:18:38 Trading-Agent python[2308746]: [paper_g1n] ordini limite del 2026-12-17: 58 eseguiti su 58, costo 0.80 (tutto a mercato 2.80)
Dec 17 01:55:17 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 02:55:33 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 03:55:49 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 04:56:04 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 05:56:19 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 06:56:37 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 07:56:50 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 08:57:07 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 09:57:24 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 10:57:41 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 11:57:55 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 12:58:13 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 13:58:29 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 14:58:48 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 15:59:04 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 16:59:22 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 17:59:37 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 18:59:56 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 20:00:12 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 21:00:28 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 22:00:50 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 17 23:01:05 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 00:01:21 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 00:09:39 Trading-Agent python[2308746]: [paper_g1] ribilancio del 2026-12-18: universo 100, long 30, short 25, costo 0.72, equity 11000.72; prezzi letti alle 00:09:18, ordini limite dalle 00:10
Dec 18 00:10:00 Trading-Agent python[2308746]: [demo_binance] decisione G1 del 2026-12-18: 20 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 18 00:14:13 Trading-Agent python[2308746]: [paper_g11] ribilancio del 2026-12-18: universo 100, long 27, short 22, costo 1.87, equity 11720.57; prezzi letti alle 00:13:53, ordini limite dalle 00:14
Dec 18 00:18:28 Trading-Agent python[2308746]: [paper_g1n] ribilancio del 2026-12-18: universo 100, long 30, short 25, costo 0.71, equity 11086.56; prezzi letti alle 00:18:06, ordini limite dalle 00:19
Dec 18 01:01:49 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 01:11:25 Trading-Agent python[2308746]: [paper_g1] ordini limite del 2026-12-18: 56 eseguiti su 57, costo 0.92 (tutto a mercato 2.52)
Dec 18 01:14:49 Trading-Agent python[2308746]: [paper_g11] ordini limite del 2026-12-18: 49 eseguiti su 53, costo 5.01 (tutto a mercato 6.55)
Dec 18 01:19:37 Trading-Agent python[2308746]: [paper_g1n] ordini limite del 2026-12-18: 56 eseguiti su 57, costo 1.00 (tutto a mercato 2.48)
Dec 18 02:01:55 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 03:02:08 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 04:02:20 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 05:02:30 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 06:02:42 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 18 06:10:48 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 18 06:10:48 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 18 06:10:48 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 18 06:10:48 Trading-Agent systemd[1]: trading-bot.service: Consumed 28min 54.525s CPU time, 171.7M memory peak, 0B memory swap peak.
Dec 18 06:10:48 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 18 06:10:49 Trading-Agent python[2606974]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 18 06:10:50 Trading-Agent python[2606974]: [firebase] connesso (Firestore + RTDB)
Dec 18 06:10:51 Trading-Agent python[2606974]: [main] avvio bot @ 2026-12-18T06:10:51.656684+00:00 DRY_RUN=True
Dec 18 06:10:54 Trading-Agent python[2606974]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 18 06:10:54 Trading-Agent python[2606974]: [main] versione dell'avvio: commit 0db259ef3, config a3508539a199
Dec 18 06:10:54 Trading-Agent python[2606974]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 18 06:10:54 Trading-Agent python[2606974]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 18 06:10:54 Trading-Agent python[2606974]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 18 06:10:54 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 06:10:55 Trading-Agent python[2606974]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 18 06:10:55 Trading-Agent python[2606974]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 18 06:10:55 Trading-Agent python[2606974]: [demo_binance] massimo dello stop ripreso da Firebase: 1,116.69 (nel file: 1116.6884681400006)
Dec 18 07:11:09 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 08:11:24 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 09:11:43 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 18 10:11:55 Trading-Agent python[2606974]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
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
```
