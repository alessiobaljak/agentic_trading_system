# 0825-12dic-firebase-dopo-chiave-azioni.req

_eseguito: 2026-12-12 04:05 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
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
Dec 10 21:21:40 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 22:21:57 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 10 23:22:13 Trading-Agent python[2117606]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 11 00:09:19 Trading-Agent python[2117606]: [paper_g1] ribilancio del 2026-12-11: universo 100, long 31, short 24, costo 0.32, equity 10820.29; prezzi letti alle 00:08:58, ordini limite dalle 00:09
Dec 11 00:09:31 Trading-Agent python[2117606]: [demo_binance] decisione G1 del 2026-12-11: 9 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, MMTUSDT, PIEVERSEUSDT, UAIUSDT)
Dec 11 00:13:45 Trading-Agent python[2117606]: [paper_g11] ribilancio del 2026-12-11: universo 100, long 33, short 22, costo 0.89, equity 10969.08; prezzi letti alle 00:13:24, ordini limite dalle 00:14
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
```
