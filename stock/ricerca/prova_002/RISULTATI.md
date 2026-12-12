# Prova 2: il giro del mese su SPY, risultati (periodo di sviluppo, fino al 31 dicembre 2024)

Codice: `prova.py` (esame importato da `prova_001/esame.py`, non modificato); numeri completi in `risultati/risultati.json`; registro `varianti.csv`; scelte in `VERIFICA.md`. Non giudico la credibilità. Famiglie = 1 (niente sconto), Sharpe su 252 giorni senza tasso senza rischio, serie giornaliera intera con zero fuori mercato. Ultimo giro (dicembre 2024) non fatto: uscirebbe nel 2025 (periodo chiuso). Controlli dati: 8038 giorni dal 1993-01-29 al 2024-12-31, nessun valore vuoto, nessun salto oltre il 15%, buchi oltre 4 giorni solo 2001-09-17, 2007-01-03, 2012-10-31 (chiusure vere note, lontane dai cambi mese rilevanti).

## Esito secondo l'esame delle regole (con i costi)
* 1 T-1 -> 3o giorno: NON PASSA: anni non positivi 1993,1994,1998,2002,2007,2008,2011,2014,2015,2016,2018,2022,2024; t robusto 2.53 sotto 3; Sharpe NON più alto dello SPY tenuto
* 2 T-1 -> 1o giorno: NON PASSA: anni non positivi 1994,1998,2002,2009,2011,2014,2015,2019,2021,2022,2024; t robusto 1.84 sotto 3; Sharpe NON più alto dello SPY tenuto
* 3 T-4 -> 3o giorno: NON PASSA: anni non positivi 1998,2002,2007,2021,2024; Sharpe più alto dello SPY tenuto

## Tabella

| Variante | Costi | Giorni | Giri | Rend. annuo (composto) | Sharpe | Discesa max | t robusto (20) | t robusto (65) | Prob. non fortuna | Guad. medio/giro | Giri in guadagno | Anni non positivi | Costo/giro |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 T-1 -> 3o giorno | con costi | 8020 | 382 | 3.04% | 0.42 | -18.47% | 2.53 | 2.55 | 0.994 | 0.27% | 56.54% | 1993,1994,1998,2002,2007,2008,2011,2014,2015,2016,2018,2022,2024 | 0.02% |
| 1 T-1 -> 3o giorno | senza costi | 8020 | 382 | 3.31% | 0.45 | -18.36% | 2.73 | 2.75 | 0.996 | 0.29% | 57.59% | 1993,1994,1998,2002,2008,2011,2014,2015,2016,2018,2022,2024 | 0.00% |
| 2 T-1 -> 1o giorno | con costi | 8020 | 382 | 1.67% | 0.32 | -15.14% | 1.84 | 1.84 | 0.963 | 0.15% | 58.38% | 1994,1998,2002,2009,2011,2014,2015,2019,2021,2022,2024 | 0.02% |
| 2 T-1 -> 1o giorno | senza costi | 8020 | 382 | 1.94% | 0.36 | -14.46% | 2.10 | 2.11 | 0.979 | 0.17% | 58.64% | 1994,1998,2002,2009,2011,2014,2015,2019,2021,2022,2024 | 0.00% |
| 3 T-4 -> 3o giorno | con costi | 8023 | 382 | 6.88% | 0.68 | -21.77% | 4.30 | 4.48 | 1.000 | 0.59% | 62.04% | 1998,2002,2007,2021,2024 | 0.02% |
| 3 T-4 -> 3o giorno | senza costi | 8023 | 382 | 7.16% | 0.70 | -21.66% | 4.46 | 4.64 | 1.000 | 0.61% | 62.30% | 1998,2002,2007,2021,2024 | 0.00% |

## Confronto con lo SPY comprato e tenuto (stessi giorni, con costi) e giorni a mercato

| Variante | Sharpe variante | Sharpe SPY | Rend. annuo SPY | Discesa SPY | Prob. di battere lo SPY | Quota giorni a mercato | Sharpe solo giorni a mercato |
|---|---|---|---|---|---|---|---|
| 1 T-1 -> 3o giorno | 0.42 | 0.63 | 10.46% | -55.19% | 0.104 | 19.05% | 0.99 |
| 2 T-1 -> 1o giorno | 0.32 | 0.63 | 10.46% | -55.19% | 0.039 | 9.53% | 1.09 |
| 3 T-4 -> 3o giorno | 0.68 | 0.63 | 10.51% | -55.19% | 0.616 | 33.33% | 1.19 |

## Anni 2020-2024 a parte (con costi)

| Variante | Giri | Rend. annuo | Sharpe | Discesa max | t robusto | Guad. medio/giro | Anni non positivi |
|---|---|---|---|---|---|---|---|
| 1 T-1 -> 3o giorno | 60 | 3.09% | 0.40 | -9.99% | 1.02 | 0.28% | 2022,2024 |
| 2 T-1 -> 1o giorno | 60 | 0.34% | 0.09 | -9.63% | 0.20 | 0.05% | 2021,2022,2024 |
| 3 T-4 -> 3o giorno | 60 | 7.41% | 0.68 | -10.21% | 1.98 | 0.63% | 2021,2024 |

## Varianti: elenco, sensibilità
3 varianti (6 righe con e senza costi) in `varianti.csv`. La variante 3 (7 giorni) ha i numeri migliori, la 2 (2 giorni) i peggiori: lo Sharpe sale con i giorni a mercato; non c'è una variante migliore scelta a posteriori oltre a quanto scritto qui.

## Anomalie
Nessun errore di motore o dati. Nota: l'esame conta anche 1993 (anno parziale). Il numero dei giri è 382 per tutte (febbraio 1993 - novembre 2024).

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Letture delle regole scelte
Vedi `VERIFICA.md`, punti 1-10 (ultimo giro tolto, serie giornaliera con zeri, costo entrata/uscita sui giorni, anni sulla media x252, famiglie = 1).

## Domande aperte
* Il t robusto e la probabilità si calcolano sulla serie con gli zeri (80-95% del tempo fuori mercato): è la lettura delle regole, ma lo Sharpe sui soli giorni a mercato è molto più alto; va bene come scritto?
