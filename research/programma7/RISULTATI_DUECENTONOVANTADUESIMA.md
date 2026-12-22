# Prova 292: quanto costano i minuti fra la mezzanotte e l'acquisto

## Riepilogo
**La regola di decisione non passa** né per F5 con la tendenza e il tetto (1,38 punti l'anno fra il minuto 15 e il 2, t 0,81; servivano 2 e 1,5)
né per F5 (-0,16 fra il 10 e il 2, t -0,19). Il ritardo si lascia com'è. A mercato, nessun costo a nessun minuto è distinguibile da zero.
Accanto (senza peso): con gli ordini limite messi tardi il conto peggiora di più.

## La prova come è scritta e scala di tempo
«Costo del ritardo al minuto k = somma su tutte le monete di D × (P_k / P_0 − 1)»; regole `DUECENTONOVANTADUESIMA.md` con «Chiuso prima del calcolo» (commit 8154c3e).
Scala: lunedì, candele da 1 minuto, dal 4 gennaio 2021 al 30 dicembre 2024.

## Implementazione
`research/programma7/duecentonovantaduesima.py` (usa ordini e file di `duecentonovantesima.py`; non committati, albero al commit 8154c3e). Nessun caso casuale.

## Varianti provate
Nessuna variante di strategia: 10 minuti per 2 strategie, gli ordini limite a 4 minuti (accanto), la regola. Registro: `research/trials/duecentonovantaduesima.csv`.

## Risultati
Positivo = ritardare costa. Percentuali del conto al 300%. «L'anno» = media per lunedì × 52, anche dentro ogni anno. Ordini senza dati (esclusi da ogni minuto):
6 per F5, 5 per la tendenza.


### F5 (208 lunedì; fermo per lo stop: 2021-02-15)

| minuto | per lunedì | l'anno | t | t robusto | 2021 | 2022 | 2023 | 2024 | senza i 5 peggiori | comprate (t) | vendute (t) | fattore sul saldo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0,016 | -0,84 | -1,9 | -1,8 | -2,13 | -0,79 | 0,04 | -0,50 | -1,35 | 1,29 (1,6) | -2,13 (-2,5) | 1,034 |
| 2 | -0,017 | -0,89 | -1,3 | -1,2 | -3,12 | -0,55 | 0,13 | -0,07 | -1,65 | -0,04 (-0,0) | -0,85 (-0,7) | 1,036 |
| 3 | -0,023 | -1,20 | -1,7 | -1,6 | -2,56 | -0,83 | -0,51 | -0,94 | -2,08 | -1,98 (-1,4) | 0,77 (0,6) | 1,049 |
| 5 | -0,007 | -0,39 | -0,5 | -0,7 | 0,17 | 0,08 | 0,66 | -2,42 | -1,12 | -2,13 (-1,2) | 1,74 (1,0) | 1,015 |
| 10 | -0,020 | -1,05 | -1,0 | -1,0 | -3,85 | 0,43 | 1,83 | -2,64 | -2,01 | -1,10 (-0,4) | 0,05 (0,0) | 1,042 |
| 15 | -0,010 | -0,54 | -0,4 | -0,5 | -2,26 | 1,37 | 0,85 | -2,12 | -1,87 | -2,13 (-0,7) | 1,59 (0,5) | 1,020 |
| 20 | -0,003 | -0,17 | -0,1 | -0,1 | -0,38 | 0,61 | 1,05 | -1,94 | -1,53 | 0,35 (0,1) | -0,52 (-0,1) | 1,006 |
| 30 | 0,006 | 0,34 | 0,2 | 0,2 | 3,81 | 1,40 | -0,77 | -2,96 | -1,14 | -3,96 (-0,9) | 4,30 (1,0) | 0,985 |
| 45 | -0,005 | -0,27 | -0,2 | -0,2 | 5,61 | 1,60 | -3,37 | -4,71 | -2,04 | -7,34 (-1,6) | 7,07 (1,5) | 1,008 |
| 60 | -0,006 | -0,29 | -0,2 | -0,2 | 4,71 | 2,35 | -3,95 | -4,09 | -2,18 | -8,30 (-1,6) | 8,01 (1,5) | 1,009 |

Dal minuto 1 (toglie il possibile rimbalzo): minuto 2: -0,05 (t -0,1); minuto 3: -0,36 (t -0,7); minuto 5: 0,45 (t 0,8); minuto 10: -0,21 (t -0,2); minuto 15: 0,30 (t 0,3); minuto 20: 0,66 (t 0,5); minuto 30: 1,18 (t 0,8); minuto 45: 0,57 (t 0,3); minuto 60: 0,55 (t 0,3)

**Regola (10 meno il 2)**: -0,16 punti l'anno, t -0,19 (robusto -0,21), per anno 2021 -0,73, 2022 0,98, 2023 1,69, 2024 -2,56, anni positivi 2 su 4: **non passa**.

**Punto 6 (senza peso): ordini limite del bot messi al minuto k**

| minuto | spesa totale 2021-2024 (rispetto a P_0) | l'anno in più del minuto 0 | t | fattore sul saldo contro il minuto 0 |
|---|---|---|---|---|
| 0 | 19,06 | 0 |  | 1,000 |
| 2 | 18,53 | -0,13 | -0,1 | 1,005 |
| 10 | 19,94 | 0,22 | 0,2 | 0,990 |
| 15 | 23,30 | 1,06 | 0,7 | 0,957 |

### F5 con la tendenza e il tetto al 50% (208 lunedì; fermo per lo stop: 2021-02-15)

| minuto | per lunedì | l'anno | t | t robusto | 2021 | 2022 | 2023 | 2024 | senza i 5 peggiori | comprate (t) | vendute (t) | fattore sul saldo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | -0,023 | -1,22 | -1,5 | -1,7 | -1,92 | -2,08 | -0,90 | -0,02 | -2,26 | 1,60 (1,4) | -2,82 (-2,4) | 1,050 |
| 2 | -0,015 | -0,78 | -0,6 | -0,7 | -0,61 | -3,08 | 0,23 | 0,35 | -2,50 | -0,06 (-0,0) | -0,72 (-0,4) | 1,030 |
| 3 | -0,018 | -0,92 | -0,7 | -0,8 | 0,19 | -2,24 | -0,51 | -1,10 | -2,67 | -2,80 (-1,3) | 1,88 (1,0) | 1,036 |
| 5 | -0,004 | -0,23 | -0,2 | -0,2 | -0,71 | -0,30 | 1,36 | -1,26 | -1,62 | -2,81 (-1,1) | 2,58 (1,1) | 1,008 |
| 10 | 0,004 | 0,19 | 0,1 | 0,1 | -5,65 | 0,76 | 2,90 | 2,60 | -1,17 | -0,25 (-0,1) | 0,44 (0,1) | 0,990 |
| 15 | 0,012 | 0,61 | 0,3 | 0,4 | -3,63 | 0,50 | 3,84 | 1,63 | -1,28 | -1,63 (-0,4) | 2,24 (0,5) | 0,973 |
| 20 | 0,031 | 1,60 | 0,7 | 0,9 | -0,15 | -1,22 | 6,41 | 1,35 | -0,77 | 2,20 (0,4) | -0,60 (-0,1) | 0,934 |
| 30 | 0,045 | 2,31 | 0,9 | 1,2 | 2,21 | 0,16 | 6,97 | -0,04 | 0,12 | -2,62 (-0,4) | 4,94 (0,8) | 0,907 |
| 45 | 0,056 | 2,89 | 1,1 | 1,3 | 3,42 | 3,67 | 6,23 | -1,67 | 0,11 | -7,36 (-1,1) | 10,24 (1,6) | 0,886 |
| 60 | 0,038 | 1,97 | 0,7 | 0,8 | 1,76 | 3,78 | 4,59 | -2,18 | -0,57 | -9,69 (-1,3) | 11,66 (1,6) | 0,919 |

Dal minuto 1 (toglie il possibile rimbalzo): minuto 2: 0,45 (t 0,7); minuto 3: 0,30 (t 0,4); minuto 5: 0,99 (t 1,1); minuto 10: 1,42 (t 1,0); minuto 15: 1,83 (t 1,0); minuto 20: 2,82 (t 1,4); minuto 30: 3,54 (t 1,4); minuto 45: 4,11 (t 1,5); minuto 60: 3,19 (t 1,1)

**Regola (15 meno il 2)**: 1,38 punti l'anno, t 0,81 (robusto 0,96), per anno 2021 -3,02, 2022 3,59, 2023 3,61, 2024 1,28, anni positivi 3 su 4: **non passa**.

**Punto 6 (senza peso): ordini limite del bot messi al minuto k**

| minuto | spesa totale 2021-2024 (rispetto a P_0) | l'anno in più del minuto 0 | t | fattore sul saldo contro il minuto 0 |
|---|---|---|---|---|
| 0 | 28,60 | 0 |  | 1,000 |
| 2 | 31,44 | 0,71 | 0,5 | 0,970 |
| 10 | 38,12 | 2,38 | 1,2 | 0,906 |
| 15 | 40,76 | 3,04 | 1,3 | 0,882 |

## Variante migliore e sensibilità
Non c'è una variante da scegliere. A mercato il costo cambia segno fra minuti e fra anni; comprate e vendute vanno in versi opposti (al minuto 60 per F5:
-8,30 e 8,01 l'anno).

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato. Stessi file e stessi limiti della prova 290.
* I pesi sono senza stop: il lunedì della ripartenza dopo lo stop del febbraio 2021 un conto vero comprerebbe tutto da zero, qui solo la variazione.

## Varianti non previste che proporrei (non eseguite)
Il punto 6 con la finestra di 60 minuti piena (dal minuto k al minuto k+60): servono i minuti 61-75, che non sono stati scaricati. Con la finestra che finisce al
minuto 60 gli ordini messi tardi hanno meno tempo per eseguirsi, e una parte della spesa in più al minuto 15 può venire da qui.

## Domande aperte
Il punto 6 dice «limite a P_k per 60 minuti o fino al minuto 60»: le due cose non coincidono; il numero va usato con la riserva qui sopra?

## Letture delle regole scelte
1. Punto 6: la finestra va dal minuto k al minuto 60 (i dati finiscono lì), poi a mercato all'apertura del minuto 60; spesa = commissione (e scarto a mercato) più il
movimento rispetto a P_0. 2. «Per anno» = media per lunedì dell'anno × 52. 3. «I 5 peggiori» = i 5 lunedì con il costo più alto. 4. Il fattore sul saldo è sui
lunedì non fermi. 5. Il t della regola è quello semplice.
