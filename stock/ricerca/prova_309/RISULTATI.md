# Prova 309: vendere allo scoperto chi annuncia una svalutazione pesante (8-K, voce 2.06). Risultati

Calcolata il 31 dicembre 2026. Solo dati fino al 31 dicembre 2024.

## Riepilogo
* La versione fissata (V1) **non passa**: perde il 2,39% l'anno contro il 14,41% dello SPY degli stessi giorni, con discesa -39,2% contro -33,7%.
* **Esame intero: no** (netto non positivo; t robusto -1,28; probabilità 0,00; anni in perdita 2016, 2019, 2021, 2022, 2024).
* V2 e V3 non passano. Il 2025-2026 non è stato aperto.

## La prova come è scritta
`REGOLE.md` (congelato). Si vende allo scoperto chi pubblica un 8-K con la voce 2.06, si compra IWM per lo stesso valore, si tiene 126 sedute.

## Implementazione
`scarica.py` (voci 2.06 dallo zip della SEC), `dati.py` (prezzi, universo, eventi), `conto.py` (conto, esame, rimescolato). Non salvati in git (commit a cura della sessione principale). Seme 309.
Dati in `stock/ricerca/dati/p309/` (256 KB; lo zip è stato cancellato). Una sola richiesta alla SEC, nessuna ad Alpaca.

## Controlli dei dati
* 1.537 comunicati 2015-2024; di questi circa 700 (2018-2019) sono **prove interne della SEC** («PRODUCTION DATA IN QA»), tolte. Dal 2016 restano 755 comunicati di 603 società.
* Dopo i filtri 434 eventi (295 società), sopra il minimo di 200. Per anno: 59, 60, 43, 73, 56, 34, 30, 39, 40.
* 115 società con comunicato non hanno nessuna serie di prezzi nel legame (in parte non quotate).
* Un solo salto oltre +100% in un giorno dentro una posizione (APRN, 29 settembre 2023, +135%): uguale nel prezzo grezzo, è un'offerta di acquisto.
* Nomi e serie di 10 posizioni a caso combaciano.

## Versioni provate
Tre (V1, V2, V3), tutte registrate in `varianti.csv`, con le righe «solo informazione» (prestito zero, debito compensato) e il rimescolato.

## Risultati per versione
| | V1 (fissata) | V2 | V3 | SPY |
|---|---|---|---|---|
| Operazioni (vendite aperte) | 293 | 300 | 266 | - |
| Rendimento l'anno | -2,39% | 10,80% | -1,98% | 14,41% |
| Discesa più grande | -39,2% | -30,9% | -41,1% | -33,7% |
| Sharpe su 252 giorni | -0,23 | 0,66 | -0,19 | 0,84 |
| Conto finale da 10.000 $ | 8.047 | 25.126 | 8.354 | 33.525 |
| Spese totali ($) | 2.086 | 4.587 | 1.861 | - |
| di cui prestito / debito | 1.855 / 1 | 1.355 / 3.049 | 1.654 / 1 | - |
| Criterio del proprietario | no | no | no | - |
| Probabilità di Sharpe sopra lo SPY (giorni veri) | 0,000 (0,000) | 0,258 (0,290) | 0,001 (0,001) | - |
| Probabilità sulla differenza, con sconto (giorni veri) | 0,005 (0,005) | 0,009 (0,009) | 0,005 (0,005) | - |
| Probabilità dell'esame con sconto (giorni veri) | 0,004 (0,004) | 0,575 (0,575) | 0,005 (0,005) | - |
| t robusto (giorni veri) | -1,28 (-1,28) | 1,93 (1,64) | -1,18 (-1,18) | - |
| Anni in perdita oltre gli interessi | 5 | 2 | 6 | - |
| Prestito zero, l'anno | -0,02% | 11,88% | -0,83% | - |
| Debito compensato, l'anno | -2,39% | 13,14% | -1,98% | - |

Segnale rimescolato (V1, 100 giri): il criterio 1 passa **0** volte su 100 (condizione soddisfatta, ma non vuol dire niente perché la vera non passa). Rendimento mediano a caso -1,49% l'anno (dal 5° al 95° centesimo: da -6,3% a +3,2%); 41 giri su 100 fanno peggio della V1.

## Per anno (conto / oltre gli interessi)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | -3,0 / -3,4 | 10,3 / 10,0 | -2,5 / -2,8 | 12,0 |
| 2017 | 4,6 / 3,7 | 21,1 / 20,2 | 1,4 / 0,5 | 21,7 |
| 2018 | 7,2 / 5,2 | -4,9 / -6,9 | 7,5 / 5,5 | -4,6 |
| 2019 | -4,7 / -6,8 | 25,1 / 23,1 | -1,8 / -3,9 | 31,2 |
| 2020 | 0,9 / 0,6 | 18,6 / 18,2 | -3,6 / -4,0 | 18,3 |
| 2021 | -24,3 / -24,3 | 10,8 / 10,7 | -23,3 / -23,3 | 28,7 |
| 2022 | -4,7 / -6,7 | -21,6 / -23,6 | -1,7 / -3,7 | -18,2 |
| 2023 | 6,8 / 1,7 | 26,2 / 21,1 | 11,0 / 5,8 | 26,2 |
| 2024 | -0,1 / -5,2 | 21,6 / 16,5 | -0,8 / -5,9 | 24,9 |

Gli anni in perdita contati col composto sono gli stessi contati con la somma.

## Quanto è venduta davvero la gamba
| | V1 | V2 | V3 |
|---|---|---|---|
| Eventi | 434 | 434 | 353 |
| Aperte | 293 | 300 | 266 |
| Società già in posizione | 38 | 37 | 28 |
| Senza posto (20 posizioni) | 74 | 96 | 50 |
| Oltre il 200% | 29 | 0 | 9 |
| Saltate per la quota intera | 0 | 1 | 0 |
| Valore venduto sul voluto, all'apertura | 94,7% | 93,0% | 94,5% |
| Venduto medio sul conto | 71% | 30% | 63% |
| Posizioni medie | 15,8 | 16,2 | 14,2 |

Uscite per fine della serie: 4 nella V1. Chiusure forzate: nessuna.

## Da dove viene il risultato (V1)
In media per posizione il titolo venduto è salito del 7,4% e IWM del 7,4%: nessuna differenza da raccogliere. Restano le spese (soprattutto il prestito). Con prestito zero il conto è fermo (-0,02% l'anno). Le perdite più grosse sono titoli depressi risaliti molto (OLN 2020-2021, FLR 2020-2021, EXTN 2016-2017, PLUG 2021, SWBI 2020).

## Sensibilità alle versioni vicine
Solo quelle dichiarate. V3 (senza la voce 2.02) è quasi uguale alla V1.

## Anomalie e possibili errori
* Nel file della SEC ci sono comunicati di prova (società dal numero 1068125 al 1068128): chi usa le voci degli 8-K deve toglierli.
* Il codice di settore è quello di oggi (l'unico disponibile).
* L'esposizione dopo l'apertura arriva al 224% (V3): il limite del 200% vale quando si apre, come da regole; il margine non è mai scattato.
* Il prestito al 3% vale per tutti: non si sa quali titoli erano difficili da prestare.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Cosa non è verificato
Nessun revisore indipendente; nessun secondo calcolo del motore; l'elenco dei comunicati non è confrontato con la ricerca a testo pieno della SEC (solo l'ordine di grandezza: circa 84 l'anno contro i 50-100 delle regole); il segno di prestabilità storico non esiste.

## Letture delle regole
Tutte in `AMBIGUITA.md` (15 punti, scritti prima di ogni rendimento), con il posto di ogni costo.
