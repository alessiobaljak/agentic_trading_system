# 0884-26dic-log-ribilancio.req

_eseguito: 2026-12-26 04:22 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 24 01:10:22 Trading-Agent python[2942031]: [paper_g1] ordini limite del 2026-12-24: 52 eseguiti su 60, costo 4.66 (tutto a mercato 3.11)
Dec 24 01:11:27 Trading-Agent python[2942031]: [paper_g1tm] ordini limite del 2026-12-24: 56 eseguiti su 60, costo 2.17 (tutto a mercato 3.35)
Dec 24 01:12:55 Trading-Agent python[2942031]: [paper_g1t] ordini limite del 2026-12-24: 32 eseguiti su 35, costo 3.31 (tutto a mercato 5.23)
Dec 24 01:15:24 Trading-Agent python[2942031]: [paper_g11] ordini limite del 2026-12-24: 58 eseguiti su 60, costo 2.73 (tutto a mercato 5.22)
Dec 24 01:19:47 Trading-Agent python[2942031]: [paper_g1n] ordini limite del 2026-12-24: 60 eseguiti su 60, costo 0.85 (tutto a mercato 2.96)
Dec 24 01:42:26 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 02:42:38 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 03:42:50 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 04:43:03 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 05:43:14 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 06:43:29 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 07:43:45 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 08:43:59 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 24 09:44:15 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 10:44:30 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 11:44:49 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 12:45:08 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 13:45:25 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 14:45:38 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 15:45:49 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 16:46:05 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 17:46:21 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 18:46:35 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 19:46:52 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 20:47:08 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 21:47:23 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 22:47:39 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 24 23:47:53 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 00:09:20 Trading-Agent python[2942031]: [paper_g1] ribilancio del 2026-12-25: universo 100, long 33, short 27, costo 0.72, equity 10868.81; prezzi letti alle 00:08:58, ordini limite dalle 00:09
Dec 25 00:09:38 Trading-Agent python[2942031]: [demo_binance] decisione G1 del 2026-12-25: 15 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 25 00:09:51 Trading-Agent python[2942031]: [paper_g1t] ribilancio del 2026-12-25: universo 100, long 33, short 27, costo 1.78, equity 10241.78; prezzi letti alle 00:09:39, ordini limite dalle 00:10
Dec 25 00:10:14 Trading-Agent python[2942031]: [paper_g1tm] ribilancio del 2026-12-25: universo 100, long 33, short 27, costo 1.03, equity 9918.22; prezzi letti alle 00:09:51, ordini limite dalle 00:10
Dec 25 00:14:27 Trading-Agent python[2942031]: [paper_g11] ribilancio del 2026-12-25: universo 100, long 30, short 24, costo 1.66, equity 11519.56; prezzi letti alle 00:14:06, ordini limite dalle 00:15
Dec 25 00:18:40 Trading-Agent python[2942031]: [paper_g1n] ribilancio del 2026-12-25: universo 100, long 33, short 27, costo 0.72, equity 10903.78; prezzi letti alle 00:18:18, ordini limite dalle 00:19
Dec 25 00:48:07 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 01:09:44 Trading-Agent python[2942031]: [paper_g1] ordini limite del 2026-12-25: 60 eseguiti su 60, costo 0.72 (tutto a mercato 2.54)
Dec 25 01:10:15 Trading-Agent python[2942031]: [paper_g1t] ordini limite del 2026-12-25: 37 eseguiti su 38, costo 2.87 (tutto a mercato 6.22)
Dec 25 01:10:52 Trading-Agent python[2942031]: [paper_g1tm] ordini limite del 2026-12-25: 58 eseguiti su 60, costo 1.77 (tutto a mercato 3.60)
Dec 25 01:16:01 Trading-Agent python[2942031]: [paper_g11] ordini limite del 2026-12-25: 57 eseguiti su 58, costo 3.09 (tutto a mercato 5.80)
Dec 25 01:19:30 Trading-Agent python[2942031]: [paper_g1n] ordini limite del 2026-12-25: 55 eseguiti su 60, costo 11.01 (tutto a mercato 2.53)
Dec 25 01:48:22 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 02:48:39 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 03:48:57 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 04:49:13 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 05:49:33 Trading-Agent python[2942031]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 25 06:08:46 Trading-Agent python[3060279]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 25 06:08:46 Trading-Agent python[3060279]: [firebase] connesso (Firestore + RTDB)
Dec 25 06:08:48 Trading-Agent python[3060279]: [main] avvio bot @ 2026-12-25T06:08:48.134072+00:00 DRY_RUN=True
Dec 25 06:08:50 Trading-Agent python[3060279]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 25 06:08:50 Trading-Agent python[3060279]: [main] versione dell'avvio: commit 4aa030746, config a3508539a199
Dec 25 06:08:50 Trading-Agent python[3060279]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 25 06:08:50 Trading-Agent python[3060279]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 25 06:08:51 Trading-Agent python[3060279]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 25 06:08:51 Trading-Agent python[3060279]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 06:08:51 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 25 06:08:51 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 25 06:08:51 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 25 06:08:51 Trading-Agent systemd[1]: trading-bot.service: Consumed 6.543s CPU time, 120.1M memory peak, 0B memory swap peak.
Dec 25 06:08:51 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 25 06:08:52 Trading-Agent python[3060507]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 25 06:08:53 Trading-Agent python[3060507]: [firebase] connesso (Firestore + RTDB)
Dec 25 06:08:54 Trading-Agent python[3060507]: [main] avvio bot @ 2026-12-25T06:08:54.373688+00:00 DRY_RUN=True
Dec 25 06:08:56 Trading-Agent python[3060507]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 25 06:08:56 Trading-Agent python[3060507]: [main] versione dell'avvio: commit 4aa030746, config a3508539a199
Dec 25 06:08:57 Trading-Agent python[3060507]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 25 06:08:57 Trading-Agent python[3060507]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 25 06:08:57 Trading-Agent python[3060507]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 25 06:08:57 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 06:08:57 Trading-Agent python[3060507]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 25 06:08:57 Trading-Agent python[3060507]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 25 06:08:57 Trading-Agent python[3060507]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 25 07:09:23 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 08:09:41 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 09:09:59 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 10:10:23 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 11:10:44 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 12:11:07 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 13:11:31 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 14:11:56 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 15:12:20 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 16:12:39 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 17:13:04 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 18:13:28 Trading-Agent python[3060507]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 18:36:52 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 25 18:36:53 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 25 18:36:53 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 25 18:36:53 Trading-Agent systemd[1]: trading-bot.service: Consumed 3min 59.893s CPU time.
Dec 25 18:36:53 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 25 18:36:54 Trading-Agent python[3095140]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 25 18:36:55 Trading-Agent python[3095140]: [firebase] connesso (Firestore + RTDB)
Dec 25 18:36:56 Trading-Agent python[3095140]: [main] avvio bot @ 2026-12-25T18:36:56.409907+00:00 DRY_RUN=True
Dec 25 18:36:58 Trading-Agent python[3095140]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 25 18:36:59 Trading-Agent python[3095140]: [main] versione dell'avvio: commit 568b90d89, config a3508539a199
Dec 25 18:36:59 Trading-Agent python[3095140]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 25 18:36:59 Trading-Agent python[3095140]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 25 18:36:59 Trading-Agent python[3095140]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 25 18:36:59 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 18:36:59 Trading-Agent python[3095140]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 25 18:36:59 Trading-Agent python[3095140]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 25 18:37:00 Trading-Agent python[3095140]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 25 19:37:20 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 20:37:41 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 21:38:02 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 22:38:24 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 25 23:38:45 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 00:09:25 Trading-Agent python[3095140]: [paper_g1] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 0.46, equity 10741.57; prezzi letti alle 00:09:02, ordini limite dalle 00:10
Dec 26 00:09:46 Trading-Agent python[3095140]: [demo_binance] decisione G1 del 2026-12-26: 18 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 26 00:10:00 Trading-Agent python[3095140]: [paper_g1t] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 2.36, equity 10057.24; prezzi letti alle 00:09:46, ordini limite dalle 00:10
Dec 26 00:10:24 Trading-Agent python[3095140]: [paper_g1tm] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 0.87, equity 9781.08; prezzi letti alle 00:10:00, ordini limite dalle 00:11
Dec 26 00:14:35 Trading-Agent python[3095140]: [paper_g11] ribilancio del 2026-12-26: universo 100, long 31, short 24, costo 1.08, equity 11351.64; prezzi letti alle 00:14:14, ordini limite dalle 00:15
Dec 26 00:18:50 Trading-Agent python[3095140]: [paper_g1n] ribilancio del 2026-12-26: universo 100, long 33, short 27, costo 0.45, equity 10764.59; prezzi letti alle 00:18:28, ordini limite dalle 00:19
Dec 26 00:39:03 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 01:11:48 Trading-Agent python[3095140]: [paper_g1] ordini limite del 2026-12-26: 61 eseguiti su 61, costo 0.46 (tutto a mercato 1.60)
Dec 26 01:12:03 Trading-Agent python[3095140]: [paper_g1t] ordini limite del 2026-12-26: 38 eseguiti su 39, costo 2.63 (tutto a mercato 8.27)
Dec 26 01:12:25 Trading-Agent python[3095140]: [paper_g1tm] ordini limite del 2026-12-26: 58 eseguiti su 61, costo 1.01 (tutto a mercato 3.06)
Dec 26 01:15:26 Trading-Agent python[3095140]: [paper_g11] ordini limite del 2026-12-26: 58 eseguiti su 58, costo 1.08 (tutto a mercato 3.80)
Dec 26 01:19:50 Trading-Agent python[3095140]: [paper_g1n] ordini limite del 2026-12-26: 60 eseguiti su 61, costo 0.45 (tutto a mercato 1.57)
Dec 26 01:39:29 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 02:39:41 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 03:39:52 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
