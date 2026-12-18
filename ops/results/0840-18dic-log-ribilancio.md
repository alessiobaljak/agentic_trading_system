# 0840-18dic-log-ribilancio.req

_eseguito: 2026-12-18 04:22 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
Dec 14 16:38:31 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 17:38:55 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 18:39:19 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 19:39:40 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 20:39:54 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 21:39:57 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 22:40:15 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 23:40:34 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 00:09:23 Trading-Agent python[2308746]: [paper_g1] ribilancio del 2026-12-15: universo 100, long 33, short 24, costo 1.17, equity 10993.27; prezzi letti alle 00:09:01, ordini limite dalle 00:10
Dec 15 00:09:44 Trading-Agent python[2308746]: [demo_binance] decisione G1 del 2026-12-15: 21 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 15 00:14:00 Trading-Agent python[2308746]: [paper_g11] ribilancio del 2026-12-15: universo 100, long 30, short 20, costo 1.15, equity 11274.12; prezzi letti alle 00:13:40, ordini limite dalle 00:14
Dec 15 00:18:23 Trading-Agent python[2308746]: [paper_g1n] ribilancio del 2026-12-15: universo 100, long 33, short 24, costo 1.23, equity 11116.78; prezzi letti alle 00:17:59, ordini limite dalle 00:18
Dec 15 00:40:49 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 01:11:29 Trading-Agent python[2308746]: [paper_g1] ordini limite del 2026-12-15: 57 eseguiti su 60, costo 7.56 (tutto a mercato 4.10)
Dec 15 01:14:24 Trading-Agent python[2308746]: [paper_g11] ordini limite del 2026-12-15: 49 eseguiti su 52, costo 5.55 (tutto a mercato 4.03)
Dec 15 01:18:46 Trading-Agent python[2308746]: [paper_g1n] ordini limite del 2026-12-15: 59 eseguiti su 60, costo 1.68 (tutto a mercato 4.30)
Dec 15 01:41:10 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 02:41:31 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 03:41:50 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 04:42:14 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 05:42:33 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 06:42:56 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 07:43:13 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 08:43:31 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 09:43:52 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 10:44:14 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 11:44:40 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 12:45:03 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 13:45:04 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 14:45:09 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 15:45:34 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 16:46:02 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 16:47:18 Trading-Agent python[2308746]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.com', port=443) at 0x78a63da00f80>, 'Connection to demo-fapi.binance.com timed out. (connect timeout=15)'))
Dec 15 16:48:34 Trading-Agent python[2308746]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.com', port=443) at 0x78a63dade090>, 'Connection to demo-fapi.binance.com timed out. (connect timeout=15)'))
Dec 15 16:49:50 Trading-Agent python[2308746]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.com', port=443) at 0x78a63dbf0050>, 'Connection to demo-fapi.binance.com timed out. (connect timeout=15)'))
Dec 15 16:49:50 Trading-Agent python[2308746]: [demo_binance] ALLARME (errori_ripetuti): protezioni: in errore a ogni giro dalle 16:46 UTC del 2026-12-15 (allarme dopo 3 errori di fila): HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeo
Dec 15 16:51:05 Trading-Agent python[2308746]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.com', port=443) at 0x78a63da00bc0>, 'Connection to demo-fapi.binance.com timed out. (connect timeout=15)'))
Dec 15 16:52:21 Trading-Agent python[2308746]: [demo_binance] errore nelle protezioni, si riprova fra un minuto: HTTPSConnectionPool(host='demo-fapi.binance.com', port=443): Max retries exceeded with url: /fapi/v2/account?[parametri tolti] (Caused by ConnectTimeoutError(<HTTPSConnection(host='demo-fapi.binance.com', port=443) at 0x78a63daddf40>, 'Connection to demo-fapi.binance.com timed out. (connect timeout=15)'))
Dec 15 17:46:02 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 18:46:31 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 19:46:49 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 20:47:08 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 21:47:27 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 22:47:45 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 15 23:48:02 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 16 00:09:44 Trading-Agent python[2308746]: [paper_g1] ribilancio del 2026-12-16: universo 100, long 32, short 24, costo 0.70, equity 10828.61; prezzi letti alle 00:09:21, ordini limite dalle 00:10
Dec 16 00:09:56 Trading-Agent python[2308746]: [demo_binance] decisione G1 del 2026-12-16: 9 ordini limite sul conto, 0 rifiutati, 5 saltati perché non disponibili sul demo (ELSAUSDT, EVAAUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 16 00:14:07 Trading-Agent python[2308746]: [paper_g11] ribilancio del 2026-12-16: universo 100, long 32, short 22, costo 1.39, equity 11261.24; prezzi letti alle 00:13:49, ordini limite dalle 00:14
Dec 16 00:18:24 Trading-Agent python[2308746]: [paper_g1n] ribilancio del 2026-12-16: universo 100, long 32, short 24, costo 0.76, equity 10978.14; prezzi letti alle 00:18:03, ordini limite dalle 00:19
Dec 16 00:48:27 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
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
```
