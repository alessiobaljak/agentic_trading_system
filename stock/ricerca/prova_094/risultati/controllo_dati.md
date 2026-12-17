# Controllo dei dati (prova 94)

* Righe simbolo-mese dell'universo (rango 0-999, feb 2016 - dic 2024): grandi 53500, piccole 53500.
* Quota con CIK: grandi 95.3%, piccole 74.1%; con SIC (entrano): grandi 95.3%, piccole 74.0%.
* Calendario: 2016-01-04 - 2024-12-31 (2264 giorni); ultimo giorno <= 31/12/2024: True.
* Mesi con universo: 107; settori ammessi per mese (almeno 6 societa', 1 grande, 1 piccola): minimo 28, massimo 39; piccole per mese con SIC: mediana 375, grandi: 474.

## Per variante

| variante | periodi | settori ammessi medi | lunghe medie | corte medie | periodi senza posizioni | ordini | lordo annuo | costo annuo | prestito annuo |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 465 | 34.1 | 17.9 | 17.9 | 0 | 31052 | 1.74% | 2.87% | 0.99% |
| V2 | 2244 | 34.0 | 18.2 | 17.6 | 0 | 150862 | -8.54% | 13.94% | 0.99% |
| V3 | 116 | 34.1 | 18.3 | 16.1 | 0 | 7626 | -6.63% | 0.74% | 0.99% |
| V4 | 407 | 34.1 | 11.7 | 11.7 | 58 | 20825 | 2.76% | 1.91% | 0.62% |
| V5 | 417 | 34.1 | 7.6 | 7.7 | 48 | 13299 | 1.81% | 2.59% | 0.89% |

* Controllo a caso: 1000 estrazioni, seme 7; Sharpe mediano -0.438, p95 0.073.
