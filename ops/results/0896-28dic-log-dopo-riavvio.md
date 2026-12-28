# 0896-28dic-log-dopo-riavvio.req

_eseguito: 2026-12-28 08:16 UTC_

**richiesta:** `log-bot`
**eseguito:** `journalctl -u trading-bot.service -n 120 --no-pager`
**esito:** codice 0 in 0.1s

```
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
Dec 28 00:24:56 Trading-Agent python[3234587]: [paper_g1n] ribilancio del 2026-12-28: universo 100, long 37, short 23, costo 1.86, equity 10568.13; prezzi letti alle 00:24:33, ordini limite dalle 00:25
Dec 28 00:24:57 Trading-Agent python[3234587]: [paper_come_demo/g1n] prima accensione: il conto è vuoto, primo acquisto della decisione di G1 neutra
Dec 28 00:24:57 Trading-Agent python[3234587]: [paper_come_demo/g1n] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 00:24:59 Trading-Agent python[3234587]: [paper_come_demo/g1n] decisione G1 neutra del 2026-12-28: 51 ordini limite sul conto, 0 rifiutati, 8 saltati perché non disponibili sul demo (ALLOUSDT, EDENUSDT, ELSAUSDT, EVAAUSDT, FFUSDT, LITUSDT, MMTUSDT, PIEVERSEUSDT)
Dec 28 00:27:12 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 01:10:14 Trading-Agent python[3234587]: [paper_f5tb] ordini limite del 2026-12-28: 31 eseguiti su 31, costo 7.39 (tutto a mercato 25.88)
Dec 28 01:11:17 Trading-Agent python[3234587]: [paper_f5] ordini limite del 2026-12-28: 59 eseguiti su 61, costo 9.92 (tutto a mercato 9.41)
Dec 28 01:11:28 Trading-Agent python[3234587]: [paper_f5t] ordini limite del 2026-12-28: 30 eseguiti su 31, costo 24.03 (tutto a mercato 25.88)
Dec 28 01:11:40 Trading-Agent python[3234587]: [paper_f5tc] ordini limite del 2026-12-28: 31 eseguiti su 31, costo 7.40 (tutto a mercato 25.88)
Dec 28 01:15:45 Trading-Agent python[3234587]: [paper_g1] ordini limite del 2026-12-28: 65 eseguiti su 67, costo 10.83 (tutto a mercato 6.70)
Dec 28 01:16:27 Trading-Agent python[3234587]: [paper_g1t] ordini limite del 2026-12-28: 27 eseguiti su 28, costo 9.23 (tutto a mercato 19.55)
Dec 28 01:18:22 Trading-Agent python[3234587]: [paper_g1tm] ordini limite del 2026-12-28: 64 eseguiti su 67, costo 5.58 (tutto a mercato 9.04)
Dec 28 01:21:28 Trading-Agent python[3234587]: [paper_g11] ordini limite del 2026-12-28: 65 eseguiti su 66, costo 2.90 (tutto a mercato 8.64)
Dec 28 01:25:31 Trading-Agent python[3234587]: [paper_g1n] ordini limite del 2026-12-28: 65 eseguiti su 67, costo 5.93 (tutto a mercato 6.53)
Dec 28 01:27:12 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 02:27:26 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 03:27:41 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 04:27:53 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 05:28:05 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 06:28:15 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 07:28:24 Trading-Agent python[3234587]: [firebase] letture ultime 24 h: 791 (trade 784 · registro 5 · pesi 1 · selettore 1) — quota gratuita 50000/giorno
Dec 28 08:07:52 Trading-Agent systemd[1]: Stopping trading-bot.service - Agentic Trading Bot...
Dec 28 08:07:52 Trading-Agent systemd[1]: trading-bot.service: Deactivated successfully.
Dec 28 08:07:52 Trading-Agent systemd[1]: Stopped trading-bot.service - Agentic Trading Bot.
Dec 28 08:07:52 Trading-Agent systemd[1]: trading-bot.service: Consumed 7min 53.317s CPU time.
Dec 28 08:07:52 Trading-Agent systemd[1]: Started trading-bot.service - Agentic Trading Bot.
Dec 28 08:07:54 Trading-Agent python[3269617]: [config] ambiente: DRY_RUN=True, BINANCE_TESTNET=False, BACKTEST_PARITY=True
Dec 28 08:07:54 Trading-Agent python[3269617]: [firebase] connesso (Firestore + RTDB)
Dec 28 08:07:56 Trading-Agent python[3269617]: [main] avvio bot @ 2026-12-28T08:07:56.005703+00:00 DRY_RUN=True
Dec 28 08:07:58 Trading-Agent python[3269617]: [main] equity riconciliata: 817.25 (base 1000.00 + realizzato -182.75 + fette aperte +0.00)
Dec 28 08:07:58 Trading-Agent python[3269617]: [main] versione dell'avvio: commit 392d2f04d, config a3508539a199

[... 4187 caratteri omessi (testa e coda conservate) ...]

 di F5 con la tendenza e il tetto al 30%, dal conto vuoto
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
Dec 28 08:12:00 Trading-Agent python[3269617]: [paper_mercato/g1] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
Dec 28 08:12:01 Trading-Agent python[3269617]: [paper_mercato/g1] decisione G1 del 2026-12-28: 59 ordini limite sul conto, 0 rifiutati
Dec 28 08:12:01 Trading-Agent python[3269617]: [paper_come_demo/g1] avvio: indirizzo borsa finta, prezzi pubblici di demo-fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 0.9, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1, file_della_decisione paper_g1.json, ripartenza_da_sola True
Dec 28 08:12:05 Trading-Agent python[3269617]: [paper_mercato/g1t] avvio: indirizzo borsa finta, prezzi pubblici di fapi.binance.com, leva 5, stop_sul_conto 0.35, capitale_nel_file 1000.0, capitale_errato None, capitale_massimo 10000.0, eventi_accesi False, filtri_del_conto_vero_del 2026-12-06, somma_pesi_massima 3.5, peso_massimo_moneta 1.6, eta_massima_decisione_ore 26, pavimento_riparti 0.65, strategia G1 con la tendenza, file_della_decisione paper_g1t.json, ripartenza_da_sola True
Dec 28 08:12:05 Trading-Agent python[3269617]: [paper_mercato/g1t] capitale nuovo 1000 USDT: parte alla prossima decisione di G1 con la tendenza, dal conto vuoto
Dec 28 08:12:06 Trading-Agent python[3269617]: [paper_mercato/g1t] prima accensione: il conto è vuoto, primo acquisto della decisione di G1 con la tendenza
Dec 28 08:12:06 Trading-Agent python[3269617]: [paper_mercato/g1t] conto ridotto da zero: 1000 USDT (chiuse 0 posizioni, 0 errori; valore vero 5,000.00)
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
```
