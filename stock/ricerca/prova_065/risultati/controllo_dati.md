# Prova 65: controllo dei dati (15 dicembre 2026, fatto prima di ogni rendimento della strategia)

SPY: 3522 giorni dal 2011-01-03 al 2024-12-31 (`dati/SPY.csv`, AdjOpen = Open x AdjClose / Close).
* **SPLV**: 3437 giorni 2011-05-05 - 2024-12-31; giorni dello SPY senza SPLV dal suo inizio: 0; giorni di SPLV non nel calendario dello SPY: 0; vuoti in Open/Close/AdjClose: 0; non positivi: 0.
  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): 162; salto notturno corretto: minimo -10.10%, massimo 6.44%, giorni con |salto| sopra 8%: 1.
  Primo giorno con 252 rendimenti per il beta: 2012-05-04.
* **SPHB**: 3437 giorni 2011-05-05 - 2024-12-31; giorni dello SPY senza SPHB dal suo inizio: 0; giorni di SPHB non nel calendario dello SPY: 0; vuoti in Open/Close/AdjClose: 0; non positivi: 0.
  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): 53; salto notturno corretto: minimo -14.20%, massimo 9.75%, giorni con |salto| sopra 8%: 4.
  Primo giorno con 252 rendimenti per il beta: 2012-05-04.
* **USMV**: 3320 giorni 2011-10-20 - 2024-12-31; giorni dello SPY senza USMV dal suo inizio: 0; giorni di USMV non nel calendario dello SPY: 0; vuoti in Open/Close/AdjClose: 0; non positivi: 0.
  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): 55; salto notturno corretto: minimo -11.59%, massimo 9.35%, giorni con |salto| sopra 8%: 2.
  Primo giorno con 252 rendimenti per il beta: 2012-10-19.
* **MTUM**: 2947 giorni 2013-04-18 - 2024-12-31; giorni dello SPY senza MTUM dal suo inizio: 0; giorni di MTUM non nel calendario dello SPY: 0; vuoti in Open/Close/AdjClose: 0; non positivi: 0.
  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): 47; salto notturno corretto: minimo -9.93%, massimo 5.04%, giorni con |salto| sopra 8%: 1.
  Primo giorno con 252 rendimenti per il beta: 2014-04-17.
* **QUAL**: 2884 giorni 2013-07-18 - 2024-12-31; giorni dello SPY senza QUAL dal suo inizio: 0; giorni di QUAL non nel calendario dello SPY: 0; vuoti in Open/Close/AdjClose: 0; non positivi: 0.
  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): 45; salto notturno corretto: minimo -7.54%, massimo 5.82%, giorni con |salto| sopra 8%: 0.
  Primo giorno con 252 rendimenti per il beta: 2014-07-18.
* **VLUE**: 2947 giorni 2013-04-18 - 2024-12-31; giorni dello SPY senza VLUE dal suo inizio: 0; giorni di VLUE non nel calendario dello SPY: 0; vuoti in Open/Close/AdjClose: 0; non positivi: 0.
  Stacchi di dividendo (salto grezzo diverso dal corretto per piu' di 0,05%): 47; salto notturno corretto: minimo -12.23%, massimo 6.17%, giorni con |salto| sopra 8%: 1.
  Primo giorno con 252 rendimenti per il beta: 2014-04-17.
* **DFF** (FRED): 5114 righe dal 2011-01-01 al 2024-12-31, vuote 0. Usati: DTB3 (contanti) e DFF (solo se la copertura obbligasse a un prestito di contanti).
* **DTB3** (FRED): 3652 righe dal 2011-01-03 al 2024-12-31, vuote 151. Usati: DTB3 (contanti) e DFF (solo se la copertura obbligasse a un prestito di contanti).

Non e' stato calcolato nessun rendimento della strategia. Nessun dato dal 1 gennaio 2025 (`vault.taglia`, `vault.controlla_serie`).
