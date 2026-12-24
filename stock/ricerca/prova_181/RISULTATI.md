# Prova 181: il modello della notte che impara i 5 giorni dopo. Risultati 2018-2024 (24/12/2026)
**La lettura NON passa (0 voci su 6).** 2025-2026 non letto. Scelte di lettura in `AMBIGUITA.md`; codice `prova.py`; 3 versioni, tutte in `risultati/varianti.csv` (con 4 livelli di spesa).

## Versioni (spesa 0,01% per lato, più tassa e prestito)
| | A: 50+50, 5 sedute | B: 25+25 | C: finché nella metà buona |
|---|---|---|---|
| da sola, all'anno (somma) | -2,57% | -5,04% | -1,45% |
| da sola, Sharpe / discesa | -0,19 / -28% | -0,31 / -41% | -0,09 / -27% |
| oltre i contanti, all'anno / t robusto | -3,74% / -0,74 | -6,21% / -1,01 | -2,63% / -0,46 |
| anni positivi / probabilità con sconto | 2 su 7 / 0,16 | 2 su 7 / 0,10 | 2 su 7 / 0,25 |
| SPY + versione, totale (SPY +143%) | +50% | +24% | +63% |
| discesa (SPY -34%) | -43% | -44% | -37% |
| A, B, C da sole con 0 / 0,02 / 0,05% per lato | -1,6 / -3,6 / -6,6 | -4,0 / -6,1 / -9,1 | -1,1 / -1,8 / -3,0 |

## Anno per anno, versione A (%)
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| A da sola | 4,1 | -11,5 | -0,6 | -10,2 | 13,5 | -12,2 | -1,0 |
| lato comprato / venduto | -5,8 / 9,9 | 7,2 / -18,7 | 34,7 / -35,3 | 7,0 / -17,2 | -4,1 / 17,6 | 12,5 / -24,8 | 10,4 / -11,4 |
| A oltre i contanti, composto | 3,1 | -12,2 | -2,8 | -10,9 | 12,3 | -15,3 | -4,3 |
| P = SPY + A / SPY | -5,1 / -5,6 | 12,8 / 31,1 | 10,0 / 18,5 | 10,0 / 28,6 | -9,7 / -18,2 | 7,7 / 26,2 | 19,1 / 24,9 |

## Lettura voce per voce (A): tutte non passano
P rende più dello SPY (+50% contro +143%): **non passa**. Discesa di P non superiore (-43% contro -34%): **non passa**. A oltre i contanti positiva (-3,74% l'anno): **non passa**.
t robusto almeno 2 (-0,74): **non passa**. Almeno 5 anni su 7 positivi (2): **non passa**. Probabilità con sconto per 3 versioni almeno 0,80 (0,16): **non passa**.
Accanto: P ha probabilità dell'esame 0,70 e di battere lo SPY 0,15. La sola differenza comprati meno venduti (senza mezzo tasso dei contanti): t -0,51. A con gli interessi sulla liquidità: -1,4% l'anno. A senza 2020-2021: -1,4% l'anno.

## Giorni di tenuta, versione A (lordo, punti base per posizione, segno dalla parte della posizione)
| | giorno 1 | 2 | 3 | 4 | 5 | notte asta-asta |
|---|---|---|---|---|---|---|
| tutti | 1,6 | 0,2 | -0,6 | 0,4 | -1,5 | -0,1 |
| comprati / venduti | 10,7 / -7,6 | 8,0 / -7,6 | 6,3 / -7,4 | 7,4 / -6,6 | 5,1 / -8,1 | 10,1 / -10,2 |

**Lordo contro spese (% l'anno)**: A lordo 0,06; scarto 1,01, tassa 0,10, prestito 1,52; netto -2,57. B lordo -2,41. C lordo 0,49, spese 1,94 (tenuta media 13 sedute, mediana 8, massima 238).
**Controllo a caso e altri controlli**
* 200 rimescolamenti: la lettura passa **0 volte**. A a caso: mediana -2,84% l'anno, 95esimo percentile -1,82%, massimo -0,95%; la A vera (-2,57%) è dentro il caso.
* Legame di rango punteggio-bersaglio per anno: fra -0,011 (2021) e +0,032 (2024), positivo 6 anni su 7.
* Correlazione con la notte della 176: A 0,14 (con 25 per lato) e 0,19 (con 50); B e C fra 0,09 e 0,15.
* A: 176.000 posizioni, 121 con un prezzo mancante (vale l'ultima chiusura). 541 si sono mosse oltre il 50% e insieme tolgono 28 punti; togliendole col senno di poi A farebbe +1,4% l'anno (solo diagnosi). Le maggiori viste a occhio sono fatti noti (AMC, MDGL, APT, SPRT); non verificate una per una (`mosse_oltre_50.csv`).
* Non fatto: rifacimento con l'elenco completo delle società (previsto solo se passa); controllo git sulle regole (storia bloccata).
