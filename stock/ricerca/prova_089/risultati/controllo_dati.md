# Controllo dei dati (prova 89), scritto prima di ogni rendimento

Barre al minuto Alpaca aggiustate, seduta 09:30-15:59 ora di New York, blocchi di 3 mesi 2016-2024 (`barre_alpaca`); nessun file dal 2025.

## SPY
* giorni con barre: 2264; prima barra: 2016-01-04 09:30 (dato: si); ultimo giorno: 2024-12-31 (barra 15:59 presente)
* giorni validi (interi): 2242; scartati: 22 (senza apertura 0, senza barra 15:59 3, oltre 10 minuti mancanti 20, manca una barra di ordine 18, manca una barra di prezzo 17; i motivi si sovrappongono)
* giorni validi per anno: {"2016": 251, "2017": 249, "2018": 249, "2019": 249, "2020": 247, "2021": 250, "2022": 250, "2023": 248, "2024": 249}
* giorni scartati per anno: {"2016": 1, "2017": 2, "2018": 2, "2019": 3, "2020": 6, "2021": 2, "2022": 1, "2023": 2, "2024": 3}
* minuti mancanti nei giorni validi (su 390): media 0.01, massimo 10, giorni con almeno 1 minuto mancante 3
* giorni validi senza chiusura di ieri (ieri mezza seduta o senza barra 15:59, o buco oltre 4 giorni): 4
* giorni della serie (dal 1/2/2016, con 14 giorni di partenza e chiusura di ieri): 2220; primo 2016-02-01, ultimo 2024-12-31
* giorni della serie per anno: {"2016": 232, "2017": 248, "2018": 249, "2019": 249, "2020": 245, "2021": 250, "2022": 250, "2023": 248, "2024": 249}
* sigma al minuto (media dei 14 giorni, nei giorni della serie): 10:00 mediana 17.3 punti base, 15:30 mediana 43.9 punti base

## QQQ
* giorni con barre: 2264; prima barra: 2016-01-04 09:30 (dato: si); ultimo giorno: 2024-12-31 (barra 15:59 presente)
* giorni validi (interi): 2241; scartati: 23 (senza apertura 0, senza barra 15:59 6, oltre 10 minuti mancanti 23, manca una barra di ordine 20, manca una barra di prezzo 19; i motivi si sovrappongono)
* giorni validi per anno: {"2016": 250, "2017": 249, "2018": 248, "2019": 249, "2020": 247, "2021": 251, "2022": 250, "2023": 248, "2024": 249}
* giorni scartati per anno: {"2016": 2, "2017": 2, "2018": 3, "2019": 3, "2020": 6, "2021": 1, "2022": 1, "2023": 2, "2024": 3}
* minuti mancanti nei giorni validi (su 390): media 0.00, massimo 9, giorni con almeno 1 minuto mancante 1
* giorni validi senza chiusura di ieri (ieri mezza seduta o senza barra 15:59, o buco oltre 4 giorni): 7
* giorni della serie (dal 1/2/2016, con 14 giorni di partenza e chiusura di ieri): 2216; primo 2016-02-01, ultimo 2024-12-31
* giorni della serie per anno: {"2016": 230, "2017": 248, "2018": 248, "2019": 247, "2020": 246, "2021": 251, "2022": 250, "2023": 247, "2024": 249}
* sigma al minuto (media dei 14 giorni, nei giorni della serie): 10:00 mediana 28.4 punti base, 15:30 mediana 64.7 punti base

