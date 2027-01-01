# Prova 004 del forex: risultati (solo 2016-2024)

## Riepilogo
**Esame intero: no (anni in perdita 2018; t robusto 0,90 sotto 3; probabilità 0,78 sotto 0,80)** per la versione A, quella che si giudica.

| Condizione | Richiesto | A |
|---|---|---|
| Guadagno netto dopo le spese | positivo | +2,56% l'anno (10.000 $ diventano 12.547 $): sì |
| Anni in perdita | nessuno | 2018 (-5,94%): no |
| t robusto | almeno 3 | 0,90: no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,78: no |

## La prova come è scritta
Vedi `REGOLE.md`: ogni mese comprate le 4 valute col tasso ufficiale più alto e vendute le 4 col più basso fra 15, 0,375 del conto ciascuna, tutto chiuso nelle settimane in cui l'agitazione dei cambi supera il 75° percentile. Letture in `AMBIGUITA.md`.

## Implementazione
`motore.py`, `corri.py`, `analisi.py`, `controllo_mano.py` (in questa cartella). Uscite: `serie_A/B/C.csv`, `operazioni_A/B/C.csv` (una riga per posizione), `analisi.txt`, `varianti.csv`, `controllo_mano.csv`.
Commit al momento del calcolo: quello scritto in `varianti.csv`; i programmi di questa cartella non sono ancora in git. Nessuna casualità nel calcolo (il seme 4 sceglie solo le tre operazioni del controllo a mano).
Comandi: `python3 -m forex.ricerca.prova_004.corri`, poi `python3 -m forex.ricerca.prova_004.analisi`.

## Controllo a mano (fatto prima del calcolo intero)
Tre operazioni scelte a caso, rifatte dai file grezzi dei prezzi, della differenza e dei tassi. Frazioni del valore della posizione; spese di composizione x3; entrata e uscita alle 10:00 di New York (ora legale rispettata).

| Coppia e lato | Entrata (Greenwich) | Uscita | Cambio | Spesa entrata | Spesa uscita | Notti | Interessi |
|---|---|---|---|---|---|---|---|
| EURUSD venduta | 2017-02-01 15:00 | 2017-03-01 15:00 | +2,044% | 0,026% | 0,025% | 28 | +0,021% |
| USDCHF comprata | 2018-07-02 14:00 | 2018-08-01 14:00 | -0,363% | 0,034% | 0,034% | 30 | +0,156% |
| USDZAR venduta | 2019-03-01 15:00 | 2019-04-01 14:00 | -0,351% | 0,103% | 0,100% | 29 | +0,191% |

Differenza, scarto, prezzi e interessi coincidono con `spese.py`, `dati.py` e gli ordini del programma. In più, il conto finale delle tre versioni è stato rifatto con una seconda contabilità (cassa degli ordini, meno spese, più interessi ricalcolati): A 12.546,92 $, B 11.798,08 $, C 13.819,25 $, uguali.

## Versioni provate
Tre (A giudicata; B dieci valute principali; C senza freno), più due controlli che non contano (differenza doppia, margini doppi). Tutte in `varianti.csv`. Nessun errore di calcolo.

| Versione | Rendimento l'anno | Discesa più grande | Sharpe | t robusto | Probabilità | Anni in perdita | Ordini | Posizioni | Leva massima |
|---|---|---|---|---|---|---|---|---|---|
| A | +2,56% | -12,7% | 0,30 | 0,90 | 0,78 | 2018 | 965 | 168 | 3,21 |
| B | +1,86% | -17,3% | 0,28 | 0,83 | 0,76 | 2017, 2018, 2022 | 656 | 120 | 3,17 |
| C | +3,67% | -23,2% | 0,36 | 1,09 | 0,83 | 2018, 2020 | 866 | 28 | 3,27 |
| A, differenza doppia | +2,22% | -13,1% | 0,27 | 0,81 | 0,75 | 2018, 2024 | | | |
| A, margini doppi | -0,45% | -16,9% | 0,01 | 0,02 | 0,46 | 2016, 2017, 2018, 2021, 2022, 2024 | | | |

## Risultati per versione e per anno
Rendimento composto dell'anno, in percento.

| Anno | A | B | C |
|---|---|---|---|
| 2016 | +0,48 | +5,87 | +10,43 |
| 2017 | +1,18 | -7,91 | +1,94 |
| 2018 | -5,94 | -4,15 | -1,85 |
| 2019 | +10,96 | +5,12 | +10,96 |
| 2020 | +5,02 | +3,22 | -12,97 |
| 2021 | +2,37 | +10,21 | +2,30 |
| 2022 | +1,14 | -7,34 | +15,92 |
| 2023 | +8,42 | +1,82 | +8,18 |
| 2024 | +0,31 | +11,88 | +0,96 |

### Cambi, interessi e spese di A (somma sui 9 anni, percento del conto)
Cambi +3,25; interessi incassati +31,85; interessi pagati -4,06; differenza fra i prezzi -2,91; scarto -0,88; netto +27,26. In media l'anno: interessi netti +3,1, cambi +0,36, spese -0,42.
Il dettaglio per anno di A, B e C, per valuta, i giorni particolari e le settimane col freno sono in `analisi.txt`. Il risultato per coppia coincide con quello per valuta (una coppia per valuta).

### Per valuta, A (dollari, tutto compreso)
JPY +1942, SEK +799, AUD +410, MXN +316, ZAR +296, EUR +254, CHF +156, CAD +28, NZD +25, HUF -126, NOK -466, PLN -524, CZK -564. La sterlina non è mai stata scelta.
Lo yen da solo vale il 76% del guadagno netto (46% dei soli guadagni positivi); in B il 113%.

### Accanto, senza decidere
* Freno: chiuso 90 settimane su 470 (2016: 7, 2017: 1, 2018: 21, 2019: 0, 2020: 18, 2021: 3, 2022: 32, 2023: 1, 2024: 7). Spento per mancanza di storia fino al 2 maggio 2016.
* 7 ottobre 2016: A -0,74%; 3 gennaio 2019: -0,23%; 5 agosto 2024: -1,73% (posizioni aperte in tutti e tre). 15 gennaio 2015 fuori dai dati.
* Marzo 2020: A 0,00% (chiusa tutto il mese), C -14,34%.
* Giorni peggiori di A: 7 gennaio 2016 -3,72%, 9 novembre 2016 -3,55%, 10 novembre 2016 -3,15%.

## Sensibilità alle versioni vicine
Senza freno (C) rende di più in media ma con discesa quasi doppia. Con le sole dieci principali (B) gli interessi incassati scendono da 31,85 a 15,28 e gli anni in perdita diventano tre. Con i margini dell'intermediario doppi il guadagno di A sparisce: il risultato dipende molto da quel numero.

## Anomalie e possibili errori
* Settimana 20-24 febbraio 2017 mancante per USDMXN, USDZAR, USDPLN, USDHUF, USDCZK (non è fra i difetti noti del README). Nessun ordine cadeva in quella settimana: le posizioni tenute sono valutate all'ultimo prezzo.
* Buchi del 2023: il prezzo delle 10:00 manca per alcune valute in cinque composizioni (marzo, aprile, maggio, giugno, luglio 2023). In A: 7 chiusure rinviate, 8 aperture rinviate al giorno dopo, 7 aperture o aumenti persi fino all'ordine successivo.
* Nessun errore trovato nei motori o negli strumenti comuni.

## Non verificato
* I margini sugli interessi (0,75% e 2% l'anno) sono quelli del README: non controllati sugli interessi realmente accreditati negli anni.
* Il tasso ufficiale non è sempre quello di mercato (esempio da controllare: fiorino a fine 2022, tabella 13%).
* Differenza fra i prezzi misurata su un mese per anno; lo scarto è una stima.
* Riunioni di banca centrale: nessun calendario usato (vedi lettura 7).
* La revisione indipendente non è stata fatta.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito di A.

## Letture scelte
Vedi `AMBIGUITA.md`.
