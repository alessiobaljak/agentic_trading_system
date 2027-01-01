# Prova 336 — risultati (2016-2024)

Calcolo del 1° gennaio 2027, seme 336. Nessun dato dopo il 31 dicembre 2024.

## Riepilogo
**La prova non passa** la sua lettura. La V1 (fissata) rende il 2,8% l'anno contro il 14,4% dello SPY, con discesa del 49,8% contro 33,7%. **Esame intero: no** (anni in perdita 2021, 2023, 2024; t robusto 0,42). Neppure V2 e V3 passano.

| Condizione della lettura (V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 2,8% contro 14,4%; -49,8% contro -33,7% | no |
| 2a. Probabilità Sharpe sopra lo SPY almeno 0,80 | 0,047 | no |
| 2b. Probabilità della serie differenza, sconto 3 versioni | 0,039 | no |
| 3. Rimescolato: criterio al massimo in 5 giri su 100 | 0 su 100 | sì (poco informativo: non passa neanche la V1) |
| 4. Nessun anno in perdita | 2021, 2023, 2024 | no |
| 4. t robusto da 3 | 0,42 | no |
| 4. Probabilità da 0,80 con sconto | 0,41 | no |

## La prova come è scritta
`REGOLE.md`: si compra chi aveva reagito peggio ai conti precedenti e si vende chi aveva reagito meglio, attorno alla data prevista dell'annuncio; copertura con lo SPY.

## Implementazione
`segnali.py` (candidati, prezzi d'asta, regola 201), `conto.py` (conto, esame, rimescolato), `AMBIGUITA.md`, `numeri.json`, `serie.csv` (rendimenti giornalieri). Nessun commit (lo fa la sessione).
Dati in `dati/p336/` (35 MB): `candidati.parquet`, `aste.parquet`, `aste_spy.parquet`, `calo.parquet`. Annunci letti da `dati/p334/annunci.parquet`.
Per rifare: `python3 -m stock.ricerca.prova_336.segnali candidati` (ricrea anche i file di passaggio), poi `aste`, `calo`, poi `python3 -m stock.ricerca.prova_336.conto`.

## Versioni provate
Tre (V1 fissata, V2, V3), tutte registrate in `varianti.csv`, più cinque conti per versione solo come informazione (prestito 0 e 15%, senza i titoli oggi non facili, scarto 0,05%, debito compensato). Nessun errore o interruzione del conto.

## Risultati per versione
| | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| Operazioni (comprate + vendute) | 3838 (1847 + 1991) | 7651 (3708 + 3943) | 4710 (2268 + 2442) |  |
| Rendimento l'anno | 2,8% | 6,9% | 17,8% | 14,4% |
| Discesa più grande | -49,8% | -24,2% | -53,1% | -33,7% |
| Sharpe su 252 giorni | 0,24 | 0,58 | 0,75 | 0,84 |
| Sharpe oltre i contanti | 0,15 | 0,43 | 0,67 | 0,73 |
| Da 10.000 $ a | 12861 $ | 18141 $ | 43722 $ | 33525 $ |
| Probabilità Sharpe sopra SPY | 0,047 | 0,197 | 0,430 |  |
| Probabilità differenza (sconto) | 0,039 | 0,038 | 0,391 |  |
| Probabilità dell'esame (sconto) | 0,413 | 0,711 | 0,899 |  |
| t robusto (controllo a 65 giorni) | 0,42 (0,43) | 1,18 (1,14) | 1,91 (1,76) |  |
| Rimescolato: criterio passato su 100 | 0 | 0 | 1 |  |
| Rimescolato: rendimento medio (min; max) | -3,1% (-12,4; 9,5) | -0,2% (-8,9; 9,5) | -2,0% (-13,2; 23,9) |  |
| Giri rimescolati battuti | 90 | 97 | 99 |  |
| Media per operazione, comprate | 0,59% | 0,58% | 0,82% |  |
| Media per operazione, vendute | -0,30% | -0,20% | 0,01% |  |
| Spese: commissioni e tasse / scarto / prestito / debito ($) | 1555 / 27 / 1688 / 6 | 1499 / 29 / 1687 / 1 | 3352 / 35 / 2662 / 12 |  |
| Spese l'anno sul conto | 2,3% | 2,1% | 2,5% |  |
| Interessi sui contanti ($) | 1677 | 1931 | 4019 |  |
| Comprato / venduto medio sul conto | 32% / 34% | 33% / 33% | 30% / 32% |  |
| Lordo massimo (giorni sopra 200%) | 214% (71) | 208% (30) | 217% (82) |  |
| Saltate: gamba piena / regola 201 / azione troppo cara / senza barra | 1360 / 11 / 9 / 7 | 2761 / 14 / 41 / 14 | 1411 / 23 / 5 / 0 |  |
| Correlazione con lo SPY | 0,05 | 0,05 | 0,01 |  |

## Per anno
Rendimento composto (discesa nell'anno).

| Anno | V1 | V2 | V3 | SPY | Contanti |
|---|---|---|---|---|---|
| 2016 | 9,2% (-14,8%) | 17,7% (-9,2%) | 11,1% (-14,3%) | 12,0% (-10,3%) | 0,3% |
| 2017 | 46,1% (-15,1%) | 29,5% (-8,0%) | 48,1% (-14,7%) | 21,7% (-2,6%) | 0,9% |
| 2018 | 2,3% (-22,2%) | 17,2% (-7,7%) | 31,3% (-14,6%) | -4,6% (-19,3%) | 1,9% |
| 2019 | 3,1% (-24,3%) | -3,9% (-16,9%) | -3,5% (-40,6%) | 31,2% (-6,6%) | 2,1% |
| 2020 | 12,0% (-17,3%) | 9,6% (-19,6%) | 31,7% (-26,8%) | 18,3% (-33,7%) | 0,4% |
| 2021 | -11,2% (-18,8%) | -1,8% (-7,3%) | -11,0% (-25,6%) | 28,7% (-5,1%) | 0,0% |
| 2022 | 9,0% (-18,0%) | 3,4% (-13,6%) | 56,2% (-11,7%) | -18,2% (-24,5%) | 2,0% |
| 2023 | -15,0% (-33,4%) | -1,5% (-16,6%) | 27,6% (-27,2%) | 26,2% (-10,0%) | 5,2% |
| 2024 | -17,2% (-28,5%) | -3,6% (-12,8%) | -10,3% (-37,8%) | 24,9% (-8,4%) | 5,1% |

V1, operazioni per anno (comprate / vendute, media per operazione):

* 2016: 152 / 168; comprate 0,89%, vendute -0,20%
* 2017: 218 / 227; comprate 0,78%, vendute 1,09%
* 2018: 218 / 229; comprate -0,05%, vendute 0,58%
* 2019: 221 / 245; comprate 1,15%, vendute -0,89%
* 2020: 218 / 227; comprate 1,25%, vendute -0,33%
* 2021: 178 / 215; comprate -0,69%, vendute -0,05%
* 2022: 198 / 214; comprate 0,60%, vendute -0,15%
* 2023: 219 / 235; comprate 0,58%, vendute -1,14%
* 2024: 225 / 231; comprate 0,66%, vendute -1,48%

## Sensibilità alle versioni vicine e ai costi
Ogni riga: rendimento l'anno; discesa; probabilità Sharpe sopra SPY; anni in perdita. **Nessuna variante di costo cambia l'esito.**

| | V1 | V2 | V3 |
|---|---|---|---|
| Prestito zero | 4,1%; -48,5%; 0,06; 2021, 2023, 2024 | 8,0%; -21,9%; 0,27; 2019, 2021, 2023, 2024 | 18,9%; -52,6%; 0,47; 2019, 2021, 2024 |
| Prestito 15% | -2,0%; -55,6%; 0,01; 2018, 2019, 2021, 2023, 2024 | 2,0%; -34,4%; 0,03; 2019, 2021, 2022, 2023, 2024 | 12,5%; -55,5%; 0,25; 2019, 2021, 2024 |
| Senza i titoli oggi non facili | 2,5%; -49,2%; 0,04; 2021, 2023, 2024 | 3,6%; -27,7%; 0,05; 2019, 2021, 2022, 2023, 2024 | 14,8%; -56,7%; 0,34; 2021, 2024 |
| Scarto 0,05% per lato | -1,4%; -53,9%; 0,01; 2018, 2019, 2021, 2023, 2024 | 2,3%; -33,4%; 0,04; 2019, 2021, 2022, 2023, 2024 | 11,9%; -55,5%; 0,23; 2019, 2021, 2024 |
| Debito compensato | 2,8%; -49,8%; 0,05; 2021, 2023, 2024 | 6,9%; -24,2%; 0,20; 2019, 2021, 2023, 2024 | 17,8%; -53,1%; 0,43; 2019, 2021, 2024 |

V2 (decimi al 20 e 80) rende di più e scende meno della V1 ma resta metà dello SPY. V3, che usa la data vera (non conoscibile in anticipo), rende 17,8% ma con discesa del 53,1%: anche il limite alto non passa.

## Anomalie e possibili errori
* Nessun errore trovato nei motori o negli strumenti comuni.
* Controllo a parte: i rendimenti medi per operazione calcolati con le aste e con le barre coincidono (un solo caso per tipo differisce oltre il 5%). Nella V1, prima dei limiti di posti: comprati +0,47% (+0,31% oltre lo SPY), centro +0,17%, venduti +0,19% (-0,02% oltre lo SPY).
* Data stimata: la R vera cade fra P-1 e P+2 nel 72% dei casi candidati (70% delle operazioni V1). Il 30% delle operazioni non contiene l'annuncio.
* Operazioni effettive circa 430 l'anno (le regole ne stimavano 600): il limite di 10 per gamba scarta 1.360 candidati su 5.225, perché gli annunci si ammassano in poche settimane.
* Il lordo supera il 200% in alcuni giorni (massimo 214-217%): il limite vale all'apertura sul conto della sera prima, poi i prezzi si muovono. Margine minimo mai violato.
* 13-15 operazioni per versione oltre il 50% in 3-4 sedute; le cinque maggiori della V1 sono movimenti veri attorno ai conti (UPST, CLSK, VERU, SFIX, CVNA), quattro su cinque dalla parte venduta.
* Prezzi d'asta mancanti: 232 casi candidati su 26.314 chiusi sulla barra con 0,05% di scarto (nelle operazioni V1: 20).
* Regola 201: per 310 casi su 43.411 manca il prezzo delle 15:45 e vale la chiusura del giorno (sapendo un quarto d'ora in più). Le vendite eseguite con un minimo di P-2 sotto -10% sono 8 (V1), 14 (V2), 13 (V3).
* «Facile da prestare» è il segno di oggi, non del giorno.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Non verificato
Nessuna revisione indipendente; nessuna prova sul 2025-2026; i prezzi d'asta e il prestito non sono provati con ordini veri; universo di 1.000 società al posto di «quelle con opzioni»; completezza del file degli annunci presa come detta.

## Letture delle regole
Tutte in `AMBIGUITA.md`, scritte alle 09:56 del 1° gennaio 2027, prima di ogni rendimento, con la tabella di dove sta ogni costo.
