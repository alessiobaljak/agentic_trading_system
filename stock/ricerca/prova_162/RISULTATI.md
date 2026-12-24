# Prova 162: risultati (24 dicembre 2026, periodo 3 gennaio 2018 - 31 dicembre 2024, 1760 giorni)

## Riepilogo
* **Non è «vincente»** secondo la definizione scritta: V0 (media dei due modelli, notte), con le aste ufficiali (la lettura che decide), vince il 55,5% dei giorni (56,8% contando gli interessi; soglia 60), il 67% dei mesi (73% con gli interessi; soglia 75) e il 2022 è negativo (-1,5%).
* **Esame di sempre**: con le aste nessuna versione passa (V0 cade solo per il 2022: Sharpe 1,49, t 3,49). Con le barre V0 passa, ma non è la lettura che decide; inoltre il suo 2022 composto è -0,2% e risulta «positivo» solo perché l'esame guarda la somma dei giorni.
* V0 contro la 13 (aste): 11,4% contro 6,9% l'anno, Sharpe 1,49 contro 0,95, stessa discesa (-10%).
* Margine sottile: con 0,02% in più per lato V0 scende da 11,4% a 0,8% l'anno; si azzera con 0,022% per lato.
* Il periodo chiuso non è stato toccato. Nessun giudizio di credibilità (spetta al revisore).

## La prova e la scala di tempo
Regole: `REGOLE.md` e `AGGIUNTA_ASTE.md`; letture scelte: `AMBIGUITA.md`. Scala giornaliera: notte (chiusura - apertura) e giorno (apertura - chiusura). La storia di git è bloccata per quest'area: il salvataggio delle regole non è stato ricontrollato.

## Implementazione
`scarica.py` (prezzi 15:40-15:44 e chiusure non aggiustate), `prova.py` (passi `modelli`, `esame barre aste`, `futuro`), `test_prova162_regole.py` (6 controlli, circa 2 secondi). Nessun file salvato in git.

## Versioni provate
9 versioni dichiarate più la 13 di riferimento, ciascuna in due letture (barre, aste) con le letture di costo: 78 righe in `varianti.csv`. Nessuna versione non prevista. Serie nette: `risultati/serie.csv` (barre) e `risultati/serie_aste.csv` (aste).

## Risultati: aste ufficiali (decide)
| Versione | Rend. annuo oltre interessi | Sharpe | t robusto | Discesa | Giorni / sett. / mesi in guadagno | Giorno peggiore | Anni non positivi | Scarto per lato che azzera (punti base) | Probabilità con sconto 9 |
|---|---|---|---|---|---|---|---|---|---|
| L_NOTTE | 8,3% | 1,14 | 2,64 | -17,0% | 54,1 / 59 / 69 | -3,1% | 2022 | 1,64 | 0,91 |
| L_GIORNO | 3,6% | 0,38 | 1,13 | -20,2% | 49,9 / 54 / 58 | -3,8% | 2022, 2023 | 0,82 | 0,31 |
| L_TUTTI | 12,2% | 0,92 | 2,45 | -24,4% | 53,2 / 57 / 58 | -6,8% | 2022, 2023 | 1,24 | 0,82 |
| A_NOTTE | 12,3% | 1,72 | 3,76 | -8,3% | 56,3 / 58 / 71 | -3,8% | 2022 | 2,34 | 0,99 |
| A_GIORNO | 2,5% | 0,31 | 0,89 | -23,4% | 51,3 / 55 / 60 | -2,9% | 2022, 2023 | 0,59 | 0,25 |
| A_TUTTI | 15,1% | 1,20 | 3,02 | -25,8% | 54,1 / 58 / 64 | -4,4% | 2022 | 1,47 | 0,94 |
| **M_NOTTE (V0)** | 11,4% | 1,49 | 3,49 | -10,0% | 55,5 / 60 / 67 | -2,9% | 2022 | 2,20 | 0,99 |
| M_GIORNO | 3,4% | 0,37 | 1,09 | -21,8% | 51,1 / 55 / 60 | -2,8% | 2022, 2023 | 0,77 | 0,30 |
| M_TUTTI | 15,2% | 1,12 | 3,01 | -22,4% | 54,3 / 57 / 62 | -5,1% | 2022, 2023 | 1,49 | 0,93 |
| 13 | 6,9% | 0,95 | 2,76 | -10,1% | 56,0 / 56 / 58 | -3,4% | 2019, 2023 | 1,38 | 0,84 |

SPY sugli stessi giorni: 10,9% l'anno oltre interessi, Sharpe 0,64, discesa -33,8%. Beta di V0: 0,12; probabilità di battere lo SPY 0,98.

## Risultati: barre giornaliere (accanto, per confronto con la 13 di prima)
| Versione | Rend. annuo oltre interessi | Sharpe | t robusto | Discesa | Giorni / sett. / mesi in guadagno | Giorno peggiore | Anni non positivi | Scarto per lato che azzera (punti base) | Probabilità con sconto 9 |
|---|---|---|---|---|---|---|---|---|---|
| L_NOTTE | 9,7% | 1,32 | 2,99 | -13,5% | 54,6 / 59 / 67 | -3,2% | 2022 | 1,89 | 0,97 |
| L_GIORNO | 5,2% | 0,52 | 1,54 | -17,9% | 50,5 / 55 / 62 | -3,8% | 2022, 2023 | 1,12 | 0,54 |
| L_TUTTI | 15,4% | 1,12 | 2,95 | -22,9% | 54,0 / 58 / 60 | -6,9% | 2022 | 1,51 | 0,95 |
| A_NOTTE | 13,2% | 1,86 | 4,02 | -7,7% | 56,0 / 60 / 70 | -3,4% | 2022 | 2,51 | 1,00 |
| A_GIORNO | 3,8% | 0,44 | 1,26 | -20,9% | 51,8 / 56 / 60 | -2,9% | 2022, 2023 | 0,84 | 0,46 |
| A_TUTTI | 17,5% | 1,37 | 3,42 | -23,8% | 54,5 / 59 / 70 | -4,3% | 2022 | 1,68 | 0,99 |
| **M_NOTTE (V0)** | 12,9% | 1,68 | 3,82 | -6,5% | 55,8 / 59 / 69 | -2,5% | nessuno | 2,46 | 1,00 |
| M_GIORNO | 5,1% | 0,53 | 1,57 | -19,2% | 51,3 / 56 / 62 | -2,8% | 2022, 2023 | 1,10 | 0,55 |
| M_TUTTI | 18,7% | 1,34 | 3,54 | -20,9% | 54,7 / 59 / 64 | -5,0% | 2022 | 1,79 | 0,99 |
| 13 | 8,0% | 1,10 | 3,04 | -9,1% | 55,5 / 57 / 61 | -3,2% | 2019, 2023 | 1,59 | 0,95 |

## V0: le letture dei costi
Aste (decide):

| Lettura | Rend. annuo | Sharpe | t | Discesa | Giorni / mesi | Anni non positivi |
|---|---|---|---|---|---|---|
| base | 11,4% | 1,49 | 3,49 | -10,0% | 55,5 / 67 | 2022 |
| +0,02% per lato | 0,8% | 0,14 | 0,32 | -25,7% | 49,8 / 42 | 2018, 2019, 2022, 2023 |
| +0,05% per lato | -13,4% | -1,90 | -4,42 | -63,5% | 41,2 / 17 | 2018, 2019, 2021, 2022, 2023, 2024 |
| azioni intere (lettura accanto) | 7,2% | 1,46 | 3,10 | -6,0% | 53,9 / 64 | 2018, 2022 |

Barre:

| Lettura | Rend. annuo | Sharpe | t | Discesa | Giorni / mesi | Anni non positivi |
|---|---|---|---|---|---|---|
| base | 12,9% | 1,68 | 3,82 | -6,5% | 55,8 / 69 | nessuno |
| +0,02% per lato | 2,1% | 0,32 | 0,72 | -22,2% | 49,8 / 43 | 2018, 2019, 2022, 2023 |
| +0,05% per lato | -12,2% | -1,73 | -3,94 | -60,1% | 42,0 / 20 | 2018, 2019, 2021, 2022, 2023, 2024 |
| azioni intere (lettura accanto) | 8,4% | 1,68 | 3,47 | -5,8% | 54,8 / 68 | 2018, 2022 |

| Anno (composto, oltre interessi) | V0 barre | V0 aste | 13 barre | 13 aste |
|---|---|---|---|---|
| 2018 | 3,0% | 2,7% | 1,0% | 1,2% |
| 2019 | 4,5% | 4,7% | -1,0% | -0,9% |
| 2020 | 41,4% | 38,6% | 20,3% | 17,5% |
| 2021 | 23,6% | 18,5% | 17,9% | 12,7% |
| 2022 | -0,2% | -1,5% | 9,9% | 9,7% |
| 2023 | 7,3% | 7,3% | -3,3% | -2,9% |
| 2024 | 15,9% | 14,1% | 13,8% | 12,5% |

## Variante migliore e varianti vicine
Fra le versioni, per Sharpe: A_NOTTE (1,72, 12,3%, ma 2022 negativo), poi V0 (1,49), L_NOTTE (1,14). V0 era fissata prima: resta lei. Le tre notti stanno fra 1,14 e 1,72; i tre «giorno» sono deboli (Sharpe 0,31-0,38, due anni negativi) e «tutti e due» aggiunge rendimento ma più che raddoppia la discesa (-22% contro -10%). Guadagni concentrati in 2020, 2021 e 2024; senza i 10 giorni migliori V0 passa da 11,1% a 7,7% l'anno (media annua semplice).
Peggior giorno di V0: -2,9% (9 novembre 2020): 65 giorni medi per recuperarlo (9 giorni vincenti medi).

## Anomalie e dubbi
1. **Il modello ad alberi (A) si ferma a 10-12 alberi su 200.** L'arresto anticipato di serie si accende sopra 10.000 righe e la sua tolleranza (1e-7) è della stessa grandezza dei miglioramenti possibili su rendimenti giornalieri. Eseguito come scritto (parametri dichiarati, lettura 6 di `AMBIGUITA.md`), ma A non è il modello a 200 alberi che ci si aspetterebbe.
2. **Azioni intere**: con 10.000 $ e 100 $ per nome, 45 nomi su 100 ricevono zero azioni e il lordo scende al 22,8% lunghi più 21,2% corti (44% invece di 100%). La riga «azioni intere» è quindi un portafoglio diverso: V0 aste 7,2% l'anno, Sharpe 1,46, 53,9% giorni in guadagno. Le aste non accettano frazioni; anche il prestito dei titoli al ribasso non è controllato.
3. **Universo**: il prezzo minimo di 5 $ è applicato al prezzo aggiustato (che dipende da frazionamenti e dividendi futuri), ereditato dalla 13.
4. **Movimenti estremi**: 44 posizioni notturne di V0 oltre il 30% (GME, KODK, NVAX, GFAI...) sommano +12,6 punti in sette anni (circa 1,8 l'anno). Sembrano eventi veri, ma non sono stati controllati uno per uno e il riempimento all'asta in quei casi non è garantito.
5. **Aste contro barre**: differenza mediana 0,005% all'apertura, ma il 2,4% dei casi differisce oltre lo 0,5%. Con le aste V0 perde circa 1,5 punti l'anno (soprattutto 2021 e 2020), la 13 circa 1,1. La barra è usata al posto dell'asta nello 0,03% dei prezzi di V0 (97 su 352.000) e nello 0,08% della 13 (337 su 407.200).
6. Dati d'ingresso e bersaglio di allenamento restano sulle barre (apertura = primo scambio): il modello può aver imparato in parte il rumore di quel prezzo.
7. Prezzi 15:40-15:44: mancano nello 0,22% dei casi; 360 casi su 1,09 milioni distano oltre il 5% dalla chiusura (2 oltre il 30%). Le sedute corte dell'elenco coincidono con quelle viste nei volumi di SPY.
8. «Tutti e due» con 10.000 $ significa operare in giornata sotto i 25.000 $: da controllare le regole del conto.
9. Lo scarto vero delle aste con ordini nostri non è misurato.

## Controlli
* Guardare il futuro: previsioni rifatte per 15/6/2018, 17/3/2021 e 5/8/2024 con dati troncati e dati non ancora noti cancellati, modelli riaddestrati: differenza massima 0 in tutte le 18 combinazioni (`risultati/prova_futuro.json`).
* La 13 rifatta coincide con `prova_013/risultati/serie_1.csv` sui 2036 giorni (differenza 1e-16); le sue posizioni rifatte qui danno la stessa serie.

## Varianti non previste che proporrei (non eseguite)
* A senza arresto anticipato (200 alberi veri).
* Allenamento e dati d'ingresso sui prezzi d'asta.
* Meno nomi (per esempio 20 per lato) per poter usare azioni intere con 10.000 $.

## Domande aperte
* Per gli anni «in guadagno» vale la somma dei giorni (come l'esame) o il rendimento composto? Cambia l'esito di V0 nella lettura a barre (2022).
* La quota dei giorni in guadagno si conta con o senza interessi? Qui nessuna delle due arriva a 60.

## Tutte le letture scelte
Sono in `AMBIGUITA.md` (14 punti, scritti prima dei calcoli; il 14 riguarda le aste).
