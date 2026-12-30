# Prova 255: risultati (30 dicembre 2026, solo 2016-2024)

## Riepilogo
**Non passa.** La versione fissata (V1) rende meno dello SPY, con una discesa peggiore. **Esame intero: no** (t robusto 1,86, con i giorni veri 1,64; due anni in perdita: 2018 e 2022). Il 2025-2026 non è stato visto.

## La prova come è scritta
`REGOLE.md`: quando il rapporto HYG/IEF è sotto la sua media di 126 sedute, corto sulle 20 società con più debito in scadenza entro 12 mesi (sull'attivo), lungo sulle 20 con meno, sopra lo SPY. Decisione a fine mese, ordini all'asta d'apertura.

## Implementazione
`dati.py` (debito e copertura), `prova.py` (aste, controlli, conto, esame). Universo, matrici dei prezzi e HYG/IEF riusati da `dati/p249/`. Dati di passaggio in `dati/p255/` (7 MB; il file unico di EDGAR da 1,4 GB è cancellato). Niente è salvato in git (vietato dall'incarico); che le regole fossero salvate in git prima del calcolo non è verificato.

## Copertura (prima di ogni rendimento)
571,6 società su 1.000 in media (minimo 531, massimo 603): passa il minimo di 500. Con un dato maggiore di zero 502. Per voce in media: 337, 118, 117. Età mediana del dato: 92 giorni dalla fine del periodo, 59 dal deposito. Per anno e per voce: `copertura_per_anno.csv`; per mese: `copertura.csv`.
Luce accesa 31 mesi su 104 (2016: 0, 2017: 1, 2018: 4, 2019: 8, 2020: 6, 2021: 3, 2022: 5, 2023: 2, 2024: 2).
Scarico controllato: le voci in comune con la 249 coincidono riga per riga (234.545 righe).

## Varianti provate
3 versioni, più 3 solo per informazione, tutte in `varianti.csv`. 100 giri di rimescolamento in `rimescolati.csv`.

## Risultati 2016-2024 (conto da 10.000 $)
| Versione | Annuo | Totale | Discesa | Sharpe | t robusto (giorni veri) | Prob. Sharpe sopra SPY | Prob. differenza scontata |
|---|---|---|---|---|---|---|---|
| SPY | 14,63% | 240,9% | -33,7% | 0,86 | | | |
| **V1** | 11,16% | 158,7% | -38,3% | 0,65 | 1,86 (1,64) | 0,254 (0,28) | 0,003 |
| V2 | 11,91% | 174,8% | -37,6% | 0,69 | 1,96 (1,76) | 0,301 (0,32) | 0,010 |
| V3 | 8,33% | 105,2% | -38,4% | 0,49 | 1,36 (1,19) | 0,120 (0,15) | 0,003 |
| V1 prestito zero | 11,63% | 168,6% | -37,9% | 0,67 | | | |
| V1 senza uscite dalla borsa | 11,57% | 167,5% | -39,6% | 0,65 | | | |
| V1 debito compensato | 12,01% | 177,0% | -37,9% | 0,69 | | | |

Lo Sharpe della tabella è sul rendimento intero; nell'esame (oltre gli interessi) V1 0,55 contro 0,74 dello SPY. La probabilità della sola serie di V1 è 0,91: viene quasi tutta dallo SPY che tiene sotto.

Per anno (%):
| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 13,9 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| V1 | 13,8 | 21,5 | -6,2 | 25,3 | 10,3 | 27,3 | -21,8 | 19,8 | 21,1 |
| V2 | 13,8 | 23,0 | -7,4 | 27,9 | 9,7 | 26,9 | -17,2 | 19,4 | 20,3 |
| V3 | 5,1 | 17,3 | -13,7 | 26,6 | 5,8 | 39,0 | -24,8 | 11,8 | 23,1 |

Anni in perdita oltre gli interessi, col guadagno composto: 2018 e 2022 per tutte e tre (gli stessi della somma).

## La lettura scritta prima (V1)
1. Più dello SPY con discesa non peggiore: **no** (158,7% contro 240,9%; -38,3% contro -33,7%).
2. Le due probabilità almeno 0,80: **no** (0,254 e 0,003).
3. Rimescolato, il criterio 1 passa al massimo 5 volte su 100: **no** (9 volte). V1 rende più di soli 3 giri su 100 (mediana dei giri 202,8%, massimo 280,8%).
4. Esame intero: **no**.

Cause di fallimento scritte prima: copertura sufficiente. Senza il 2020 V1 fa 134,7% contro 188,1% dello SPY: non c'è un guadagno, né nel 2020 né fuori.
Concentrazione nei mesi accesi: corti 52% industria (SIC 20-39) e 29% servizi; il primo gruppo a due cifre è il 73 (servizi alle imprese e programmi) con il 19%. Lunghi 55% industria; primo gruppo il 28 (chimica e farmaci) con il 17%.

Spiegazione del segno: nei 31 mesi accesi i titoli venduti sono saliti in media del 2,50% al mese e quelli comprati dell'1,14% (controllo separato, al lordo delle spese).

## Conti
V1: 620 posti corti chiesti, 40 non aperti (1 senza barra, gli altri 39 per la quota intera); spese 309 $, interessi 1.513 $, prestito 554 $, 1.734 ordini, nessuna chiusura per margine. 16% dei posti corti (tutti i mesi) è di società oggi non più attive.

Voce aggiunta nel README durante il lavoro (adesione a un'operazione volontaria, 100 $ l'una): la strategia non aderisce a nessuna operazione, quindi vale zero.

## Anomalie e possibili errori di dati
* DuPont (DD): voce 3 depositata nel 2022 a 2.800 miliardi di dollari (attivo 44). Errore del documento, tenuto come depositato (le regole non prevedono filtri). Segnali di novembre 2022 - gennaio 2023, tutti a luce spenta: tocca solo la V3.
* 396 righe di debito negativo scartate. 7 punteggi oltre 1 (DD, Ultra Petroleum, Humanigen), su 59.451.
* 6 salti oltre il 50% in un giorno fra i titoli tenuti (CPXX, DRYS, OXY, RDBX, CVNA, PHUN): tenuti come veri, non ricontrollati su una seconda fonte.
* 1 titolo senza barra all'entrata, 14 serie finite dentro il mese, 2 aste mancanti, nessuna asta lontana oltre il 5% dalla barra.

Le tre voci qui sopra (copertura, DuPont, controlli) dovevano essere aggiunte ad `AMBIGUITA.md` prima dei rendimenti: il comando di aggiunta è stato bloccato dal controllo delle aree e non è stato rifatto in altro modo. La scelta su DuPont era stata presa prima del calcolo, ma non ne resta un'ora scritta.

## Non verificato
* Prestabilità: segno di Alpaca di oggi, non del giorno.
* Barre e aste chieste senza `asof` (il README lo chiede per i titoli usciti dalla borsa).
* Quote frazionarie sugli ordini «opg» dei lunghi.
* Nessuna revisione indipendente del codice.

## Varianti non previste che proporrei
Nessuna. Rovesciare il segno dopo aver visto il risultato sarebbe adattamento.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Le 18 di `AMBIGUITA.md`, più le tre annotazioni della sezione «Anomalie».
