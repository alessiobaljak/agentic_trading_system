# 0904-31dic-log-ribilancio.req

_eseguito: 2026-12-31 04:23 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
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
Dec 30 04:28:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 05:28:48 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 06:29:07 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 07:29:29 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 08:29:57 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 09:30:24 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 10:30:44 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 11:31:15 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 12:31:38 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 13:32:10 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 14:32:23 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 15:32:54 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 16:33:15 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 17:33:38 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 18:33:59 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 19:34:20 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 20:34:43 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 21:35:04 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 22:35:25 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 30 23:35:45 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 00:09:18 Trading-Agent python[3269617]: [paper_g1] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 1.52, equity 11198.87; prezzi letti alle 00:08:56, ordini limite dalle 00:09
Dec 31 00:09:43 Trading-Agent python[3269617]: [demo_binance] decisione G1 del 2026-12-31: 22 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Dec 31 00:09:44 Trading-Agent python[3269617]: [paper_mercato/g1] decisione G1 del 2026-12-31: 26 ordini limite sul conto, 0 rifiutati
Dec 31 00:09:46 Trading-Agent python[3269617]: [paper_come_demo/g1] decisione G1 del 2026-12-31: 22 ordini limite sul conto, 0 rifiutati, 6 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, LITUSDT, PIEVERSEUSDT)
Dec 31 00:09:55 Trading-Agent python[3269617]: [paper_g1t] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 6.76, equity 10902.34; prezzi letti alle 00:09:47, ordini limite dalle 00:10
Dec 31 00:09:56 Trading-Agent python[3269617]: [paper_mercato/g1t] decisione G1 con la tendenza del 2026-12-31: 32 ordini limite sul conto, 0 rifiutati
Dec 31 00:10:19 Trading-Agent python[3269617]: [paper_g1tm] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 2.37, equity 10268.55; prezzi letti alle 00:09:56, ordini limite dalle 00:10
Dec 31 00:10:21 Trading-Agent python[3269617]: [paper_mercato/g1tm] decisione G1 con la tendenza a metà del 2026-12-31: 49 ordini limite sul conto, 0 rifiutati
Dec 31 00:14:31 Trading-Agent python[3269617]: [paper_g11] ribilancio del 2026-12-31: universo 100, long 29, short 25, costo 1.46, equity 11299.98; prezzi letti alle 00:14:09, ordini limite dalle 00:15
Dec 31 00:14:32 Trading-Agent python[3269617]: [paper_mercato/g11] decisione G11 del 2026-12-31: 30 ordini limite sul conto, 0 rifiutati
Dec 31 00:18:50 Trading-Agent python[3269617]: [paper_g1n] ribilancio del 2026-12-31: universo 100, long 33, short 27, costo 1.53, equity 11196.72; prezzi letti alle 00:18:29, ordini limite dalle 00:19
Dec 31 00:18:52 Trading-Agent python[3269617]: [paper_mercato/g1n] decisione G1 neutra del 2026-12-31: 27 ordini limite sul conto, 0 rifiutati
Dec 31 00:36:13 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 01:09:25 Trading-Agent python[3269617]: [paper_g1] ordini limite del 2026-12-31: 60 eseguiti su 62, costo 18.60 (tutto a mercato 5.33)
Dec 31 01:10:32 Trading-Agent python[3269617]: [paper_g1tm] ordini limite del 2026-12-31: 62 eseguiti su 62, costo 2.37 (tutto a mercato 8.31)
Dec 31 01:12:05 Trading-Agent python[3269617]: [paper_g1t] ordini limite del 2026-12-31: 33 eseguiti su 33, costo 6.76 (tutto a mercato 23.67)
Dec 31 01:16:06 Trading-Agent python[3269617]: [paper_g11] ordini limite del 2026-12-31: 58 eseguiti su 59, costo 2.47 (tutto a mercato 5.10)
Dec 31 01:19:43 Trading-Agent python[3269617]: [paper_g1n] ordini limite del 2026-12-31: 61 eseguiti su 62, costo 3.74 (tutto a mercato 5.35)
Dec 31 01:36:42 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 02:37:13 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 31 03:37:39 Trading-Agent python[3269617]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
```
