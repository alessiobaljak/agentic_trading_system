# 0838-17dic-log-ribilancio.req

_eseguito: 2026-12-17 04:22 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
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
Dec 14 04:34:17 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 14 05:34:34 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 14 05:45:40 Trading-Agent python[2308746]: [demo_binance] ora di Binance riletta: scarto -131 ms
Dec 14 06:34:44 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 07:35:02 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 08:35:23 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 09:35:44 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 10:36:05 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 11:36:24 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 12:36:47 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 13:37:11 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 14:37:42 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
Dec 14 15:38:06 Trading-Agent python[2308746]: [firebase] letture ultime 24 h: 0 — quota gratuita 50000/giorno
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
```
