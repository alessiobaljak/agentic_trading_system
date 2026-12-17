# Controllo dei dati e del calendario (prova 86)

* SPY.csv: 8038 righe, 1993-01-29 - 2024-12-31, ultimo giorno <= 31/12/2024: True
* DFF: 4781 giorni con tasso > 0 (dal 2006, nessun vuoto; prima 0 = solo lo spread); contanti DTB3: 4759 giorni > 0
* V1: serie dal 1993-02-01 al 2024-12-31, 8037 giorni, quota min 0.50 max 1.50 (limite 1.5)
* V2: serie dal 1993-02-01 al 2024-12-31, 8037 giorni, quota min 0.75 max 1.25 (limite 1.5)
* V3: serie dal 1993-02-01 al 2024-12-31, 8037 giorni, quota min 1.00 max 1.50 (limite 1.5)
* V4: serie dal 1993-02-01 al 2024-12-31, 8037 giorni, quota min 0.50 max 1.00 (limite 1.5)
* V7: serie dal 1993-02-01 al 2024-12-31, 8037 giorni, quota min 0.50 max 1.50 (limite 1.5)
* V5: serie dal 1993-02-16 al 2024-12-13, 8016 giorni, quota min 0.50 max 1.50 (limite 1.5)
* controllo a caso: seme 7, 1000 calendari, giorni a 1,5 per calendario = 4098 (come la V1)
* correlazione giornaliera 2016-2024 con la V1 della 85 (sul conto): 0.962
