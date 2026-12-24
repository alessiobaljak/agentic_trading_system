# Prova 179: risultati sullo sviluppo (1/4/2016 - 31/12/2024, 2.203 sedute). Il 2025-2026 non è stato letto.
**Esito: la versione fissata (V, 50 per lato, lunedì e venerdì) NON passa la lettura.** Codice `prova.py`, scelte scritte prima in `AMBIGUITA.md`, numeri in `risultati/`.
## Versioni (netto sul conto, costi di base; fra parentesi: solo lunedì / solo venerdì, netto annuo)
| versione | netto annuo | discesa | Sharpe | t | prob. con sconto (18) | lordo/spese | anni positivi su 8 |
|---|---|---|---|---|---|---|---|
| V 25 | 1,9% (1,8 / 0,1) | -21,6% | 0,24 | 0,71 | 0,36 | 5,0 | 3 |
| **V 50 (fissata)** | **-1,4%** (-0,2 / -1,2) | -32,8% | -0,11 | -0,32 | 0,09 | **-0,6** | 3 |
| M 25 | 0,4% (0,9 / -0,4) | -25,7% | 0,09 | 0,27 | 0,22 | 2,4 | 3 |
| M 50 | -1,6% (-0,4 / -1,3) | -29,1% | -0,16 | -0,43 | 0,08 | -1,1 | 2 |
| U 25 | -0,4% (1,3 / -1,6) | -19,1% | -0,02 | -0,08 | 0,13 | 0,7 | 5 |
| U 50 | -0,6% (0,6 / -1,2) | -20,2% | -0,09 | -0,33 | 0,09 | 0,2 | 4 |

Spese vere per posizione 0,0062% (le regole stimavano 0,015%); lordo per posizione della fissata -0,0039% (stima delle regole +0,06%).
## Fissata anno per anno (%; P = SPY più la versione; 2016 dal 1° aprile)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| parte aggiunta | 7,4 | 0,4 | 3,5 | -1,4 | -14,0 | 3,6 | -0,1 | -6,1 | -3,8 |
| P | 18,7 | 22,3 | -1,6 | 29,2 | 1,7 | 33,3 | -18,4 | 18,4 | 20,0 |
| SPY | 10,5 | 21,7 | -5,0 | 31,1 | 18,5 | 28,6 | -18,2 | 26,2 | 24,9 |

## Lettura voce per voce (stessi esiti con il prezzo peggiore per le aste lontane)
| voce | intero sviluppo | 2018-2024 |
|---|---|---|
| rende più dello SPY | 13,0% contro 14,6%: **non passa** | 10,4% contro 13,7%: **non passa** |
| discesa non superiore | -35,1% contro -33,8%: **non passa** | -35,1% contro -33,8%: **non passa** |
| parte aggiunta positiva | -1,4% l'anno: **non passa** | -2,8%: **non passa** |
| t robusto almeno 2 | -0,32: **non passa** | -0,62: **non passa** |
| almeno 6 anni su 8 positivi (2017-2024) | 3 su 8: **non passa** | |

Esame: probabilità con lo sconto 0,09, probabilità di battere lo SPY 0,007: non passa.
## Controlli contro il caso (eseguiti)
* 500 rimescolamenti: la lettura passa 0 volte (aste, peggiore, entrambe); 410 su 500 rendono almeno quanto la fissata (media del caso -0,7%, massimo 1,3%).
* 19 coppie di giorni finti: lunedì-venerdì è 12ª su 20 per rendimento e 11ª per Sharpe (15ª e 15ª nel 2018-2024): serviva fra le prime 2. Nessuna coppia passa la lettura.
* Società uscite dalla borsa con l'elenco completo: **non eseguito**, le regole lo chiedono solo se passa. Nessun 2025-2026, nessun revisore.
## Accanto, senza decidere (netto annuo)
100% per lato -3,5% (discesa -57%); solo comprati +0,1%, solo venduti -1,6%; con 0,01 / 0,02 / 0,05% per lato -3,3 / -5,2 / -10,6%; 2016-2017 +4,4% (t 1,34);
10.000 $ con azioni intere (N 25, investito 87%) +1,4% (discesa -22,5%); senza prestito facile (guarda avanti) -2,5%.
Nei 20 peggiori lunedì e venerdì dello SPY (somma -75%) la parte aggiunta somma -7,5% (positiva 6 volte su 20). Correlazione giornaliera con la notte della 176: 0,03; con la parte aggiunta della 153: 0,01.
Conteggi della fissata: 85.500 posizioni; 364 senza asta (usata la barra), 70 senza asta né barra (contate zero), 35 con asta lontana oltre 5%; divieto di scoperto: 1.747 posti passati al successivo (344 giorni su 855).
