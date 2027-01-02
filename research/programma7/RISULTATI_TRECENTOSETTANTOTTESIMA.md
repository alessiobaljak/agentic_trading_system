# Prova 378: risultati (sensibilità alla liquidità del mercato)

Calcolo del 2 gennaio 2027, solo 2021-2024 (più il 2018-2020, che informa). Il periodo chiuso non è stato aperto.

## Riepilogo
Nessuna delle tre versioni passa l'esame: netto negativo, anni negativi, t e probabilità sotto le soglie. Anche con 10.000 USDT non passa nessuna.

| versione | netto composto | somma | ogni anno positivo | t robusto (soglia 3) | probabilità (soglia 0,80) | esito |
|---|---|---|---|---|---|---|
| A | -39,1% | -43,4% | no | -1,37 | 0,09 | non passa |
| B | -28,1% | -27,2% | no | -0,85 | 0,20 | non passa |
| C | -31,5% | -30,4% | no | -0,82 | 0,21 | non passa |

## La prova come è scritta
Regole: `research/programma7/TRECENTOSETTANTOTTESIMA.md`, con «Chiuso prima del calcolo» (commit `f4c860dd`). Ogni lunedì si compra il quinto di monete con il coefficiente b più alto sulla sorpresa di liquidità e si vende il quinto più basso, 50% e 50%, senza leva.
A: b su 90 giorni con il mercato nella regressione. B: come A, quattro gruppi tenuti 4 settimane. C: come A senza il mercato.

## Implementazione
`research/programma7/trecentosettantottesima.py` (non salvato in git: nessun commit). Rilancio: `python3 -m research.programma7.trecentosettantottesima` (circa 3 minuti, seme 378).
Uscite in `research/programma7/risultati_trecentosettantottesima/`: `settimane_A/B/C.csv`, `giorni_*.csv`, `operazioni_*.csv.gz`, `caso_*.csv`, `controllo_2018_2020_*.csv`, `risultati.json`.
Controlli del programma:
* i pesi rifatti con il pannello tagliato al lunedì sono identici in 16 lunedì su 16 controllati (uno ogni 13; differenze: 0);
* la somma delle operazioni è uguale alla variazione del conto;
* un secondo conto scritto a parte (pesi per rendimento da apertura ad apertura, senza spese, minimi e passi) dà per lordo meno funding A -39,9%, B -26,1%, C -33,9%; il motore senza minimi e passi dà -39,8%, -26,0%, -33,9%.

## Versioni provate
Tre (A principale, B, C), una riga ciascuna in `research/trials/trecentosettantottesima.csv`. Nessuna interrotta, nessun rilancio.

## Risultati per versione e per anno
I valori per anno sono in percentuale del conto, sui giorni veri. «Somma» = somma dei giorni; l'esame usa le settimane.

| ver. | anno | netto composto | somma | lordo | spese | funding (+ = pagato) | lato comprato | lato venduto | operazioni | durata (giorni) | quota vinte | vincita / perdita media (USDT) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -11,1% | -7,4% | -4,7% | 1,9% | 0,8% | 109,7% | -117,2% | 364 | 28,7 | 51,1% | 10,00 / -10,48 |
| A | 2022 | -23,3% | -25,3% | -22,2% | 1,8% | 1,3% | -80,5% | 55,1% | 455 | 28,6 | 47,3% | 4,47 / -5,29 |
| A | 2023 | -6,3% | -5,4% | -3,6% | 1,7% | 0,1% | 39,0% | -44,4% | 423 | 30,5 | 47,5% | 3,37 / -3,00 |
| A | 2024 | -4,7% | -3,0% | -0,9% | 1,9% | 0,2% | 15,5% | -18,5% | 452 | 30,3 | 51,3% | 4,34 / -4,98 |
| B | 2021 | -3,5% | -0,2% | 1,8% | 1,0% | 1,0% | 98,6% | -98,9% | 220 | 64,7 | 50,9% | 12,81 / -12,49 |
| B | 2022 | -17,2% | -18,1% | -15,8% | 0,9% | 1,4% | -75,2% | 57,1% | 296 | 65,9 | 45,6% | 5,42 / -6,01 |
| B | 2023 | -8,5% | -8,1% | -8,1% | 0,9% | -0,9% | 34,6% | -42,8% | 288 | 70,8 | 49,3% | 3,70 / -3,81 |
| B | 2024 | -1,7% | -0,5% | 0,9% | 1,0% | 0,4% | 5,0% | -5,5% | 339 | 60,2 | 48,4% | 4,29 / -4,59 |
| C | 2021 | -11,1% | -7,0% | -2,4% | 1,9% | 2,6% | 118,6% | -125,6% | 363 | 28,3 | 52,3% | 10,44 / -11,67 |
| C | 2022 | -29,5% | -32,6% | -30,7% | 1,6% | 0,4% | -80,7% | 48,1% | 408 | 31,1 | 44,1% | 4,04 / -4,74 |
| C | 2023 | 4,8% | 6,2% | 5,4% | 1,6% | -2,4% | 46,6% | -40,4% | 387 | 31,8 | 47,3% | 3,89 / -3,11 |
| C | 2024 | 4,2% | 6,1% | 8,0% | 1,9% | 0,1% | 15,8% | -9,8% | 456 | 30,2 | 50,9% | 4,57 / -4,75 |

| ver. | operazioni | durata | quota vinte | vincita / perdita (USDT) | uscite | discesa ai prezzi peggiori | ordini eseguiti / saltati | costo medio per lato | sbilancio medio / massimo | peso massimo | monete per lato (comprate, vendute): minimo / mediana |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1694 | 29,6 | 49,2% | 5,40 / -5,69 | ribilanciamento 1635, fine periodo 33, cambio di lato 22, moneta sparita 4 | 50,8% | 4506 / 3894 | 0,070% | 3,6% / 12,9% | 5,0% | [11, 12] / [18.0, 17.0] |
| B | 1143 | 65,2 | 48,4% | 6,14 / -6,23 | ribilanciamento 1017, cambio di lato 70, fine periodo 49, moneta sparita 7 | 50,8% | 6018 / 5519 | 0,070% | 2,9% / 9,9% | 4,4% | [9, 11] / [27.0, 25.0] |
| C | 1614 | 30,4 | 48,6% | 5,71 / -5,79 | ribilanciamento 1561, fine periodo 33, cambio di lato 12, moneta sparita 8 | 53,4% | 4250 / 3982 | 0,070% | 4,9% / 14,5% | 4,5% | [12, 12] / [18.0, 16.0] |

Operazioni peggiori (giorno in numero dal 1970):

| ver. | uscita (giorno) | moneta | lato | netto USDT | netto sul conto |
|---|---|---|---|---|---|
| A | 18750 | DOGEUSDT | venduto | -131,2 | -13,5% |
| A | 18743 | HNTUSDT | venduto | -87,8 | -8,8% |
| A | 18771 | RUNEUSDT | venduto | -72,5 | -7,2% |
| A | 19058 | SANDUSDT | venduto | -67,6 | -6,8% |
| A | 18750 | ZRXUSDT | venduto | -64,4 | -6,4% |
| B | 18771 | DOGEUSDT | venduto | -133,2 | -12,5% |
| B | 18764 | HNTUSDT | venduto | -102,7 | -10,3% |
| B | 18820 | AXSUSDT | venduto | -88,5 | -7,5% |
| B | 18778 | RUNEUSDT | venduto | -86,7 | -8,7% |
| B | 18743 | VETUSDT | venduto | -79,0 | -7,9% |
| C | 18750 | DOGEUSDT | venduto | -137,0 | -13,6% |
| C | 18750 | HNTUSDT | venduto | -95,0 | -9,2% |
| C | 18771 | RUNEUSDT | venduto | -73,9 | -7,4% |
| C | 18750 | ZRXUSDT | venduto | -66,0 | -6,6% |
| C | 18715 | THETAUSDT | venduto | -64,5 | -6,4% |

Casi contati (monete dell'universo con almeno 92 giorni di vita, minimo / mediana): 2021 60 / 91; 2022 92 / 96; 2023 83 / 94; 2024 85 / 89. Tornano con le regole; coincidono con le monete che hanno b (2024: mediana 89,5).
Funding stimato: nessun giorno in posizione. Dati orari mancanti: nessuno. Conto mai a zero. Liquidazione del lato venduto non simulata.
I giorni 1-3 gennaio 2021 e 30-31 dicembre 2024 sono fuori dall'esame (somma circa -0,06%, in `risultati.json`, voce `fuori_esame`).

## Controlli scritti prima
| ver. | conto | netto composto | somma | Sharpe (52 settimane) | discesa |
|---|---|---|---|---|---|
| A | 1.000 USDT | -39,1% | -43,4% | -0,63 | 44,4% |
| A | 10.000 USDT | -45,1% | -53,5% | -0,75 | 48,6% |
| A | ritardo di un’ora | -44,7% | -52,9% | -0,75 | 49,5% |
| A | conto severo | -46,0% | -55,3% | -0,80 | 50,8% |
| A | senza i 5 giorni migliori | -53,8% | -70,6% | -1,00 | 56,9% |
| B | 1.000 USDT | -28,1% | -27,2% | -0,40 | 46,6% |
| B | 10.000 USDT | -29,2% | -28,6% | -0,42 | 45,3% |
| B | ritardo di un’ora | -29,6% | -29,2% | -0,43 | 47,0% |
| B | conto severo | -32,1% | -32,8% | -0,48 | 48,6% |
| B | senza i 5 giorni migliori | -45,7% | -56,0% | -0,89 | 52,0% |
| C | 1.000 USDT | -31,5% | -30,4% | -0,40 | 46,6% |
| C | 10.000 USDT | -39,3% | -42,8% | -0,57 | 49,2% |
| C | ritardo di un’ora | -35,8% | -36,8% | -0,48 | 47,3% |
| C | conto severo | -40,6% | -44,6% | -0,58 | 49,6% |
| C | senza i 5 giorni migliori | -52,4% | -65,9% | -0,82 | 61,8% |

Controllo a caso (200 estrazioni, stessi lunedì, stesso numero di monete, stesse spese):

| ver. | il vero batte (composto) | il vero batte (Sharpe) | mediana a caso (composto) | mediana a caso (Sharpe) | senza la settimana migliore |
|---|---|---|---|---|---|
| A | 59 su 200 | 59 su 200 | -27,3% | -0,39 | -43,3% |
| B | 12 su 200 | 73 su 200 | -7,2% | -0,18 | -34,3% |
| C | 88 su 200 | 98 su 200 | -27,3% | -0,39 | -36,2% |

Somiglianza della classifica di b (correlazione dei ranghi, media sui 208 lunedì):

| ver. | con il volume | con la volatilità |
|---|---|---|
| A | -0,143 | -0,036 |
| C | -0,164 | 0,131 |

Conto da 10.000 USDT (punto 63):

| ver. | netto composto | ordini saltati | 2021 | 2022 | 2023 | 2024 | t robusto | probabilità |
|---|---|---|---|---|---|---|---|---|
| A | -45,1% | 854 | -16,9% | -25,9% | -5,2% | -5,9% | -1,61 | 0,05 |
| B | -29,2% | 1228 | -4,8% | -18,5% | -6,0% | -3,0% | -0,92 | 0,18 |
| C | -39,3% | 1046 | -15,8% | -29,1% | -1,5% | 3,4% | -1,15 | 0,13 |

Anni 2018-2020 a pronti (dal 2018-01-15, 0,15% per lato, senza funding; il lato venduto a pronti non si poteva fare):

| ver. | netto composto | somma | Sharpe | discesa | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|---|
| A | 0,3% | 4,4% | 0,09 | 31,7% | -16,5% | -3,3% | 24,3% |
| B | 41,4% | 37,6% | 0,90 | 14,0% | -8,7% | 6,1% | 45,9% |
| C | -29,4% | -30,1% | -0,57 | 36,1% | -21,3% | -12,3% | 2,2% |

Lati nel 2018-2020 (contributo sul conto):

| ver. | 2018 comprato / venduto | 2019 | 2020 |
|---|---|---|---|
| A | -110,3% / 94,6% | -5,8% / 4,3% | 74,6% / -50,7% |
| B | -90,7% / 83,1% | 3,0% / 4,2% | 79,8% / -40,5% |
| C | -106,5% / 85,3% | -17,1% / 5,9% | 58,3% / -53,5% |

Nel 2018 il minimo è di 6 monete per lato. Discesa al minuto: non fatta, perché nessuna versione passa (nessun dato scaricato).

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni: tutte negative nel 2021-2024. Togliere il mercato dalla regressione (C) cambia il segno del 2023 e del 2024, non l'esito. Tenere 4 settimane (B) riduce spese e perdita. I valori vicini dei parametri non sono stati calcolati.

## Anomalie e possibili errori
* Con 1.000 USDT si saltano per i minimi quasi la metà degli ordini (ritocchi piccoli, Bitcoin sotto 50 USDT). Con 10.000 il risultato è diverso e peggiore in A e C: l'esito non cambia.
* I due lati hanno contributi grandi e di segno opposto, che cambiano da un anno all'altro.
* Avvisi di numpy «Degrees of freedom <= 0»: non vengono dal conto (controllato); compatibili con `asticella.esame` a mazzo vuoto, non verificato riga per riga.
* La scomposizione lordo, spese, funding differisce dal netto di circa 0,00001% nei lunedì (le spese sono divise per il conto al momento dell'ordine). Il netto non ne è toccato.
* Nei motori comuni e nei dati non ho trovato errori.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho applicato
Quelle di «Chiuso prima del calcolo». In più:
* ordini a mercato all'apertura del lunedì; ultima uscita all'apertura del 30 dicembre 2024;
* funding regolamento per regolamento, al prezzo di apertura dell'ora;
* nel ritardo le quantità si calcolano al prezzo delle 01:00 e il regolamento fino alle 01:00 resta alla posizione vecchia;
* nel controllo a caso le monete comprate e vendute sono estratte senza ripetizioni; A e C usano le stesse estrazioni (stesso seme, stesse monete);
* nel 2018-2020 conto fino alla chiusura del 27 dicembre 2020, con i minimi e i passi di oggi;
* vincita e perdita medie in USDT; costo medio = spese (commissione più scarto) divise per il valore scambiato.

## Fatti per la scheda
* Con 1.000 USDT e circa 18 monete per lato al 50%, una posizione vale circa 28 USDT: i ritocchi settimanali stanno spesso sotto il minimo di 5 USDT e Bitcoin sotto il suo minimo di 50.
