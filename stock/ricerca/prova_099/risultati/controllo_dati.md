# Controllo dei dati (prova 99)

* Calendario 2016-01-04 - 2024-12-31 (2264 giorni); ultimo giorno <= 31/12/2024: True.

| coppia | giorni con entrambi | primo - ultimo | rapporto usato | scarto aggiustato-grezzo (max-min) | salto >15% | fine | giorni idonei | corti vendibili (A,B) |
|---|---|---|---|---|---|---|---|---|
| GOOG/GOOGL | 2264 | 2016-01-04 - 2024-12-31 | grezzo | 0.0005 | no | 2024-12-31 | 2054 | (True, True) |
| FOX/FOXA | 2264 | 2016-01-04 - 2024-12-31 | grezzo | 0.0057 | no | 2024-12-31 | 2054 | (True, True) |
| NWS/NWSA | 2264 | 2016-01-04 - 2024-12-31 | grezzo | 0.0037 | no | 2024-12-31 | 2054 | (True, True) |
| UA/UAA | 2198 | 2016-04-08 - 2024-12-31 | grezzo | 0.0000 | 2016-12-07 | 2016-12-06 | 1992 | (True, True) |
| BF.A/BF.B | 2264 | 2016-01-04 - 2024-12-31 | grezzo (BF.A: fattore di BF.B) | 0.0000 | no | 2024-12-31 | 0 | (True, True) |
| LEN/LEN.B | 2264 | 2016-01-04 - 2024-12-31 | aggiustato | 0.0152 | no | 2024-12-31 | 0 | (True, False) |
| DISCA/DISCK | 1579 | 2016-01-04 - 2022-04-08 | grezzo | 0.0000 | no | 2022-04-08 | 1383 | (False, False) |
| LBTYA/LBTYK | 2264 | 2016-01-04 - 2024-12-31 | aggiustato | 0.0168 | no | 2024-12-31 | 2054 | (True, True) |
| VIA/VIAB | 988 | 2016-01-04 - 2019-12-04 | aggiustato | 0.0131 | no | 2019-12-04 | 0 | (True, False) |
| HEI/HEI.A | 2264 | 2016-01-04 - 2024-12-31 | grezzo | 0.0030 | no | 2024-12-31 | 1221 | (True, True) |
| Z/ZG | 2264 | 2016-01-04 - 2024-12-31 | grezzo | 0.0000 | no | 2024-12-31 | 2054 | (True, True) |
| CWEN/CWEN.A | 1583 | 2018-09-17 - 2024-12-31 | aggiustato | 0.0192 | no | 2024-12-31 | 676 | (True, False) |
| RDS.A/RDS.B | 1530 | 2016-01-04 - 2022-01-28 | aggiustato | 0.0295 | no | 2022-01-28 | 1321 | (False, False) |

* Salto: la coppia esce da quel giorno per sempre. UA/UAA: i prezzi dei due simboli si scambiano il 2016-12-07 (prima non ha 200 giorni in comune): mai in posizione.
* Corti vendibili = elenco Alpaca di oggi (prudente); assenti dall'elenco = non vendibili.
* Placebo: 1000 estrazioni, seme 7, coppie saltate (nessuna coppia trovata in 50 tentativi o ripetuta): 1374.
* V1: operazioni 371 (prima del tetto 377, tolte 6), coppie con operazioni 7.
* V2: operazioni 702 (prima del tetto 714, tolte 12), coppie con operazioni 7.
* V3: operazioni 178 (prima del tetto 180, tolte 2), coppie con operazioni 7.
* V4: operazioni 308 (prima del tetto 313, tolte 5), coppie con operazioni 7.
* V5: operazioni 368 (prima del tetto 375, tolte 7), coppie con operazioni 7.
