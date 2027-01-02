# Prova 368: il calcolo lungo

**Comando** (riprende da dove era; si può rilanciare uguale dopo un riavvio, se il programma non è più vivo):

`setsid nohup nice -n 10 python3 /home/user/agentic_trading_system/stock/ricerca/prova_368/corri.py > /home/user/agentic_trading_system/stock/ricerca/dati/p368/corri.log 2>&1 &`

* Fa in fila: procedimento vero, decisione dei giri (40 se dura al massimo 20 minuti, altrimenti 20), conti A, B, C, 1.000 punteggi rimescolati, procedimento senza le misure D, giri riallenati, esame.
* Prima serve `misure.py` (già eseguito: `stock/ricerca/dati/p368/X.npy`, `E.npy`, `righe.parquet`, `conto.npz`).
* Alla fine l'ultima riga di questo file è quella che dice che il calcolo è finito. Poi si scrive `RISULTATI.md` da `esito.json`.

## Diario
10:04:19 UTC programma partito, numero 4364
10:04:19 UTC passo 1: procedimento vero
10:05:03 UTC anno 2019, durata 5: righe imparate 90769, previste 49909, 44s
10:05:46 UTC anno 2019, durata 21: righe imparate 87773, previste 49909, 43s
10:06:55 UTC anno 2020, durata 5: righe imparate 140677, previste 50915, 68s
10:08:03 UTC anno 2020, durata 21: righe imparate 137680, previste 50915, 68s
10:09:25 UTC anno 2021, durata 5: righe imparate 191579, previste 49904, 83s
10:10:58 UTC anno 2021, durata 21: righe imparate 188581, previste 49904, 93s
10:12:56 UTC anno 2022, durata 5: righe imparate 241479, previste 50906, 118s
10:14:54 UTC anno 2022, durata 21: righe imparate 238482, previste 50906, 118s
10:17:14 UTC anno 2023, durata 5: righe imparate 292374, previste 49915, 140s
10:19:31 UTC anno 2023, durata 21: righe imparate 288376, previste 49915, 137s
10:22:00 UTC anno 2024, durata 5: righe imparate 342284, previste 49952, 150s
10:24:39 UTC anno 2024, durata 21: righe imparate 338298, previste 49952, 158s
10:24:40 UTC procedimento intero: 20.3 minuti -> 20 giri riallenati (deciso prima di ogni rendimento)
10:24:40 UTC memoria massima fin qui 3.6 GB
10:24:40 UTC passo 2: conti A, B, C e informazioni
10:24:46 UTC passo 3: 1000 giri con i punteggi rimescolati
10:25:40 UTC   rimescolati 100/1000
10:26:41 UTC   rimescolati 200/1000
10:27:55 UTC   rimescolati 300/1000
10:29:01 UTC   rimescolati 400/1000
10:30:06 UTC   rimescolati 500/1000
10:31:05 UTC   rimescolati 600/1000
10:32:04 UTC   rimescolati 700/1000
10:33:05 UTC   rimescolati 800/1000
10:34:01 UTC   rimescolati 900/1000
10:34:54 UTC   rimescolati 1000/1000
10:34:54 UTC passo 4: procedimento senza le misure D (solo correlazione)
10:35:32 UTC anno 2019, durata 5: righe imparate 90769, previste 49909, 37s
10:36:10 UTC anno 2019, durata 21: righe imparate 87773, previste 49909, 38s
10:37:09 UTC anno 2020, durata 5: righe imparate 140677, previste 50915, 59s
10:38:15 UTC anno 2020, durata 21: righe imparate 137680, previste 50915, 67s
10:39:55 UTC anno 2021, durata 5: righe imparate 191579, previste 49904, 100s
10:41:42 UTC anno 2021, durata 21: righe imparate 188581, previste 49904, 107s
10:43:27 UTC anno 2022, durata 5: righe imparate 241479, previste 50906, 105s
10:45:35 UTC anno 2022, durata 21: righe imparate 238482, previste 50906, 128s
10:48:00 UTC anno 2023, durata 5: righe imparate 292374, previste 49915, 145s
10:50:12 UTC anno 2023, durata 21: righe imparate 288376, previste 49915, 132s
10:52:20 UTC anno 2024, durata 5: righe imparate 342284, previste 49952, 128s
10:55:11 UTC anno 2024, durata 21: righe imparate 338298, previste 49952, 171s
10:55:16 UTC passo 5: 20 giri riallenati contro il caso
10:55:16 UTC   giro 1 partito (insieme: 1)
11:08:44 UTC programma partito, numero 11984
11:08:44 UTC passo 1: procedimento vero
11:08:46 UTC memoria massima fin qui 0.4 GB
11:08:47 UTC passo 3: 1000 giri con i punteggi rimescolati
11:08:47 UTC passo 5: 20 giri riallenati contro il caso
11:08:47 UTC   giro 1 partito (insieme: 1)
11:27:02 UTC   giro 1 finito in 18 minuti
11:27:02 UTC   giro 2 partito (insieme: 1)
11:58:47 UTC   giro 2 finito in 32 minuti
11:58:47 UTC   giro 3 partito (insieme: 1)
12:33:33 UTC   giro 3 finito in 35 minuti
12:33:33 UTC   giro 4 partito (insieme: 1)
13:02:48 UTC   giro 4 finito in 29 minuti
13:02:48 UTC   giro 5 partito (insieme: 1)
13:42:34 UTC   giro 5 finito in 39 minuti
13:42:34 UTC   giro 6 partito (insieme: 1)
