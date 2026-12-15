# Prova 60: controllo dei dati (15 dicembre 2026, prima di ogni rendimento della strategia)

SPY (`dati/SPY.csv`): 8038 giorni dal 1993-01-29 al 2024-12-31; dal 2016-01-04: 2264 giorni; vuoti Open/Close/AdjClose: 0; non positivi: 0.
AdjOpen = Open x AdjClose / Close. Giorni di stacco (salto grezzo contro corretto, differenza sopra 0,05%): 36. Salto apertura-apertura corretto: minimo -8.80%, massimo 6.35%, giorni con |salto| sopra 8%: 2. Nessun salto falso: la prova usa solo l'apertura corretta; il dividendo e' dentro il rendimento apertura-apertura.
DFF (`dati/p61_fred_DFF.csv`, letto in sola lettura, scaricato dalla prova 61): 6940 righe 2006-01-01 - 2024-12-31, vuoti 0 (riempiti col valore precedente), minimo 0.04 massimo 5.41 (percento annuo). Fine entro il 31/12/2024: True.
DTB3 (`dati/p61_fred_DTB3.csv`, letto in sola lettura, scaricato dalla prova 61): 4956 righe 2006-01-03 - 2024-12-31, vuoti 202 (riempiti col valore precedente), minimo -0.05 massimo 5.36 (percento annuo). Fine entro il 31/12/2024: True.
Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`). Non e' stato calcolato nessun rendimento della strategia.
