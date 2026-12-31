# Prova 291: risultati (2016-2024, eseguita il 31/12/2026)

## Riepilogo
**La lettura scritta prima non passa** (punti 1, 2 e 4). **Esame intero: no**: anni in perdita della A 2018, 2019, 2021, 2022, 2023, 2024 (uguali contando il guadagno composto oltre gli interessi). Con i giorni efficaci limitati a quelli veri l'esito non cambia.

| Lettura sulla A | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non superiore | totale -6,1% contro +229,6%; discesa -55,7% contro -33,7% | no |
| 2. Le due probabilità almeno 0,80 | Sharpe sopra lo SPY 0,008 (giorni limitati 0,012); differenza con sconto 0,003 | no |
| 3. Segnale a caso: passa il punto 1 al massimo 5 volte su 100 | 0 su 100 | sì |
| 4. Esame: nessun anno in perdita, t da 3, probabilità da 0,80 | 6 anni in perdita; t -0,08 (limitato -0,07); probabilità con sconto 0,21 | no |

## La prova come è scritta
`REGOLE.md` (con la nota in fondo). Letture scelte: `AMBIGUITA.md` (10:18 UTC, prima di ogni rendimento).

## Implementazione
`stock/ricerca/prova_291/`: `dati.py`, `controllo.py`, `aste.py`, `conto.py`, `prova.py`, `varianti.csv`. Dati in `stock/ricerca/dati/p291/`. Nessun salvataggio in git fatto da chi scrive. Seme 291.

## Controlli sui dati, prima dei rendimenti
| Formazione | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| Società con la misura | 377 | 369 | 418 | 428 | 437 | 486 | 421 | 417 | 424 |
| Fuori per la nota sul numero di azioni | 2 | 2 | 2 | 6 | 1 | 10 | 8 | 10 | 14 |
| Senza numero di azioni (per lo più più classi) | 22 | 20 | 23 | 32 | 34 | 45 | 51 | 52 | 57 |

* Escluse dalla nota: 55 (37 con un numero sotto 1 milione); 19 sarebbero state fra le 50 più alte. Senza media pesata, quindi non controllate e tenute: 855 (143 fra le comprate della A).
* Fra le 1.500 più scambiate, 22-61 serie l'anno non hanno una società legata e restano fuori.
* Delle 450 scelte comprate: 29 sparite nell'anno tenuto, 119 con la serie finita entro il 2024. Delle 450 vendute nella C: 12 e 50.
* 20 scelte a caso: **1 dubbio** (ZIOPHARM 2016: ricerca triplicata, probabilmente per una licenza pagata; non verificato sul documento). Sotto la soglia di 2: nessuna correzione.
* 20 misure più alte: **4 errori** (BE 2019, LYFT 2020, PINS 2020, AI 2022): il numero di azioni viene da `conti/` ed è di una sola classe o di prima della quotazione. Stessa causa fra le altre scelte: DVMT 2017 (azione che segue una parte di Dell, con tutta la ricerca di Dell). Fra le vendute della C: TLND 2019 con 29 miliardi di azioni (unità sbagliata).
* La regola scritta chiede di correggere solo se gli errori sono più di 2 fra le 20 a caso: non ho corretto.

## Versioni provate (3 scritte; registro `varianti.csv`)
| Versione | Operazioni | L'anno | Discesa | Sharpe (252) | Spese di scambio | Prestito | Interessi sul debito | 10.000 $ diventano |
|---|---|---|---|---|---|---|---|---|
| A (fissata): 50 alte, SPY corto | 5.354 | -0,7% | -55,7% | 0,07 | 54 $ | 3.231 $ | 100 $ | 9.392 $ |
| B: 50 alte | 3.541 | +15,0% | -44,6% | 0,61 | 81 $ | 0 | 0 | 33.525 $ |
| C: 50 alte, 50 basse corte | 8.925 | +4,0% | -24,8% | 0,31 | 88 $ | 3.634 $ | 136 $ | 14.086 $ |
| SPY stessi giorni | - | +14,8% | -33,7% | 0,86 | - | - | - | 32.956 $ |

Gli interessi sui contanti liberi: 19 $ (A), 16 $ (B), 44 $ (C). Nessuna chiusura forzata nelle tre versioni (margine più basso: 1,69 volte il minimo nella A, 1,46 nella C). Nella C 60 corti su 450 non si aprono con 10.000 $ (una quota costa più di 200 $).

Esame intero delle altre due: B no (t 1,72; anni in perdita 2018, 2022, 2024); C no (t 0,65; probabilità con sconto 0,44; anni 2019, 2020, 2022, 2024). B: probabilità di battere lo SPY 0,26, differenza 0,30.

## Per anno
| Anno | A | B | C | SPY | A oltre gli interessi (composto) |
|---|---|---|---|---|---|
| 2016 (da maggio) | +20,8% | +32,7% | +20,9% | +10,1% | +20,6% |
| 2017 | +17,7% | +42,8% | +16,1% | +21,7% | +16,7% |
| 2018 | -0,4% | -2,9% | +6,8% | -4,6% | -2,4% |
| 2019 | -5,4% | +22,3% | -4,2% | +31,2% | -7,5% |
| 2020 | +25,2% | +47,3% | -2,8% | +18,3% | +24,9% |
| 2021 | -17,2% | +8,4% | +0,9% | +28,7% | -17,3% |
| 2022 | -10,5% | -23,0% | -9,1% | -18,2% | -12,6% |
| 2023 | -2,6% | +22,8% | +25,0% | +26,2% | -7,8% |
| 2024 | -22,3% | -1,3% | -12,0% | +24,9% | -27,4% |

## Solo per informazione
| Variante | A: l'anno / discesa | C: l'anno / discesa |
|---|---|---|
| Prestito zero | +2,2% / -50,4% | +8,1% / -21,5% |
| Più 0,05% per lato | -0,8% / -56,0% | +3,8% / -26,2% |
| Debito compensato dal ricavato dei corti | -0,6% / -55,3% | +4,4% / -23,6% |
| Tutti i corti a lotti di 100 azioni | - | -25,3% / -92,8% |

* L'ultima riga tratta ogni corto come difficile da prestare: non è realistica (sono società grandi) e serve solo a dire quanto pesa il lotto intero su posizioni da 200 $.
* B con 0,05%: +14,9% / -44,7%.
* **Senza i 5 titoli migliori** (Novavax, TG Therapeutics, Scientific Games, Sarepta, Pure Storage): A -33,8% in tutto (-4,7% l'anno, discesa -60,6%). Quei 5 valgono 6.113 $ dei 18.415 $ guadagnati dalle azioni comprate.
* Segnale a caso (100 giri): totale mediano -26,4%, dal 5° al 95° percentile -47,7% / -6,2%; la A vera (-6,1%) sta sopra 95 giri su 100. La scelta vale qualcosa contro il caso, ma non contro lo SPY.

## Sensibilità alle versioni vicine
Non provate altre quote o altri numeri di titoli: le versioni ammesse sono tre.

## Anomalie e possibili errori
1. **Alto**: numero di azioni preso da `conti/` sbagliato in 5 scelte comprate (BE, LYFT, PINS, AI, DVMT). Nell'anno tenuto: -44%, +70%, +221%, +5%, +7% (SPY +1%, +46%, +46%, +3%, +13%): nell'insieme favoriscono la A, di qualche punto sui nove anni (stima, non ricalcolata). L'esito non cambia.
2. Medio (strumento comune): `barre_complete` non ha ITGR (ex Greatbatch): la posizione GB è chiusa all'ultimo prezzo del 30/6/2016.
3. Medio: l'elenco dei frazionamenti di Alpaca parte da gennaio 2016; 25 scelte del 2016 hanno il numero di azioni del 2015 (per 16 la media pesata torna, per 9 non c'è).
4. Basso: 34 scelte comprate hanno il numero di azioni più vecchio di 6 mesi.
5. Basso: l'esame conta per la A 2.483 giorni efficaci su 2.182 veri (B 2.511, C 2.753).
6. Aste di chiusura: 10.374 prezzi su 10.484 titoli-giorno; per gli altri la chiusura della barra.

## Versioni non previste che proporrei (non eseguite)
Numero di azioni accettato da `conti/` solo se è dell'ultimo bilancio e tutte le classi sono note. È una correzione dei dati, non un modo di far passare la prova.

## Domande aperte
Nessuna che cambi l'esito.

## Che cosa non è verificato
Nessuna revisione indipendente; nessun documento originale aperto per i controlli (solo le voci estratte); quali azioni erano difficili da prestare; il 2025-2026 non è stato guardato; nessun test automatico scritto per il motore.

## Letture delle regole scelte
Sono tutte in `AMBIGUITA.md`, punti 1-14.
