# 0899-29dic-log-ribilancio.req

_eseguito: 2026-12-29 04:22 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 28 08:07:52 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 28 08:07:52 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 28 08:07:52 Trading-Agent systemd[1]: trading-bot.service: Consumed 7min 53.317s CPU time.
Dec 28 08:07:52 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 28 08:07:54 Trading-Agent python[3269617]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 28 08:07:54 Trading-Agent python[3269617]: [firebase] connesso (Firestore + RTDB)
Dec 28 08:07:56 Trading-Agent python[3269617]: [main] avvio bot @ 2026-12-28T08:07:56.005703+00:00 DRY_RUN=True
Dec 28 08:07:58 Trading-Agent python[3269617]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 28 08:07:58 Trading-Agent python[3269617]: [main] versione dell'avvio: commit 392d2f04d, config a3508539a199
Dec 28 08:07:58 Trading-Agent python[3269617]: [main] cooldown ricaricati: 0 coin, 0 strategie in panchina (spenta in parita': non si applica)
Dec 28 08:07:58 Trading-Agent python[3269617]: [selettore] modello caricato: 150015 righe, soglia 0.40, verdetto NON BATTE, stato ombra, generato 2026-10-12T17:49:35.922866+00:00 -> solo ombra, non decide
Dec 28 08:07:59 Trading-Agent python[3269617]: [main] vecchio sistema FERMO (ops/gate_fermo, nessuna posizione del vecchio paper): niente regime, scansioni, pesi, controllo orario e ciclo di trading; restano i suoi comandi dalla dashboard. Paper, demo, conto vero ed eventi girano come prima
Dec 28 08:07:59 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 08:07:59 Trading-Agent python[3269617]: [conto_vero] spento: manca l'interruttore ops/conto_vero_acceso
Dec 28 08:07:59 Trading-Agent python[3269617]: [demo_binance_2] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 28 08:08:00 Trading-Agent python[3269617]: [paper_mercato/f5] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5, file_della_decisione paper_f5.json, ripartenza_da_sola True
Dec 28 08:08:00 Trading-Agent python[3269617]: [paper_mercato/f5] capitale nuovo 1000 USDT: parte alla prossima decisione di F5, dal conto vuoto
Dec 28 08:08:01 Trading-Agent python[3269617]: [paper_mercato/f5] prima accensione: il conto è vuoto, primo acquisto della decisione di F5
Dec 28 08:08:01 Trading-Agent python[3269617]: [paper_mercato/f5] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:08:03 Trading-Agent python[3269617]: [paper_mercato/f5] decisione F5 del 2026-12-28: 56 ordini limite sul conto, 0 rifiutati
Dec 28 08:08:03 Trading-Agent python[3269617]: [paper_mercato/f5t] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza, file_della_decisione paper_f5t.json, ripartenza_da_sola True
Dec 28 08:08:03 Trading-Agent python[3269617]: [paper_mercato/f5t] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza, dal conto vuoto
Dec 28 08:08:03 Trading-Agent python[3269617]: [paper_mercato/f5t] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza
Dec 28 08:08:03 Trading-Agent python[3269617]: [paper_mercato/f5t] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:08:04 Trading-Agent python[3269617]: [paper_mercato/f5t] decisione F5 con la tendenza del 2026-12-28: 17 ordini limite sul conto, 0 rifiutati
Dec 28 08:08:04 Trading-Agent python[3269617]: [paper_mercato/f5tc] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 30%, file_della_decisione paper_f5tc.json, ripartenza_da_sola True
Dec 28 08:08:04 Trading-Agent python[3269617]: [paper_mercato/f5tc] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza e il tetto al 30%, dal conto vuoto
Dec 28 08:08:04 Trading-Agent python[3269617]: [paper_mercato/f5tc] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza e il tetto al 30%
Dec 28 08:08:05 Trading-Agent python[3269617]: [paper_mercato/f5tc] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:08:05 Trading-Agent python[3269617]: [paper_mercato/f5tc] decisione F5 con la tendenza e il tetto al 30% del 2026-12-28: 17 ordini limite sul conto, 0 rifiutati
Dec 28 08:08:05 Trading-Agent python[3269617]: [paper_mercato/f5tb] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 28 08:08:05 Trading-Agent python[3269617]: [paper_mercato/f5tb] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza e il tetto al 50%, dal conto vuoto
Dec 28 08:08:05 Trading-Agent python[3269617]: [paper_mercato/f5tb] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza e il tetto al 50%
Dec 28 08:08:06 Trading-Agent python[3269617]: [paper_mercato/f5tb] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:08:06 Trading-Agent python[3269617]: [paper_mercato/f5tb] decisione F5 con la tendenza e il tetto al 50% del 2026-12-28: 17 ordini limite sul conto, 0 rifiutati
Dec 28 08:08:06 Trading-Agent python[3269617]: [paper_come_demo/f5tb] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza e il tetto al 50%, file_della_decisione paper_f5tb.json, ripartenza_da_sola True
Dec 28 08:11:56 Trading-Agent python[3269617]: [paper_f5tl] ribilancio del 2026-12-28: universo 100, long 31, short 24, costo 6.00, equity 9994.00; prezzi letti alle 08:11:56, ordini limite dalle 08:12
Dec 28 08:11:56 Trading-Agent python[3269617]: [paper_mercato/f5tl] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.51, eta_massima_decisione_ore 194, pavimento_riparti 0.65, strategia F5 con la tendenza solo sulle comprate, file_della_decisione paper_f5tl.json, ripartenza_da_sola True
Dec 28 08:11:56 Trading-Agent python[3269617]: [paper_mercato/f5tl] capitale nuovo 1000 USDT: parte alla prossima decisione di F5 con la tendenza solo sulle comprate, dal conto vuoto
Dec 28 08:11:57 Trading-Agent python[3269617]: [paper_mercato/f5tl] prima accensione: il conto è vuoto, primo acquisto della decisione di F5 con la tendenza solo sulle comprate
Dec 28 08:11:57 Trading-Agent python[3269617]: [paper_mercato/f5tl] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:11:58 Trading-Agent python[3269617]: [paper_mercato/f5tl] decisione F5 con la tendenza solo sulle comprate del 2026-12-28: 33 ordini limite sul conto, 0 rifiutati
Dec 28 08:11:58 Trading-Agent python[3269617]: [demo_binance] avvio: indirizzo demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json
Dec 28 08:11:59 Trading-Agent python[3269617]: [paper_mercato/g1] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Dec 28 08:11:59 Trading-Agent python[3269617]: [paper_mercato/g1] capitale nuovo 1000 USDT: parte alla prossima decisione di G1, dal conto vuoto
Dec 28 08:12:00 Trading-Agent python[3269617]: [paper_mercato/g1] prima accensione: il conto è vuoto, primo acquisto della decisione di G1
Dec 28 08:12:00 Trading-A

[... 4825 caratteri omessi (testa e coda conservate) ...]

G1 neutra
Dec 28 08:12:10 Trading-Agent python[3269617]: [paper_mercato/g1n] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:12:11 Trading-Agent python[3269617]: [paper_mercato/g1n] decisione G1 neutra del 2026-12-28: 60 ordini limite sul conto, 0 rifiutati
Dec 28 09:08:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 09:12:12 Trading-Agent python[3269617]: [paper_f5tl] ordini limite del 2026-12-28: 32 eseguiti su 33, costo 11.77 (tutto a mercato 21.00)
Dec 28 10:08:59 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 11:09:08 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 12:09:22 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 13:09:39 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 14:09:55 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 15:10:06 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 16:10:13 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 16:28:54 Trading-Agent python[3269617]: [demo_binance_2] ora di Binance riletta: scarto -124 ms
Dec 28 17:10:18 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 18:10:39 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 19:11:03 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 20:11:22 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 21:11:35 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 22:11:47 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 23:11:51 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 00:09:39 Trading-Agent python[3269617]: [paper_g1] ribilancio del 2026-12-29: universo 100, long 36, short 24, costo 0.48, equity 10676.75; prezzi letti alle 00:09:16, ordini limite dalle 00:10
Dec 29 00:09:51 Trading-Agent python[3269617]: [demo_binance] decisione G1 del 2026-12-29: 7 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 29 00:09:52 Trading-Agent python[3269617]: [paper_mercato/g1] decisione G1 del 2026-12-29: 8 ordini limite sul conto, 0 rifiutati
Dec 29 00:09:54 Trading-Agent python[3269617]: [paper_come_demo/g1] decisione G1 del 2026-12-29: 7 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 29 00:10:01 Trading-Agent python[3269617]: [paper_g1t] ribilancio del 2026-12-29: universo 100, long 36, short 24, costo 2.59, equity 10527.43; prezzi letti alle 00:09:54, ordini limite dalle 00:10
Dec 29 00:10:02 Trading-Agent python[3269617]: [paper_mercato/g1t] decisione G1 con la tendenza del 2026-12-29: 19 ordini limite sul conto, 0 rifiutati
Dec 29 00:10:26 Trading-Agent python[3269617]: [paper_g1tm] ribilancio del 2026-12-29: universo 100, long 36, short 24, costo 0.94, equity 9835.58; prezzi letti alle 00:10:02, ordini limite dalle 00:11
Dec 29 00:10:27 Trading-Agent python[3269617]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2026-12-29: 20 ordini limite sul conto, 0 rifiutati
Dec 29 00:14:40 Trading-Agent python[3269617]: [paper_g11] ribilancio del 2026-12-29: universo 100, long 30, short 24, costo 0.76, equity 11113.55; prezzi letti alle 00:14:18, ordini limite dalle 00:15
Dec 29 00:14:41 Trading-Agent python[3269617]: [paper_mercato/g11] decisione G11 del 2026-12-29: 13 ordini limite sul conto, 0 rifiutati
Dec 29 00:19:00 Trading-Agent python[3269617]: [paper_g1n] ribilancio del 2026-12-29: universo 100, long 36, short 24, costo 0.49, equity 10672.12; prezzi letti alle 00:18:37, ordini limite dalle 00:19
Dec 29 00:19:01 Trading-Agent python[3269617]: [paper_mercato/g1n] decisione G1 neutra del 2026-12-29: 7 ordini limite sul conto, 0 rifiutati
Dec 29 00:19:32 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 01:10:13 Trading-Agent python[3269617]: [paper_g1t] ordini limite del 2026-12-29: 23 eseguiti su 23, costo 2.59 (tutto a mercato 9.07)
Dec 29 01:12:05 Trading-Agent python[3269617]: [paper_g1] ordini limite del 2026-12-29: 61 eseguiti su 61, costo 0.48 (tutto a mercato 1.68)
Dec 29 01:12:29 Trading-Agent python[3269617]: [paper_g1tm] ordini limite del 2026-12-29: 58 eseguiti su 61, costo 1.82 (tutto a mercato 3.28)
Dec 29 01:15:33 Trading-Agent python[3269617]: [paper_g11] ordini limite del 2026-12-29: 56 eseguiti su 58, costo 13.25 (tutto a mercato 2.66)
Dec 29 01:19:34 Trading-Agent python[3269617]: [paper_g1n] ordini limite del 2026-12-29: 59 eseguiti su 61, costo 7.26 (tutto a mercato 1.70)
Dec 29 01:20:05 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 02:20:28 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 02:58:08 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 02:58:10 Trading-Agent python[3269617]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 02:59:12 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 02:59:14 Trading-Agent python[3269617]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:00:16 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:00:17 Trading-Agent python[3269617]: [demo_binance_2] ALLARME (errori_ripetuti): protezioni: in errore a ogni giro dalle 02:58 UTC del 2026-12-29 (allarme dopo 3 errori di fila): GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:00:19 Trading-Agent python[3269617]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:00:19 Trading-Agent python[3269617]: [demo_binance] ALLARME (errori_ripetuti): protezioni: in errore a ogni giro dalle 02:58 UTC del 2026-12-29 (allarme dopo 3 errori di fila): GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:01:37 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:01:39 Trading-Agent python[3269617]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:02:41 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:02:44 Trading-Agent python[3269617]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend server. Send status unknown; execution status unknown."}
Dec 29 03:20:37 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 04:20:53 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
```
