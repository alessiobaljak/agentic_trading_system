# Prova 190 bis: collocamenti di blocchi, senza il minimo di eventi

## Riepilogo
**La V0 non passa: nessuna delle 5 condizioni.** Rende 13,09% l'anno contro 14,47% dello SPY degli stessi giorni, con una discesa peggiore
(-35,0% contro -33,8%). Il guadagno per operazione oltre lo SPY, prima delle spese, è -0,32% con errore 0,29%. Rimescolati che passano: 0 su 20.
Periodo 4/1/2016 - 31/12/2024 (2.264 sedute). Il 2025-2026 non è stato letto.

## La prova come è scritta, e scala di tempo
`REGOLE.md`, `AMBIGUITA.md` (punti 1-32) e `REGOLE_BIS.md`. Lettura scritta prima: «Se non passa: famiglia chiusa, salvo che il guadagno per
operazione prima delle spese superi l'1% con t robusto almeno 2». Qui è -0,32% con t -1,08. Scala: un giorno, eventi.

## Implementazione (niente salvato in git)
`prova.py` (modificato prima di ogni rendimento: scarto dei simboli riusati, errore per giorno, capitale usato), `conto.py` (invariato),
`rifai.py` (rifà il conto da zero), `diagnosi.py simboli` (controllo dei prezzi), `test_prova190.py` (8 test passati). Numeri in `risultati/`.
Dopo aver visto i rendimenti **non è stato trovato né corretto nessun errore nel conto**; aggiunti solo i due controlli, che non cambiano i numeri.

## Simboli riusati (punto 2 delle regole bis), applicato prima dei rendimenti
Se ne vanno **6 eventi su 439**, ne restano 433: WTW 2018 (0,44), COR 2018 (1,37), COR maggio 2020 (1,36), COR agosto 2020 (1,23), IEA 2021
(0,77), AMPS 2022 (0,81). Fra parentesi vendita diviso chiusura. Per anno 2016-2024: 48, 47, 58, 42, 38, 74, 24, 45, 57.
Copertura con simbolo e prezzo: 85,2% (la misura scritta nelle regole). Se i 6 scartati si contassero fra quelli senza prezzo sarebbe 84,1%.

## Varianti provate
4 versioni (V0-V3) e 20 giri rimescolati, in `varianti.csv` (righe «190bis»; le righe «190» sono le 4 non eseguite di prima). `n_versioni=4`.

## Risultati (spese 0,05% per lato sui titoli, 0,02% su SPY, tassa SEC)
| | V0 (tutti, 10) | V1 (tutti, 5) | V2 (tutti, 21) | V3 (grandi, 10) | SPY |
|---|---|---|---|---|---|
| Operazioni | 431 | 433 | 422 | 373 | |
| Rendimento annuo | 13,09% | 12,66% | 11,55% | 13,34% | 14,47% |
| Discesa più grande | -35,0% | -34,2% | -35,6% | -35,0% | -33,8% |
| Anni sopra lo SPY (su 9) | 4 | 1 | 2 | 4 | |
| Probabilità di battere lo SPY, Sharpe, con sconto | 0,342 | 0,321 | 0,249 | 0,360 | |
| La stessa senza sconto | 0,399 | 0,377 | 0,299 | 0,417 | |
| Probabilità, serie differenza, con sconto | 0,027 | 0,001 | 0,009 | 0,034 | |
| Con 0,15% per lato: rendimento annuo | 12,55% | 12,12% | 11,03% | 12,87% | 14,47% |
| Con 0,15% per lato: discesa | -35,1% | -34,2% | -35,6% | -35,1% | |
| Sharpe oltre i contanti | 0,667 | 0,652 | 0,581 | 0,682 | 0,747 |
| t robusto del conto | 2,18 | 2,17 | 1,88 | 2,22 | |
| t robusto della differenza | -1,27 | -2,54 | -1,73 | -1,19 | |
| Beta | 1,01 | 1,00 | 1,02 | 1,01 | |
| Posizioni aperte in media (massimo) | 1,9 (11) | 0,96 (8) | 3,9 (15) | 1,6 (10) | |
| **Capitale usato in media** (massimo) | **9,5%** (55%) | 4,8% (40%) | 19,5% (75%) | 8,2% (50%) | |
| Giorni senza nessuna posizione | 29% | 50% | 12% | 32% | |

Esame intero: non passa per nessuna versione (anni non positivi 2018 e 2022, t sotto 3).

**Condizioni della V0**
| | Condizione | Misura | Esito |
|---|---|---|---|
| 1 | rende più dello SPY con discesa non superiore | 13,09 contro 14,47; -35,0 contro -33,8 | **no** |
| 2 | in più sullo SPY in almeno 6 anni su 9 | 4 anni | **no** |
| 3 | probabilità almeno 0,80, due numeri | 0,342 e 0,027 | **no** |
| 4 | con 0,15% batte ancora lo SPY | 12,55 contro 14,47 | **no** |
| 5 | senza il 2020 il rendimento in più resta almeno la metà | in più -1,38 punti; senza 2020 -1,66 | **no** (quello intero non è positivo) |

**Guadagno per operazione oltre lo SPY** (errore con le operazioni dello stesso giorno contate insieme)
| | V0 | V1 | V2 | V3 |
|---|---|---|---|---|
| Prima delle spese: media ± errore (t) | -0,32 ± 0,29% (-1,08) | -0,51 ± 0,22% (-2,31) | -0,88 ± 0,45% (-1,95) | -0,28 ± 0,30% (-0,94) |
| Mediana / quota vinta | -0,38% / 47% | -0,52% / 42% | -0,95% / 45% | -0,32% / 47% |
| Dopo le spese dei titoli: media ± errore (t) | -0,42 ± 0,29% (-1,43) | -0,61 ± 0,22% (-2,78) | -0,99 ± 0,45% (-2,18) | -0,39 ± 0,30% (-1,27) |
| Mediana / quota vinta | -0,48% / 45% | -0,63% / 40% | -1,06% / 44% | -0,42% / 46% |
| Dopo le spese anche dello SPY: media | -0,38% | -0,57% | -0,94% | -0,34% |

V0: l'intervallo al 95% del guadagno prima delle spese va da circa -0,89% a +0,26%. L'1% della lettura sta fuori; un effetto piccolo, sotto lo
0,26%, con questi casi non si può né escludere né vedere.

**V0 per anno**
| Anno | Operazioni | Prima: media | Prima: mediana | Vinte | Dopo: media | Conto V0 | SPY | Discesa V0 | Discesa SPY |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 47 | +0,70% | +0,38% | 53% | +0,60% | 14,4% | 13,0% | -9,1% | -9,2% |
| 2017 | 47 | -0,17% | +0,22% | 51% | -0,27% | 20,8% | 21,8% | -3,1% | -2,6% |
| 2018 | 58 | -0,80% | -0,47% | 47% | -0,90% | -7,6% | -5,0% | -22,7% | -19,3% |
| 2019 | 42 | -0,55% | +0,55% | 55% | -0,66% | 29,2% | 31,1% | -7,1% | -6,6% |
| 2020 | 38 | +0,81% | -0,88% | 45% | +0,71% | 19,4% | 18,5% | -35,0% | -33,8% |
| 2021 | 74 | -1,62% | -1,71% | 38% | -1,72% | 20,2% | 28,6% | -6,2% | -5,1% |
| 2022 | 24 | -0,13% | -0,75% | 46% | -0,23% | -18,1% | -18,2% | -24,0% | -24,5% |
| 2023 | 45 | -0,72% | -0,16% | 47% | -0,83% | 23,3% | 26,2% | -10,2% | -10,0% |
| 2024 | 56 | +0,60% | -1,08% | 45% | +0,50% | 26,2% | 24,9% | -8,5% | -8,4% |

## Rimescolati (20 giri, V0)
| | Minimo | Mediana | Massimo |
|---|---|---|---|
| Rendimento annuo | 12,21% | 14,19% | 16,45% |
| Punti in più dello SPY | -2,26 | -0,28 | +1,98 |
| Probabilità (differenza, con sconto) | 0,014 | 0,288 | 0,864 |

Passano la lettura 1-5: **0 su 20**. Condizione 2 in 3 giri, condizione 5 in 4 giri, le altre in nessuno. La V0 vera (13,09%) sta sopra 3 giri
e sotto 17.

## Variante migliore e sensibilità
La V3 rende di più (13,34%), ancora sotto lo SPY. Le 4 versioni stanno fra 11,55% e 13,34%; tenere più a lungo peggiora il risultato.

## Controllo rifatto a mano
5 operazioni della V0 prese a caso, rifatte dai file di prezzo senza `conto.py`: date uguali 5 su 5, scarto sul risultato sotto 0,000003 punti.
| Titolo | Entrata - uscita | Chiusura grezza | Corretto | Spese | Dopo le spese, meno SPY |
|---|---|---|---|---|---|
| GEHC | 11/11 - 25/11/2024 | 85,39 - 82,66 | -3,20% | 0,099 | -3,09% |
| TSE | 11/8 - 25/8/2016 | 53,35 - 58,01 | +8,75% | 0,111 | +9,08% |
| NDAQ | 22/3 - 8/4/2024 | 61,63 - 62,14 | +0,82% | 0,103 | +1,20% |
| IQV | 18/5 - 4/6/2018 | 101,63 - 101,24 | -0,38% | 0,102 | -1,80% |
| SYNH | 7/6 - 21/6/2021 | 80,71 - 86,14 | +6,73% | 0,109 | +6,62% |

Rifatto anche tutto il conto della V0 dalle date e dai simboli: valore finale 3,01961 in tutti e due, scarto giornaliero massimo 0,000003%.

## Anomalie e possibili errori nei dati
1. **Lo scarto 0,85-1,15 non prende tutto.** Restano dentro almeno 3 eventi con i prezzi di un altro titolo: CoreSite maggio 2016 (`COR` è
   Cencora: 77,37 contro 78,12 scritto in copertina, simile per caso; a gennaio 2016 `COR` valeva 101,87) e due di Liberty Media 2017 (`LSXMA`
   al posto di un'altra classe di azioni Liberty: 9% e 12% di differenza dal prezzo in copertina). Senza i 3, il guadagno per operazione prima
   delle spese resta -0,32% (-0,316 contro -0,315).
2. Il controllo «ultimo prezzo in copertina contro chiusura di Alpaca» si è potuto fare su 411 eventi su 433.
3. I limiti già scritti in `RISULTATI.md` (documenti riconosciuti con schemi di testo: 49 buoni su 50, 1 perso su 30) restano.

## Varianti non previste che proporrei (non eseguite)
Nessuna come seguito di questa: la condizione scritta per l'idea nuova (1% con t 2) non è raggiunta.

## Domande aperte
Il controllo del simbolo con l'«ultimo prezzo in copertina» va reso regola per le prossime prove a eventi?

## Letture delle regole scelte
`AMBIGUITA.md`, punti 1-32.
