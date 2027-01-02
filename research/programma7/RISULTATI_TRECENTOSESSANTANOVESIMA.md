# Risultati della prova 369: vendere le monete con il funding instabile

## Riepilogo
Nessuna delle tre versioni passa l'esame (2021-2024). A: conto -6,8% composto (+4,2% come somma delle settimane), t robusto 0,08. B: -43,7%, t -0,60. C: -12,5%, t -0,03. Periodo chiuso non aperto e non letto.

## La prova come è scritta
Regole `TRECENTOSESSANTANOVESIMA.md` con la sezione «Chiuso prima del calcolo» (commit 00ef414b). A: vendute il quinto col funding più instabile, comprate il quinto più stabile. B: stesse vendite, comprato Bitcoin. C: come A, instabilità sulle variazioni giornaliere. Lunedì all'apertura, metà conto per lato, 1.000 USDT.

## Implementazione
`research/programma7/trecentosessantanovesima.py` (`calcolo`, poi `caso`), dati solo da `research/src/lettori.py`, seme 369. Non committato. File in `risultati_trecentosessantanovesima/`: `settimane_`, `giorni_`, `operazioni_` per versione, `misure.json`, `caso.json`, `caso_*.csv`.
Dopo il calcolo ho aggiunto al programma solo il conteggio delle aperture saltate per moneta (non cambia i risultati; `misure.json` è di prima).

## Versioni provate
Tre (A principale, B, C), una riga ciascuna in `research/trials/369.csv`. Nessun'altra versione.

## Esame
| Condizione | A | B | C |
|---|---|---|---|
| Netto positivo (somma) | +4,2% sì | -39,0% no | -1,9% no |
| Anni 2021 / 2022 / 2023 / 2024 (somma delle settimane) | +2,6 / +16,8 / -28,8 / +13,5 no | -81,9 / +29,2 / -11,3 / +25,0 no | -2,3 / +13,8 / -27,2 / +13,8 no |
| t robusto (da 3) | 0,08 no | -0,60 no | -0,03 no |
| Probabilità che non sia fortuna (da 0,80) | 0,53 no | 0,27 no | 0,49 no |

Settimane: 208 (4 gennaio 2021 - 29 dicembre 2024). Fuori esame: 1-3 gennaio 2021 zero; 30 dicembre 2024 solo le spese di uscita (-0,05%/-0,06%).

## Risultati per versione
| | A | B | C |
|---|---|---|---|
| Conto composto | -6,8% | -43,7% | -12,5% |
| Prezzo (somma) | +35,0% | -21,9% | +27,6% |
| Funding | -24,2% | -14,7% | -24,0% |
| Spese | 8,4% | 4,2% | 8,1% |
| Discesa più grande | -46,9% | -62,1% | -42,8% |
| Discesa ai prezzi peggiori del giorno | -53,6% | -64,5% | -47,3% |
| Sharpe 52 settimane / 365 giorni | 0,04 / 0,03 | -0,32 / -0,35 | -0,02 / -0,05 |
| Senza la settimana migliore, composto | -19,1% | -50,5% | -27,5% |
| Operazioni | 2.189 | 1.037 | 2.109 |
| Costo medio per lato | 0,070% | 0,069% | 0,070% |

### Per anno (percentuali del conto; netto composto, le altre voci sono somme dei giorni)
| Versione, anno | Netto | Prezzo | Spese | Funding | Lato comprato | Lato venduto | Discesa | Operazioni | Durata giorni | Vinte | Vincita / perdita media | Netto con ingresso 01:00 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A 2021 | -3,8 | +2,3 | 2,2 | +1,2 | +126,6 | -124,3 | -25,8 | 483 | 23,8 | 51% | +33 / -34 | -1,7 |
| A 2022 | +17,3 | +29,7 | 2,0 | -10,7 | -53,4 | +83,1 | -8,7 | 546 | 26,6 | 54% | +22 / -23 | +15,7 |
| A 2023 | -25,6 | -13,1 | 2,1 | -13,2 | +37,4 | -50,5 | -33,4 | 560 | 25,5 | 51% | +16 / -19 | -28,3 |
| A 2024 | +10,9 | +16,2 | 2,2 | -1,4 | +32,3 | -16,2 | -19,7 | 600 | 24,8 | 54% | +22 / -26 | +5,8 |
| B 2021 | -58,5 | -85,4 | 1,3 | +6,0 | +30,4 | -115,8 | -60,4 | 263 | 22,5 | 47% | +17 / -34 | -60,6 |
| B 2022 | +27,7 | +37,7 | 0,9 | -9,5 | -37,2 | +74,9 | -17,6 | 257 | 26,2 | 67% | +16 / -22 | +26,7 |
| B 2023 | -13,2 | +0,3 | 1,0 | -11,0 | +49,9 | -49,6 | -27,7 | 250 | 28,9 | 62% | +15 / -24 | -16,3 |
| B 2024 | +22,3 | +25,5 | 1,1 | -0,2 | +44,3 | -18,8 | -22,1 | 267 | 28,2 | 67% | +20 / -33 | +11,5 |
| C 2021 | -9,7 | -3,6 | 2,1 | +0,5 | +129,1 | -132,7 | -42,8 | 446 | 25,8 | 52% | +33 / -35 | -8,0 |
| C 2022 | +13,7 | +25,7 | 2,0 | -9,8 | -54,5 | +80,2 | -8,5 | 543 | 26,5 | 51% | +23 / -22 | +12,4 |
| C 2023 | -24,3 | -11,3 | 2,0 | -13,4 | +38,8 | -50,1 | -31,9 | 538 | 26,4 | 51% | +17 / -21 | -26,8 |
| C 2024 | +12,5 | +16,9 | 2,1 | -1,3 | +24,4 | -7,5 | -13,9 | 582 | 24,9 | 54% | +23 / -24 | +10,5 |

Anno delle operazioni = anno d'uscita; vincita e perdita in % del valore d'entrata.

**Uscite**: A: fine settimana 2.066, cambio di lato 79, fine 38, moneta sparita 6. B: 1.011 / 0 / 20 / 6. C: 1.989 / 78 / 37 / 5. Nessuna uscita in attesa per contratto fermo.

**Perdite peggiori** (tutte vendute; perdita in % del valore d'entrata, con funding e ritocchi di più settimane): A: TRB -397% (uscita 5 febbraio 2024), GALA -354%, WIF -352%, 1000PEPE -335%. B: GALA -378%, TRB -361%, WIF -353%. C: TRB -383%, 1000SHIB -349%, WIF -341%. Operazioni che perdono più del 100%: 36 / 23 / 33. Liquidazione non simulata; peso massimo di una moneta 4,7% (A), 5,4% (C).

## Controlli scritti prima (informano)
**Ingresso alle 01:00**: A -13,7%, B -53,4%, C -16,3% (tutti peggio dell'ingresso alle 00:00).

**Controllo a caso** (200 estrazioni): strategia / mediana del caso / quota di estrazioni sotto la strategia.

| | A | B | C |
|---|---|---|---|
| Conto composto | -6,8 / -24,9 / 76% | -43,7 / -53,3 / 81% | -12,5 / -21,3 / 67% |
| Somma del netto | +2,4 / -20,9 / 79% | -40,8 / -60,5 / 83% | -4,5 / -17,1 / 68% |
| Solo prezzo | +35,0 / +1,4 / 85% | -21,9 / -53,9 / 93% | +27,6 / +5,2 / 79% |
| Prezzo più funding | +10,8 / +1,4 / 64% | -36,6 / -49,7 / 72% | +3,6 / +5,2 / 47% |
| Spese | 8,4 / 22,2 | 4,2 / 10,8 | 8,1 / 22,4 |

Nessuna arriva al 95%. Qui la somma del netto è quella dei giorni (quella dell'esame è delle settimane).

**Monete in comune fra quinto instabile e quinto più volatile** (media per anno 2021-2024): A 36%, 40%, 47%, 40%; C 36%, 41%, 47%, 41%.

## Casi contati
208 decisioni. Monete con segnale 95 (2021) e 100 poi; per lato 18,9 e 20. Scarto tipo zero 0,1-0,7%. Monete alla pari con l'ultima del quinto basso 0% (le regole dicevano circa 1%: dentro la tolleranza del punto 51). Bitcoin nel quinto stabile in 139 lunedì, mai nell'instabile (il punto 3 non si è mai applicato). Saltate per funding stimato: 0. Senza volatilità (controllo): 8 monete-lunedì.

## Sensibilità alle versioni vicine
A e C quasi uguali (livelli o variazioni del funding cambiano poco). B, con Bitcoin al posto delle stabili, va molto peggio, soprattutto nel 2021.

## Anomalie, limiti e verifiche
* **Minimi**: posizioni di circa 25 USDT. Ordini saltati: A 4.132, B 2.488, C 4.301, in gran parte piccoli ritocchi. Aperture saltate: A 315 (Bitcoin 139, mai comprato; Ether 25), B 171, C 393. Sbilancio comprato meno venduto in A: medio -1,7% del conto, massimo 11%.
* **B, copertura**: scoperto medio 5% del conto, massimo 14% (passo di 0,001 e minimo di 50 USDT).
* Funding mancante mentre in posizione: 1 giorno-moneta per versione, penale sotto 0,01 USDT.
* Prove sul programma: scelte rifatte con il pannello tagliato alla domenica, 0 lunedì diversi; somma delle operazioni uguale al risultato del conto; prezzo di A rifatto a parte in modo semplice +40,4% contro +39,5% del programma senza minimi e passi (+35,0% con), correlazione settimanale 0,98. Nessuna moneta senza ore.
* `vault.controlla_serie` superato. Non ho riletto al minuto i giorni peggiori (nessuna versione passa). 2018-2020: senza.
* Nessun errore trovato nei motori o nei dati.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture che ho scelto
1. B: il risultato del Bitcoin si spartisce fra le vendite aperte in proporzione al valore.
2. Prezzo del regolamento: apertura della candela a 1 ora di quel momento (punto 38).
3. Funding mancante: tre regolamenti da 0,05% a sfavore per giorno.
4. Ingresso alle 01:00: tutti gli ordini, uscite comprese, all'apertura dell'ora dopo.
5. «Lordo» = solo prezzo; nel controllo a caso riporto anche prezzo più funding.
6. Discesa sulle chiusure giornaliere; prezzi peggiori = minimo per le comprate, massimo per le vendute.

## Fatti per la scheda
* Fra le 100 monete più scambiate (2021-2024), il quinto col funding giornaliero più instabile a 30 giorni ha in comune il 36-47% con il quinto più volatile nel prezzo.
* Bitcoin è stato nel quinto col funding più stabile in 139 lunedì su 208, e mai in quello più instabile.
* Con 1.000 USDT e circa 20 monete per lato ogni posizione vale circa 25 USDT: sotto il minimo di Bitcoin (50) e di poco sopra quello di Ether e delle altre a 20.
