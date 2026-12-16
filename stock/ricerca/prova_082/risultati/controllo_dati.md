# Prova 82: controllo dei dati (solo date, righe, buchi; nessun rendimento di strategia)

SPY (dati/SPY.csv, dal 2005): 5033 giorni, 2005-01-03 - 2024-12-31, buchi 0 (colonne Open, Close, Adj Close senza valori mancanti: 0)

fondo | prima data | righe Yahoo | giorni di SPY senza prezzo dopo la prima data | valori <= 0 | salto massimo di un giorno (controllo di spezzamenti)
XLE | 2005-01-03 | 5033 | 0 | 0 | 20.1%
KBE | 2005-11-15 | 4813 | 0 | 0 | 20.2%
IYR | 2005-01-03 | 5033 | 0 | 0 | 20.6%
IYT | 2005-01-03 | 5033 | 0 | 0 | 13.0%
XRT | 2006-06-22 | 4663 | 0 | 0 | 12.5%
XME | 2006-06-22 | 4663 | 0 | 0 | 17.1%
XLP | 2005-01-03 | 5033 | 0 | 0 | 9.4%
XLU | 2005-01-03 | 5033 | 0 | 0 | 12.8%
XLV | 2005-01-03 | 5033 | 0 | 0 | 12.1%

Primo fine mese con il voto calcolabile, per variante: V1 2006-07-31; V2 2006-07-31; V3 2006-07-31; V4 2006-08-31; V5 2005-02-28; V6 2007-07-31
Prima decisione comune a tutte le varianti: 2007-07-31
Date: nessun giorno dopo il 2024-12-31 (vault).
