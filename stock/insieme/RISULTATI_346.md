# Prova 346: le quattro accese in un conto solo (1° gennaio 2027; solo fino al 31/12/2024)

**La versione fissata (A) non passa**: cadono le condizioni 2 (migliore da sola), 6 (2018 in perdita) e 7 (controlli). B e C non passano. **Il 2025-2026 non si apriva. Aperto il 2/1/2027 con la base nuova del proprietario e la revisione: A non passa (Sharpe 1,02 contro 1,03 chiesto; sezione in fondo).**
Periodo 2/1/2018 - 31/12/2024, 10.000 $. Regole `REGOLE_346.md` con la Nota della sessione, letture `AMBIGUITA_346.md`, parità superate tutte (`risultati_346/parita.csv`). Nessun revisore. 32 versioni di conti insieme provate in tutto; l'esame ne conta 3 (4 per le parti uguali).
La prima esecuzione si era fermata sulla parità della notte, scritta male (confrontava due notti diverse): corretta dalla sessione prima di ogni rendimento combinato.

## Versioni e confronti
| | l'anno | discesa | mesi in guadagno su 100 | mese peggiore | anni in perdita oltre gli interessi | con 0,01% in più sulla notte: l'anno / discesa / mesi |
|---|---|---|---|---|---|---|
| **A (fissata)** | 39,3% | -13,0% | 71,4 | -7,2% | 2018 | 33,2% / -14,7% / 69,0 |
| B | 36,2% | -17,0% | 67,9 | -6,7% | 2018, 2022 | 30,3% / -18,8% / 66,7 |
| C | 20,4% | -19,5% | 69,0 | -8,4% | 2022 | non ha la notte |
| conto224 da solo | 22,3% | -18,2% | 69,0 | -8,8% | 2022 | |
| vix da sola | 18,0% | -16,8% | 67,9 | -9,1% | 2018 | |
| feste a leva 2 da sole | 18,7% | -27,6% | 69,0 | -11,5% | 2022 | |
| notte da sola | 23,6% | -9,0% | 67,9 | -3,9% | 2018 | 18,2% / -11,5% / 59,5 (2018, 2019) |
| parti uguali vere | 19,2% | -13,9% | 72,6 | -6,3% | 2022 | 18,0% / -14,3% / 72,6 |
| parti uguali teoriche | 22,4% | -14,2% | 75,0 | -6,5% | 2022 | 20,9% / -14,7% / 73,8 |
| SPY | 13,7% | -33,7% | 66,7 | -12,5% | 2018, 2022 | |

## Anno per anno (totale)
| anno | A | B | C | U vera | U teorica | conto224 | vix | feste | notte | SPY | contanti |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2018 | -1,1 | -6,0 | 8,0 | 5,3 | 6,2 | 3,6 | -3,1 | 23,0 | -2,1 | -4,6 | 1,9 |
| 2019 | 24,1 | 25,3 | 29,0 | 20,7 | 22,9 | 37,5 | 22,5 | 24,9 | 4,4 | 31,2 | 2,1 |
| 2020 | 146,4 | 134,7 | 44,2 | 47,6 | 58,1 | 52,2 | 32,4 | 43,3 | 87,5 | 18,3 | 0,4 |
| 2021 | 74,8 | 79,8 | 21,9 | 25,2 | 29,6 | 25,8 | 26,2 | 12,8 | 49,4 | 28,7 | 0,0 |
| 2022 | 8,0 | -1,9 | -5,0 | -0,6 | -0,2 | -10,3 | 0,4 | -7,3 | 12,2 | -18,2 | 2,0 |
| 2023 | 31,5 | 29,2 | 28,1 | 22,2 | 25,1 | 31,5 | 25,0 | 26,8 | 14,3 | 26,2 | 5,2 |
| 2024 | 35,0 | 37,6 | 22,9 | 20,0 | 22,9 | 26,8 | 28,0 | 13,4 | 19,7 | 24,9 | 5,1 |

Senza il 2020 e il 2021, A fa circa 18,7% l'anno contro 10,0% dello SPY (conto dagli anni qui sopra).

## La lettura (sezione 7)
| Condizione | A | B | C |
|---|---|---|---|
| 1. più dello SPY (13,7%, -33,7%), discesa non peggiore | sì | sì | sì |
| 2. contro la migliore da sola (notte: 23,6%, -9,0%) | **no**: +15,7 punti, discesa 4,0 punti peggiore | **no**: discesa 8,0 peggiore | **no**: rende 3,2 meno, discesa 10,5 peggiore |
| 3. contro le parti uguali vere e teoriche | sì (Sharpe 2,07 contro 1,39 e 1,60) | **no** | **no** |
| 4. contro la migliore alla stessa discesa | sì: 39,3 contro 36,0 (notte x 1,48) | **no**: 36,2 contro 51,8 (x 2,04) | **no**: 20,4 contro 54,0 (x 2,11, il massimo) |
| 5. probabilità di battere lo SPY (a; b) | sì: 1,00; 0,98 | sì: 1,00; 0,98 | **no**: 0,94; 0,40 |
| 6. esame intero | **no**: 2018 (t 4,80) | **no**: 2018, 2022 (t 4,36) | **no**: 2022 (t 3,47) |
| 7. controlli | **no** | **no** | **no** |
| 8. caso (solo A) | sì: 100° percentile (2,07; mediana 1,67, 95° 1,85) | | |

Con 0,01% in più sulla notte (informazione): A fa 1 sì, 2 sì (la migliore diventa conto224), 3 **no** (le parti uguali vere scendono meno: -14,3 contro -14,7), 4 sì, 5 sì, 6 no. A non passa con né senza quel centesimo.

## Controlli di A (l'anno / discesa / anni in perdita)
| | A | notte (migliore) | cosa cade |
|---|---|---|---|
| un giorno di ritardo (solo fondi) | 37,5 / -14,5 / 2018 | 23,6 / -9,0 | 2 e anni |
| spese doppie | 20,2 / -20,9 / 2018, 2022 | 7,2 / -24,3 | anni |
| senza 14/12/2020 - 11/3/2021 | 32,8 / -13,0 / 2018 | 17,9 / -9,0 | 2 e anni |

La condizione 1 resta vera in tutti i controlli, per A, B e C.

## Come lavora A
* Notte: comprato 45% e venduto 44% in media (non 50 e 50). Titoli troppo cari sostituiti dai successivi: 5.029 posizioni su 88.050 (5,7%; comprati 5,0%, venduti 6,4%), 2,9 a notte, almeno una nel 91% delle notti.
* Esposizione di notte media 1,60 e massima 1,85; di giorno 0,72 e massima 0,90. Il tetto di 0,9 scatta nel 34% dei giorni (B: 85%). Il margine minimo è sempre bastato.
* Costi, punti l'anno: commissione della notte 9,7; debito 1,3; spese dei fondi 0,6; prestito dei fondi 0,05. Unire le posizioni risparmia poco (31,0 contro 31,5 volte il conto di scambi).

## A senza ciascuna (informazione, non sono versioni)
| senza | l'anno | discesa | mesi | anni in perdita |
|---|---|---|---|---|
| conto224 | 36,1 | -14,0 | 72,6 | nessuno |
| vix | 35,6 | -12,9 | 73,8 | nessuno |
| feste | 37,2 | -12,0 | 70,2 | 2018 |
| notte | 16,6 | -13,4 | 67,9 | 2022 |

Le due righe senza anni in perdita sono state viste **dopo** il risultato: scegliere una di quelle vorrebbe dire ritoccare la prova, e non si fa.

## Cosa regge e cosa no
* Regge: notte e borsa insieme rendono molto più di ciascuna e dello SPY, battono le parti uguali e il caso, e portano A in guadagno nel 2022.
* Non regge: A scende più della notte da sola; il 2018 è in perdita; con spese doppie il vantaggio si dimezza e perde due anni.

## Problemi
* **Bloccanti**: nessuno trovato nel calcolo.
* **Alto**: con 10.000 $ veri A e B non si eseguono (le aste di Alpaca chiedono 30.000 $).
* **Alto**: il risultato dipende dalle spese della notte (commissione già 9,7 punti l'anno; 0,01% per lato ne toglie altri 6).
* **Alto**: il 2020 e il 2021 fanno gran parte del guadagno.
* **Alto**: non è una scelta alla cieca (sezione 0 delle regole); 32 versioni di conti insieme su queste strategie.
* Medio: conto224 non aveva passato la sua lettura e contiene la 56, bocciata.
* Non verificato: nessun revisore; ordini veri alle due ore; soglia di margine dei titoli sotto 5 $ non simulata; tavola della 176 non ricontrollata oltre le parità; codice non salvato in git.

## File
`calcolo_346.py` (`parita | versioni | caso`), `varianti_346.csv`, `risultati_346/` (`lettura.json`, `lettura_un_centesimo.json`, `info.json`, `caso.json`, `serie.csv.gz`, `serie_un_centesimo.csv.gz`, `per_anno.csv`, `parita.csv`).

## Apertura del 2025-2026 (2 gennaio 2027, una volta sola; `apertura_346.py`)

**A non passa: cade una condizione su quattro, di pochissimo.** Il guadagno rispetto alle oscillazioni è 1,02, ne servivano 1,03 (metà di 2,07 del 2018-2024). Le altre tre sono vere. Sostituisce «Il 2025-2026 non si apre» in cima. Nessuna regola o peso cambiato; nessun revisore su questa apertura.
Periodo 2/1/2025 - 30/11/2026 (479 giorni), 10.000 $. La lettura è quella della sezione 8 e della seconda nota; si apre per la base del proprietario del 2/1/2027, decisa conoscendo il 2018-2024.

**Parità, prima del calcolo**: con i file prolungati il 2018-2024 cambia solo 17-31/12/2024 (finestra di Natale delle feste; A 39,0% l'anno invece di 39,3%); VIX e notte identiche. Sul 2025-2026 conto224 e VIX ridanno le serie dell'apertura della 224 (scarto zero), feste (leva 1) e VIX quelle delle loro prove (0,9997-1,000, scarto massimo 0,18 punti), la notte quella salvata della 176 (1,000, 0,20 punti).

| Condizione | A | con 0,01% in più per lato sulla notte |
|---|---|---|
| Più dello SPY con discesa non peggiore | 24,0% / -14,4% contro 13,6% / -18,8%: sì | 18,7% / -15,0%: sì |
| Più delle parti uguali vere | 24,0% contro 15,7%: sì | 18,7% contro 14,5%: sì |
| 2025 e 2026 in guadagno oltre gli interessi | +28,6% e +8,7%: sì | +23,1% e +4,5%: sì |
| Sharpe oltre i contanti almeno 1,03 | 1,02: **no** | 0,79: **no** |

| | l'anno | discesa | Sharpe | mesi su 100 | mese peggiore | 2025 | 2026 (a novembre) | 10.000 $ diventano |
|---|---|---|---|---|---|---|---|---|
| **A** | 24,0% | -14,4% | 1,02 | 70 | -6,0% | 33,9 | 12,5 | 15.057 $ |
| A, +0,01% sulla notte | 18,7% | -15,0% | 0,79 | 65 | -6,4% | 28,2 | 8,1 | 13.855 $ |
| parti uguali vere | 15,7% | -10,0% | 0,96 | 70 | -2,0% | 20,0 | 9,9 | 13.191 $ |
| parti uguali teoriche | 20,2% | -9,7% | 1,23 | 74 | -2,1% | 23,8 | 14,5 | 14.180 $ |
| notte (migliore del 2018-2024) | 15,5% | -8,2% | 0,92 | 65 | -5,3% | 21,5 | 8,3 | 13.157 $ |
| notte, +0,01% | 10,6% | -8,8% | 0,56 | 65 | -5,6% | 16,3 | 4,1 | 12.106 $ |
| conto224 | 17,5% | -15,4% | 0,83 | 61 | -3,7% | 23,2 | 10,3 | 13.597 $ |
| vix | 12,7% | -17,2% | 0,57 | 70 | -6,0% | 7,5 | 16,7 | 12.543 $ |
| feste a leva 2 | 23,2% | -17,9% | 1,02 | 70 | -2,7% | 36,7 | 8,8 | 14.873 $ |
| SPY | 13,6% | -18,8% | 0,59 | 61 | -5,6% | 17,7 | 8,3 | 12.751 $ |

Fino all'11/12/2026 (accanto, senza decidere):
| | l'anno | discesa | Sharpe | 2025 | 2026 |
|---|---|---|---|---|---|
| A | 22,4% | -14,4% | 0,95 | 33,9 | 10,5 |
| A, +0,01% | 17,2% | -15,0% | 0,72 | 28,2 | 6,1 |
| parti uguali vere | 14,8% | -10,0% | 0,90 | 20,0 | 8,9 |
| SPY | 11,1% | -18,8% | 0,46 | 17,7 | 4,2 |

* La notte in casa comincia il 10/1/2025 (la tavola della 176): i primi giorni di gennaio A è senza notte. In dicembre 2026 la 88 e la 153 dentro conto224 non comprano i titoli di Stato (nei dati tagliati il mese sembra finito prima).
* Come ha lavorato A: comprato di notte 45% e venduto 44% in titoli; di notte in media 1,60 volte il conto, massimo 1,87; commissione della notte 9,3 punti l'anno, debito 1,4, spese dei fondi 0,5; margine sempre bastato.
* Senza il centesimo contro con: 5,3 punti l'anno di differenza. Il risultato dipende dalle spese della notte.
* **Cosa regge**: due anni in guadagno, più dello SPY con discesa più piccola, più delle parti uguali vere, anche con il centesimo in più. **Cosa non regge**: il guadagno rispetto alle oscillazioni si è dimezzato; le parti uguali teoriche fanno meglio su quel metro; feste a leva 2 da sole hanno reso quasi come A.
* Con 10.000 $ veri non si esegue (le aste chiedono 30.000 $). Il periodo era già visto dalle quattro da sole: non è una conferma. Serie `risultati_346/apertura/serie.csv.gz`, `apertura.json`, `parita_pezzi.csv`.
