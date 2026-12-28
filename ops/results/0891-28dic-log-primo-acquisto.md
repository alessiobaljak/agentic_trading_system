# 0891-28dic-log-primo-acquisto.req

_eseguito: 2026-12-28 00:21 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 26 07:41:04 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 08:41:23 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 09:41:43 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 10:42:01 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 11:42:19 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 12:42:40 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 13:43:01 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 14:43:23 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 15:43:49 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 16:44:15 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 17:44:37 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 26 18:44:57 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 19:45:15 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 20:45:37 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 21:45:55 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 22:46:13 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 26 23:46:29 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 00:09:19 Trading-Agent python[3095140]: [paper_g1] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 0.26, equity 10590.24; prezzi letti alle 00:08:56, ordini limite dalle 00:09
Dec 27 00:09:29 Trading-Agent python[3095140]: [demo_binance] decisione G1 del 2026-12-27: 6 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 27 00:09:48 Trading-Agent python[3095140]: [paper_g1t] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 3.50, equity 9998.68; prezzi letti alle 00:09:35, ordini limite dalle 00:10
Dec 27 00:10:12 Trading-Agent python[3095140]: [paper_g1tm] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 1.16, equity 9678.85; prezzi letti alle 00:09:49, ordini limite dalle 00:10
Dec 27 00:14:31 Trading-Agent python[3095140]: [paper_g11] ribilancio del 2026-12-27: universo 100, long 33, short 25, costo 1.28, equity 11198.24; prezzi letti alle 00:14:08, ordini limite dalle 00:15
Dec 27 00:18:59 Trading-Agent python[3095140]: [paper_g1n] ribilancio del 2026-12-27: universo 100, long 34, short 27, costo 0.26, equity 10603.92; prezzi letti alle 00:18:37, ordini limite dalle 00:19
Dec 27 00:46:58 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 01:09:29 Trading-Agent python[3095140]: [paper_g1] ordini limite del 2026-12-27: 61 eseguiti su 61, costo 0.26 (tutto a mercato 0.91)
Dec 27 01:11:28 Trading-Agent python[3095140]: [paper_g1t] ordini limite del 2026-12-27: 35 eseguiti su 36, costo 6.06 (tutto a mercato 12.25)
Dec 27 01:11:52 Trading-Agent python[3095140]: [paper_g1tm] ordini limite del 2026-12-27: 60 eseguiti su 61, costo 1.39 (tutto a mercato 4.06)
Dec 27 01:16:16 Trading-Agent python[3095140]: [paper_g11] ordini limite del 2026-12-27: 54 eseguiti su 60, costo 6.51 (tutto a mercato 4.47)
Dec 27 01:19:45 Trading-Agent python[3095140]: [paper_g1n] ordini limite del 2026-12-27: 60 eseguiti su 61, costo 0.29 (tutto a mercato 0.93)
Dec 27 01:47:10 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 02:47:33 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 03:47:50 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 04:48:08 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 05:48:25 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 06:48:40 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 07:48:58 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 08:49:27 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 09:49:44 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 10:50:01 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 11:50:19 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 12:50:40 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 13:50:56 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 14:51:15 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 15:51:33 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 16:51:54 Trading-Agent python[3095140]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 27 17:25:52 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 27 17:25:52 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 27 17:25:52 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 27 17:25:52 Trading-Agent systemd[1]: trading-bot.service: Consumed 16min 2.256s CPU time.
Dec 27 17:25:52 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 27 17:25:53 Trading-Agent python[3234587]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 27 17:25:54 Trading-Agent python[3234587]: [firebase] connesso (Firestore + RTDB)
Dec 27 17:25:55 Trading-Agent python[3234587]: [main] avvio bot @ 2026-12-27T17:25:55.269912+00:00 DRY_RUN=True
Dec 27 17:25:57 Trading-Agent python[3234587]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 27 17:25:58 Trading-Agent python[3234587]: [main] versione dell'avvio: commit 6d9b2baf1, config a3508539a199
Dec 27 17:25:58 Trading-Agent python[3234587]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 27 17:25:58 Trading-Agent python[3234587]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 27 17:25:58 Trading-Agent python[3234587]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 27 17:25:58 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 17:25:58 Trading-Agent python[3234587]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 27 17:25:58 Trading-Agent python[3234587]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 27 17:25:59 Trading-Agent python[3234587]: [paper_come_demo/f5] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5, file_della_decisione paper_f5.json, ripartenza_da_sola True
Dec 27 17:25:59 Trading-Agent python[3234587]: [paper_come_demo/f5] capitale nuovo 1000 USDT: parte alla prossima decisione di F5, dal conto vuoto
Dec 27 17:26:00 Trading-Agent python[3234587]: [paper_come_demo/f5t] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza, file_della_decisione paper_f5t.json, ripartenza_da_sola True
Dec 27 17:26:00 Trading-Agent python[3234587]: [paper_come_demo/f5t] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza, dal conto vuoto
D

[... 2690 caratteri omessi (testa e coda conservate) ...]

venti_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza, file_della_decisione paper_g1t.json, ripartenza_da_sola True
Dec 27 17:26:03 Trading-Agent python[3234587]: [paper_come_demo/g1t] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 con la tendenza, dal conto vuoto
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g1tm] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza a metà, file_della_decisione paper_g1tm.json, ripartenza_da_sola True
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g1tm] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 con la tendenza a metà, dal conto vuoto
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g11] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G11, file_della_decisione paper_g11.json, ripartenza_da_sola True
Dec 27 17:26:04 Trading-Agent python[3234587]: [paper_come_demo/g11] capitale nuovo 1000 USDT: parte alla prossima decisione di G11, dal conto vuoto
Dec 27 17:26:05 Trading-Agent python[3234587]: [paper_come_demo/g1n] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 neutra, file_della_decisione paper_g1n.json, ripartenza_da_sola True
Dec 27 17:26:05 Trading-Agent python[3234587]: [paper_come_demo/g1n] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 neutra, dal conto vuoto
Dec 27 18:26:02 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 19:26:07 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 20:26:08 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 21:26:09 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 22:26:40 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 27 23:27:11 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 00:09:37 Trading-Agent python[3234587]: [paper_f5] ribilancio del 2026-12-28: universo 100, long 31, short 25, costo 2.69, equity 11330.63; prezzi letti alle 00:09:18, ordini limite dalle 00:10
Dec 28 00:09:47 Trading-Agent python[3234587]: [paper_f5t] ribilancio del 2026-12-28: universo 100, long 31, short 25, costo 7.39, equity 9499.40; prezzi letti alle 00:09:38, ordini limite dalle 00:10
Dec 28 00:09:57 Trading-Agent python[3234587]: [paper_f5tc] ribilancio del 2026-12-28: universo 100, long 31, short 25, costo 7.40, equity 9499.69; prezzi letti alle 00:09:48, ordini limite dalle 00:10
Dec 28 00:10:21 Trading-Agent python[3234587]: [paper_f5tb] ribilancio del 2026-12-28: universo 100, long 31, short 25, costo 7.39, equity 9496.63; prezzi letti alle 00:09:58, ordini limite dalle 00:10
Dec 28 00:10:54 Trading-Agent python[3234587]: [demo_binance_2] decisione F5 con la tendenza e il tetto al 50% del 2026-12-28: 26 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT)
Dec 28 00:11:01 Trading-Agent python[3234587]: [paper_come_demo/f5] prima accensione: il conto è vuoto, primo acquisto della decisione di F5
Dec 28 00:11:01 Trading-Agent python[3234587]: [paper_come_demo/f5] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:11:03 Trading-Agent python[3234587]: [paper_come_demo/f5] decisione F5 del 2026-12-28: 47 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 28 00:11:03 Trading-Agent python[3234587]: [paper_come_demo/f5t] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza
Dec 28 00:11:04 Trading-Agent python[3234587]: [paper_come_demo/f5t] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:11:04 Trading-Agent python[3234587]: [paper_come_demo/f5t] decisione F5 con la tendenza del 2026-12-28: 13 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT)
Dec 28 00:11:04 Trading-Agent python[3234587]: [paper_come_demo/f5tc] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza e il tetto al 30%
Dec 28 00:11:04 Trading-Agent python[3234587]: [paper_come_demo/f5tc] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:11:05 Trading-Agent python[3234587]: [paper_come_demo/f5tc] decisione F5 con la tendenza e il tetto al 30% del 2026-12-28: 13 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT)
Dec 28 00:11:05 Trading-Agent python[3234587]: [paper_come_demo/f5tb] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza e il tetto al 50%
Dec 28 00:11:05 Trading-Agent python[3234587]: [paper_come_demo/f5tb] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:11:05 Trading-Agent python[3234587]: [paper_come_demo/f5tb] decisione F5 con la tendenza e il tetto al 50% del 2026-12-28: 13 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT)
Dec 28 00:15:19 Trading-Agent python[3234587]: [paper_g1] ribilancio del 2026-12-28: universo 100, long 37, short 23, costo 1.92, equity 10582.93; prezzi letti alle 00:14:56, ordini limite dalle 00:15
Dec 28 00:15:51 Trading-Agent python[3234587]: [demo_binance] decisione G1 del 2026-12-28: 27 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 28 00:15:52 Trading-Agent python[3234587]: [paper_come_demo/g1] prima accensione: il conto è vuoto, primo acquisto della decisione di G1
Dec 28 00:15:53 Trading-Agent python[3234587]: [paper_come_demo/g1] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:15:53 Trading-Agent python[3234587]: [paper_come_demo/g1] decisione G1 del 2026-12-28: 50 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 28 00:16:04 Trading-Agent python[3234587]: [paper_g1t] ribilancio del 2026-12-28: universo 100, long 37, short 23, costo 5.58, equity 9920.31; prezzi letti alle 00:15:54, ordini limite dalle 00:16
Dec 28 00:16:04 Trading-Agent python[3234587]: [paper_come_demo/g1t] prima accensione: il conto è vuoto, primo acquisto della decisione di G1 con la tendenza
Dec 28 00:16:05 Trading-Agent python[3234587]: [paper_come_demo/g1t] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:16:05 Trading-Agent python[3234587]: [paper_come_demo/g1t] decisione G1 con la tendenza del 2026-12-28: 14 ordini limite sul conto, 0 rifiutati, 4 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, FFUSDT, MMTUSDT)
Dec 28 00:16:28 Trading-Agent python[3234587]: [paper_g1tm] ribilancio del 2026-12-28: universo 100, long 37, short 23, costo 2.58, equity 9642.75; prezzi letti alle 00:16:06, ordini limite dalle 00:17
Dec 28 00:16:29 Trading-Agent python[3234587]: [paper_come_demo/g1tm] prima accensione: il conto è vuoto, primo acquisto della decisione di G1 con la tendenza a metà
Dec 28 00:16:29 Trading-Agent python[3234587]: [paper_come_demo/g1tm] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:16:30 Trading-Agent python[3234587]: [paper_come_demo/g1tm] decisione G1 con la tendenza a metà del 2026-12-28: 50 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 28 00:20:41 Trading-Agent python[3234587]: [paper_g11] ribilancio del 2026-12-28: universo 100, long 33, short 24, costo 2.47, equity 11080.55; prezzi letti alle 00:20:20, ordini limite dalle 00:21
Dec 28 00:20:42 Trading-Agent python[3234587]: [paper_come_demo/g11] prima accensione: il conto è vuoto, primo acquisto della decisione di G11
Dec 28 00:20:43 Trading-Agent python[3234587]: [paper_come_demo/g11] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:20:43 Trading-Agent python[3234587]: [paper_come_demo/g11] decisione G11 del 2026-12-28: 48 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, PIEVERSEUSDT, PUMPUSDT)
```
