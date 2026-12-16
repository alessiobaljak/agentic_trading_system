# Controllo dei dati e del calendario (prova 85)

* SPY.csv: 8038 righe, 1993-01-29 - 2024-12-31, ultimo giorno <= 31/12/2024: True
* mesi: 384; M e' sempre dal 15 in poi: True; prima riga prima di M e' < 15: True
* V1: 383 finestre, prima 1993-01-29 -> 1993-02-16, ultima 2024-11-29 -> 2024-12-16
* V2: 766 finestre, prima 1993-01-29 -> 1993-02-16, ultima 2024-12-16 -> 2024-12-31
* V3: 383 finestre, prima 1993-02-12 -> 1993-02-18, ultima 2024-12-13 -> 2024-12-18
* V4: 382 finestre, prima 1993-02-19 -> 1993-03-03, ultima 2024-11-21 -> 2024-12-04
* V5: 383 finestre, prima 1993-02-12 -> 1993-03-02, ultima 2024-12-13 -> 2024-12-31
* giorni a mercato: V1 4098, V2 8037, V3 1149, V4 3056, V5 4098
* controllo a caso: seme 7, 1000 calendari, giorni a mercato per calendario = 4098 (come la V1)
