# Prova 297: la tendenza e il tetto al 50% aiutano anche sulle regole vicine a F5?

Calcolata il 2026-12-23 (UTC). Regole in `DUECENTONOVANTASETTESIMA.md` (1c4bb20), punti ambigui in `verifica_duecentonovantasettesima.md`.
Controllo di robustezza: nessuna regola si adotta da qui, 0 varianti nel conto delle prove, periodo chiuso non aperto.

### Riepilogo
* La tendenza con il tetto alza lo Sharpe in **20** regole su 32, il composto in **29**, tutti e due in **20**.
* Differenza mediana di Sharpe: 0,060 su 2021-2024; 0,043 sul 2021-2022; 0,123 sul 2023-2024.
* Discesa mediana: -55% senza, -54% con; meno profonda in 20 regole su 32.
* Candidata (regola usata con tendenza e tetto): 1a su 32 con la tendenza; Sharpe 2,31, composto +8623%, discesa -38%, 3 stop.
* **Lettura scritta prima: incerta** (servivano 24 regole su 32 per «generale», meno di 16 per «dipende dal picco»).
* Le cinque medie: 3 su 5 battono F5 senza tendenza per Sharpe e composto; la condizione «non dipende dai 20 giorni» (almeno 4) **non è raggiunta**.

### La prova come è scritta (citata, non riformulata) e scala di tempo
> Le stesse 32 regole del lunedì della 296 [...], ognuna: senza niente (già calcolata nella 296, si rilegge); con la tendenza T1_s della 278 (via le monete contro la media dei 20 giorni, almeno 5 d'accordo per lato) e il tetto del 50% per moneta della 282 B. Stesso motore, 300%, stop, spese e funding della 296. [...] In più, solo per la regola usata, la tendenza con la media a 10, 15, 25, 30 e 40 giorni.

> Generale se la versione con la tendenza ha lo Sharpe più alto e il composto più alto in almeno 24 regole su 32, e la differenza mediana di Sharpe è positiva sul 2021-2022 e sul 2023-2024; dipende dal picco se succede in meno di 16 su 32; altrimenti incerta. Le medie: la tendenza non dipende dai 20 giorni se almeno 4 delle altre 5 battono F5 senza tendenza per Sharpe e composto.

Scala: decisione il lunedì, conto seguito con candele a 1 ora, dal 4 gennaio 2021 al 29 dicembre 2024.

### Implementazione (file, commit)
`research/programma7/duecentonovantasettesima.py` (non committato; commit del repo al momento del calcolo 1c4bb20). Importa senza modificarli la 296 (regole e motore), la 282 (tetto), la 275 e la 278.

Cancello: passato. Pesi identici alla 282 B; contro il motore orario della 282 differenza zero; composto e 3 stop uguali a quelli salvati. Contro la serie salvata della 282 B (stop al minuto): -1,1% sul capitale finale.

### Varianti provate (numero totale, elenco, percorso del registro)
37 calcoli nuovi, nessuno fallito: 32 regole con tendenza e tetto, 5 medie sulla regola usata. Le 32 «senza» sono quelle della 296. Registro `research/trials/duecentonovantasettesima.csv`: 37 righe più 1 del cancello.

### Risultati (per variante: operazioni o giorni, rendimento, discesa più grande, Sharpe su 365 giorni o 52 settimane, costo medio)
1456 giorni per ognuna, Sharpe base 365, al 300%, composto = guadagno totale dei quattro anni con reinvestimento. Ogni anno, costo annuo, lati non filtrati e contanti per il tetto sono in `risultati_duecentonovantasettesima/tabella.csv`; serie giornaliere in `serie_parte_1.csv.gz`, `serie_parte_2.csv.gz`, `serie_parte_3.csv.gz`.

#### Le 32 regole (ordinate per Sharpe con la tendenza)
| finestra, banda, pesi | Sharpe senza / con | composto senza / con | discesa senza / con | stop senza / con | monete comprate senza / con | monete vendute senza / con | Sharpe 2021-22 senza / con | Sharpe 2023-24 senza / con | alza tutti e due |
|---|---|---|---|---|---|---|---|---|---|
| 7, 20/40, volatilità (**usata**) | 2,15 / 2,31 | +2821% / +8623% | -43% / -38% | 2 / 3 | 24,6 / 17,9 | 24,6 / 19,2 | 2,35 / 2,12 | 1,93 / 2,56 | sì |
| 7, 20/40, uguali | 1,75 / 2,12 | +1647% / +7882% | -51% / -41% | 3 / 4 | 24,6 / 17,9 | 24,6 / 19,2 | 1,66 / 1,73 | 1,92 / 2,63 | sì |
| 7, 30/50, volatilità | 1,75 / 1,75 | +1039% / +1971% | -37% / -35% | 2 / 1 | 35,0 / 23,8 | 36,4 / 27,3 | 1,61 / 1,28 | 2,07 / 2,40 | sì |
| 7, 30/50, uguali | 1,45 / 1,73 | +596% / +2412% | -46% / -39% | 3 / 2 | 35,0 / 23,8 | 36,4 / 27,3 | 0,95 / 1,14 | 2,27 / 2,53 | sì |
| 14, 20/20, volatilità | 1,68 / 1,68 | +1750% / +2893% | -54% / -65% | 3 / 5 | 18,6 / 14,4 | 18,3 / 15,1 | 1,84 / 1,89 | 1,51 / 1,44 | no |
| 14, 20/20, uguali | 1,72 / 1,63 | +2339% / +3192% | -56% / -67% | 3 / 5 | 18,6 / 14,4 | 18,3 / 15,1 | 1,88 / 1,72 | 1,54 / 1,54 | no |
| 3, 30/50, volatilità | 1,63 / 1,61 | +882% / +2599% | -41% / -42% | 2 / 3 | 33,8 / 23,2 | 35,9 / 27,1 | 1,73 / 1,65 | 1,56 / 1,68 | no |
| 7, 10/30, volatilità | 1,66 / 1,60 | +2414% / +2800% | -56% / -56% | 4 / 5 | 14,5 / 11,8 | 12,8 / 10,9 | 1,33 / 1,33 | 2,14 / 2,02 | no |
| 7, 20/20, uguali | 1,47 / 1,53 | +1349% / +2500% | -54% / -55% | 5 / 6 | 18,6 / 14,5 | 18,1 / 14,7 | 1,21 / 1,23 | 1,90 / 1,94 | sì |
| 7, 10/30, uguali | 1,50 / 1,52 | +1911% / +2740% | -56% / -56% | 7 / 5 | 14,5 / 11,8 | 12,8 / 10,9 | 1,24 / 1,30 | 1,87 / 1,83 | sì |
| 3, 30/50, uguali | 1,51 / 1,51 | +903% / +3281% | -53% / -45% | 3 / 3 | 33,8 / 23,2 | 35,9 / 27,1 | 1,68 / 1,52 | 1,33 / 1,67 | sì |
| 14, 20/40, volatilità | 1,31 / 1,50 | +570% / +1501% | -58% / -42% | 3 / 3 | 25,1 / 18,1 | 25,6 / 20,0 | 1,30 / 1,39 | 1,36 / 1,63 | sì |
| 14, 20/40, uguali | 1,26 / 1,45 | +572% / +1657% | -67% / -51% | 3 / 4 | 25,1 / 18,1 | 25,6 / 20,0 | 1,35 / 1,39 | 1,18 / 1,53 | sì |
| 14, 10/30, volatilità | 1,42 / 1,38 | +1346% / +1543% | -51% / -52% | 5 / 6 | 14,6 / 11,9 | 14,0 / 11,8 | 1,17 / 1,37 | 1,90 / 1,47 | no |
| 14, 30/50, volatilità | 1,19 / 1,37 | +412% / +959% | -42% / -50% | 1 / 3 | 35,4 / 23,7 | 36,5 / 27,8 | 1,03 / 1,13 | 1,56 / 1,70 | sì |
| 7, 20/20, volatilità | 1,18 / 1,36 | +606% / +1285% | -63% / -62% | 6 / 7 | 18,6 / 14,5 | 18,1 / 14,7 | 0,89 / 1,01 | 1,66 / 1,82 | sì |
| 14, 30/50, uguali | 0,75 / 1,28 | +145% / +882% | -55% / -47% | 2 / 4 | 35,4 / 23,7 | 36,5 / 27,8 | 0,46 / 0,94 | 1,24 / 1,73 | sì |
| 3, 20/40, volatilità | 1,37 / 1,24 | +865% / +1235% | -40% / -63% | 5 / 7 | 23,4 / 17,3 | 23,2 / 18,4 | 1,30 / 0,98 | 1,57 / 1,73 | no |
| 30, 10/30, uguali | 1,06 / 1,16 | +547% / +835% | -55% / -47% | 5 / 6 | 15,1 / 12,5 | 14,8 / 12,6 | 0,84 / 0,75 | 1,37 / 1,68 | sì |
| 30, 20/40, uguali | 0,87 / 1,12 | +241% / +639% | -55% / -50% | 4 / 4 | 25,3 / 18,2 | 26,3 / 20,6 | 0,62 / 1,03 | 1,31 / 1,24 | sì |
| 14, 10/30, uguali | 1,23 / 1,12 | +935% / +776% | -56% / -72% | 6 / 11 | 14,6 / 11,9 | 14,0 / 11,8 | 1,15 / 1,27 | 1,42 / 0,93 | no |
| 30, 30/50, volatilità | 0,98 / 1,03 | +264% / +398% | -41% / -40% | 1 / 1 | 35,2 / 24,0 | 36,7 / 28,3 | 0,82 / 0,85 | 1,31 / 1,31 | sì |
| 30, 20/40, volatilità | 0,91 / 1,00 | +262% / +401% | -51% / -59% | 3 / 3 | 25,3 / 18,2 | 26,3 / 20,6 | 0,75 / 0,92 | 1,21 / 1,11 | sì |
| 3, 20/40, uguali | 0,83 / 0,95 | +243% / +622% | -54% / -65% | 7 / 9 | 23,4 / 17,3 | 23,2 / 18,4 | 0,53 / 0,61 | 1,41 / 1,65 | sì |
| 30, 10/30, volatilità | 1,13 / 0,93 | +670% / +407% | -46% / -46% | 4 / 6 | 15,1 / 12,5 | 14,8 / 12,6 | 0,83 / 0,61 | 1,58 / 1,39 | no |
| 3, 20/20, volatilità | 0,97 / 0,92 | +431% / +590% | -67% / -64% | 9 / 12 | 18,0 / 14,2 | 16,7 / 13,5 | 1,20 / 1,11 | 0,66 / 0,69 | no |
| 3, 10/30, volatilità | 0,33 / 0,92 | -13% / +416% | -91% / -79% | 13 / 11 | 13,2 / 10,9 | 10,3 / 8,6 | 0,14 / 0,67 | 0,60 / 1,24 | sì |
| 30, 20/20, uguali | 0,96 / 0,91 | +346% / +363% | -71% / -65% | 5 / 8 | 18,6 / 14,3 | 18,4 / 15,1 | 1,21 / 1,03 | 0,65 / 0,77 | no |
| 3, 20/20, uguali | 0,93 / 0,89 | +429% / +581% | -76% / -69% | 11 / 14 | 18,0 / 14,2 | 16,7 / 13,5 | 1,15 / 1,13 | 0,65 / 0,55 | no |
| 30, 20/20, volatilità | 0,95 / 0,75 | +323% / +198% | -62% / -56% | 4 / 7 | 18,6 / 14,3 | 18,4 / 15,1 | 1,12 / 0,87 | 0,73 / 0,60 | no |
| 30, 30/50, uguali | 0,42 / 0,69 | +38% / +146% | -49% / -49% | 3 / 3 | 35,2 / 24,0 | 36,7 / 28,3 | -0,08 / 0,24 | 1,38 / 1,26 | sì |
| 3, 10/30, uguali | 0,35 / 0,69 | -17% / +134% | -90% / -88% | 15 / 15 | 13,2 / 10,9 | 10,3 / 8,6 | 0,10 / 0,27 | 0,70 / 1,24 | sì |

#### Per voce (solo per descrivere)
| voce | valore | regole in cui alza tutti e due | differenza mediana di Sharpe |
|---|---|---|---|
| finestra | 3 | 4 su 8 | -0,01 |
| finestra | 7 | 7 su 8 | 0,12 |
| finestra | 14 | 4 su 8 | 0,09 |
| finestra | 30 | 5 su 8 | 0,07 |
| banda | 10/30 | 4 su 8 | -0,01 |
| banda | 20/20 | 2 su 8 | -0,04 |
| banda | 20/40 | 7 su 8 | 0,17 |
| banda | 30/50 | 7 su 8 | 0,12 |
| pesi | volatilità | 8 su 16 | 0,00 |
| pesi | uguali | 12 su 16 | 0,11 |

#### Le medie, sulla sola regola usata
| media | Sharpe senza / con | composto senza / con | discesa senza / con | stop senza / con | monete comprate senza / con | monete vendute senza / con | Sharpe 2021-22 senza / con | Sharpe 2023-24 senza / con | alza tutti e due |
|---|---|---|---|---|---|---|---|---|---|
| 10 giorni | 2,15 / 1,87 | +2821% / +3473% | -43% / -53% | 2 / 3 | 24,6 / 17,3 | 24,6 / 19,5 | 2,35 / 2,26 | 1,93 / 1,43 | no |
| 15 giorni | 2,15 / 2,29 | +2821% / +9389% | -43% / -39% | 2 / 2 | 24,6 / 17,7 | 24,6 / 19,4 | 2,35 / 2,58 | 1,93 / 1,97 | sì |
| 20 giorni | 2,15 / 2,31 | +2821% / +8623% | -43% / -38% | 2 / 3 | 24,6 / 17,9 | 24,6 / 19,2 | 2,35 / 2,12 | 1,93 / 2,56 | sì |
| 25 giorni | 2,15 / 2,32 | +2821% / +7741% | -43% / -37% | 2 / 1 | 24,6 / 18,1 | 24,6 / 19,3 | 2,35 / 2,02 | 1,93 / 2,71 | sì |
| 30 giorni | 2,15 / 2,16 | +2821% / +6443% | -43% / -37% | 2 / 1 | 24,6 / 17,6 | 24,6 / 19,4 | 2,35 / 2,15 | 1,93 / 2,22 | sì |
| 40 giorni | 2,15 / 1,68 | +2821% / +2178% | -43% / -47% | 2 / 3 | 24,6 / 17,4 | 24,6 / 20,0 | 2,35 / 1,57 | 1,93 / 1,83 | no |

Regole con ogni anno positivo: 22 senza, 26 con.

### Variante migliore e sua sensibilità alle varianti vicine
Nessuna si propone. La candidata è la prima con la tendenza (Sharpe 2,31) sulle 32 regole; sulle medie, 15, 25 e 30 giorni la migliorano rispetto a F5 senza tendenza, 10 e 40 no sullo Sharpe.

### Anomalie e possibili errori di motore o dati
Nessun errore trovato. Da sapere:
* La serie salvata della 282 B è con lo stop al minuto; qui lo stop è orario per tutte, come nella 296.
* Tendenza e tetto sono misurati insieme: non si sa quanto viene dall'una e quanto dall'altro.
* Le 32 regole sono parenti fra loro (stesso segnale, stesse monete): non sono 32 conferme indipendenti.
* Sono numeri del passato al 300%, non una previsione.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. La candidata era già stata scelta guardando questi anni (la tendenza T1_s fu scelta fra 12 varianti sul 2021 nella prova 278): questo controllo dice quanto la tendenza regge sulle regole vicine, non che la scelta fosse pulita. Va detto così al proprietario?

## Letture delle regole scelte
I 12 punti di `verifica_duecentonovantasettesima.md`, fissati prima del primo numero della griglia e non più toccati. (Dopo il calcolo ho corretto solo la scritta del verdetto sulle medie in «condizione non raggiunta», perché le regole non definiscono «dipende dai 20 giorni»: nessun numero cambia.)
