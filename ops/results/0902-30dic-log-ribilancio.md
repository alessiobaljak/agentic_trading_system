# 0902-30dic-log-ribilancio.req

_eseguito: 2026-12-30 04:25 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 28 08:12:06 Trading-Agent python[3269617]: [paper_mercato/g1t] decisione G1 con la tendenza del 2026-12-28: 18 ordini limite sul conto, 0 rifiutati
Dec 28 08:12:06 Trading-Agent python[3269617]: [paper_mercato/g1tm] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza a metà, file_della_decisione paper_g1tm.json, ripartenza_da_sola True
Dec 28 08:12:06 Trading-Agent python[3269617]: [paper_mercato/g1tm] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 con la tendenza a metà, dal conto vuoto
Dec 28 08:12:07 Trading-Agent python[3269617]: [paper_mercato/g1tm] prima accensione: il conto è vuoto, primo acquisto della decisione di G1 con la tendenza a metà
Dec 28 08:12:07 Trading-Agent python[3269617]: [paper_mercato/g1tm] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:12:08 Trading-Agent python[3269617]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2026-12-28: 59 ordini limite sul conto, 0 rifiutati
Dec 28 08:12:08 Trading-Agent python[3269617]: [paper_mercato/g11] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G11, file_della_decisione paper_g11.json, ripartenza_da_sola True
Dec 28 08:12:08 Trading-Agent python[3269617]: [paper_mercato/g11] capitale nuovo 1000 USDT: parte alla prossima decisione di G11, dal conto vuoto
Dec 28 08:12:09 Trading-Agent python[3269617]: [paper_mercato/g11] prima accensione: il conto è vuoto, primo acquisto della decisione di G11
Dec 28 08:12:09 Trading-Agent python[3269617]: [paper_mercato/g11] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:12:10 Trading-Agent python[3269617]: [paper_mercato/g11] decisione G11 del 2026-12-28: 57 ordini limite sul conto, 0 rifiutati
Dec 28 08:12:10 Trading-Agent python[3269617]: [paper_mercato/g1n] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 neutra, file_della_decisione paper_g1n.json, ripartenza_da_sola True
Dec 28 08:12:10 Trading-Agent python[3269617]: [paper_mercato/g1n] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 neutra, dal conto vuoto
Dec 28 08:12:10 Trading-Agent python[3269617]: [paper_mercato/g1n] prima accensione: il conto è vuoto, primo acquisto della decisione di G1 neutra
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
Dec 29 02:58:10 Trading-Agent python[3269617]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 408 {"code":-1007,"msg":"Timeout waiting for response from backend ser

[... 272 caratteri omessi (testa e coda conservate) ...]

tatus unknown; execution status unknown."}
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
Dec 29 05:21:04 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 05:41:05 Trading-Agent python[3269617]: [paper_come_demo/oac] comprate 1: ICNT
Dec 29 06:21:12 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 07:18:49 Trading-Agent python[3269617]: [demo_binance_2] ora di Binance riletta: scarto -123 ms
Dec 29 07:21:33 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 29 08:21:57 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 09:22:14 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 10:22:28 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 10:32:11 Trading-Agent python[3269617]: [paper_come_demo/oac] comprate 1: SKYAI
Dec 29 11:22:40 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 12:22:53 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 13:23:11 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 14:23:34 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 15:00:29 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -122 ms
Dec 29 15:00:40 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -123 ms
Dec 29 15:22:28 Trading-Agent python[3269617]: [demo_binance_2] ora di Binance riletta: scarto -125 ms
Dec 29 15:22:34 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}
Dec 29 15:22:46 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -125 ms
Dec 29 15:23:54 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 15:47:59 Trading-Agent python[3269617]: [demo_binance_2] ora di Binance riletta: scarto -126 ms
Dec 29 15:48:11 Trading-Agent python[3269617]: [demo_binance_2] errore nelle protezioni, si riprova fra un minuto: GET /fapi/v2/account: 400 {"code":-1021,"msg":"Timestamp for this request is outside of the recvWindow."}
Dec 29 16:24:20 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 17:24:24 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 17:48:47 Trading-Agent python[3269617]: [paper_come_demo/oac] comprate 1: HYPE
Dec 29 17:49:21 Trading-Agent python[3269617]: [paper_come_demo/oac] comprate 1: LIT
Dec 29 18:24:49 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 19:25:14 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 20:07:02 Trading-Agent python[3269617]: [demo_binance] ora di Binance riletta: scarto -130 ms
Dec 29 20:25:25 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 21:25:45 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 22:26:09 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 29 23:26:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 00:09:40 Trading-Agent python[3269617]: [paper_g1] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 0.89, equity 11076.54; prezzi letti alle 00:09:17, ordini limite dalle 00:10
Dec 30 00:10:03 Trading-Agent python[3269617]: [demo_binance] decisione G1 del 2026-12-30: 24 ordini limite sul conto, 0 rifiutati, 7 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, PIEVERSEUSDT)
Dec 30 00:10:05 Trading-Agent python[3269617]: [paper_mercato/g1] decisione G1 del 2026-12-30: 34 ordini limite sul conto, 0 rifiutati
Dec 30 00:10:08 Trading-Agent python[3269617]: [paper_come_demo/g1] decisione G1 del 2026-12-30: 30 ordini limite sul conto, 0 rifiutati, 7 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, PIEVERSEUSDT)
Dec 30 00:10:17 Trading-Agent python[3269617]: [paper_g1t] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 4.29, equity 11206.22; prezzi letti alle 00:10:08, ordini limite dalle 00:11
Dec 30 00:10:18 Trading-Agent python[3269617]: [paper_mercato/g1t] decisione G1 con la tendenza del 2026-12-30: 25 ordini limite sul conto, 0 rifiutati
Dec 30 00:10:40 Trading-Agent python[3269617]: [paper_g1tm] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 1.47, equity 10296.33; prezzi letti alle 00:10:18, ordini limite dalle 00:11
Dec 30 00:10:42 Trading-Agent python[3269617]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2026-12-30: 44 ordini limite sul conto, 0 rifiutati
Dec 30 00:14:53 Trading-Agent python[3269617]: [paper_g11] ribilancio del 2026-12-30: universo 100, long 31, short 27, costo 1.25, equity 11204.42; prezzi letti alle 00:14:32, ordini limite dalle 00:15
Dec 30 00:14:54 Trading-Agent python[3269617]: [paper_mercato/g11] decisione G11 del 2026-12-30: 24 ordini limite sul conto, 0 rifiutati
Dec 30 00:19:13 Trading-Agent python[3269617]: [paper_g1n] ribilancio del 2026-12-30: universo 100, long 34, short 23, costo 0.91, equity 11049.57; prezzi letti alle 00:18:50, ordini limite dalle 00:19
Dec 30 00:19:14 Trading-Agent python[3269617]: [paper_mercato/g1n] decisione G1 neutra del 2026-12-30: 36 ordini limite sul conto, 0 rifiutati
Dec 30 00:26:49 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 01:12:01 Trading-Agent python[3269617]: [paper_g1] ordini limite del 2026-12-30: 60 eseguiti su 60, costo 0.89 (tutto a mercato 3.10)
Dec 30 01:12:12 Trading-Agent python[3269617]: [paper_g1t] ordini limite del 2026-12-30: 24 eseguiti su 26, costo 31.41 (tutto a mercato 15.01)
Dec 30 01:12:36 Trading-Agent python[3269617]: [paper_g1tm] ordini limite del 2026-12-30: 57 eseguiti su 60, costo 7.53 (tutto a mercato 5.15)
Dec 30 01:15:40 Trading-Agent python[3269617]: [paper_g11] ordini limite del 2026-12-30: 59 eseguiti su 59, costo 1.25 (tutto a mercato 4.38)
Dec 30 01:19:39 Trading-Agent python[3269617]: [paper_g1n] ordini limite del 2026-12-30: 60 eseguiti su 60, costo 0.91 (tutto a mercato 3.17)
Dec 30 01:27:08 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 02:27:34 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 03:27:56 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
```
