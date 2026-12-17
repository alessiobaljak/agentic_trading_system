# Controllo dei dati e del calendario (prova 88)

* IEF.csv e TLT.csv: 5645 righe, 2002-07-30 - 2024-12-31, stesse date; SPY sugli stessi giorni; ultimo giorno <= 31/12/2024: True
* mesi: 270; T0 di dicembre 2024 = 2024-12-31; T0 e' sempre l'ultima riga del suo mese: True
* V1: 269 finestre, prima 2002-08-23 -> 2002-08-30, ultima 2024-12-23 -> 2024-12-31
* V2: 269 finestre, prima 2002-08-23 -> 2002-08-30, ultima 2024-12-23 -> 2024-12-31
* V3: 269 finestre, prima 2002-08-27 -> 2002-08-30, ultima 2024-12-26 -> 2024-12-31
* V4: 268 finestre, prima 2002-08-23 -> 2002-09-04, ultima 2024-11-21 -> 2024-12-03
* V5: 269 finestre, prima 2002-08-07 -> 2002-08-14, ultima 2024-12-06 -> 2024-12-13
* giorni a mercato: V1 1345, V2 1345, V3 807, V4 1876, V5 1345
* controllo a caso: seme 7, 1000 calendari, 5 giorni consecutivi per mese, giorni a mercato nel primo calendario = 1345
