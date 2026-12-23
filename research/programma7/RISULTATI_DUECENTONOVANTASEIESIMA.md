# Prova 296: F5 e G1 si sarebbero scelte così anche guardando solo il 2021-2024?

Calcolata il 2026-12-23 (UTC). Regole in `DUECENTONOVANTASEIESIMA.md` (a0fa35d), punti ambigui in `verifica_duecentonovantaseiesima.md`.
È un controllo sulla scelta già fatta: **nessuna di queste regole si adotta da qui** e nessuna entra nel conto delle prove.

### Riepilogo
| | posizione su 32 | Sharpe della usata | Sharpe della prima | quota | lettura scritta prima |
|---|---|---|---|---|---|
| Lunedì (F5) | 1 | 2,15 | 2,15 | 100% | **la scelta regge** |
| Ogni giorno (G1) | 6 | 1,86 | 2,16 | 86% | **incerta** |

* Lunedì: la regola usata è la prima; la seconda (stessa con pesi uguali) ha Sharpe 1,75, l'82% della usata.
* Ogni giorno: la regola usata è fra le prime 8 ma non arriva al 90% della prima (finestra 3 giorni, banda 30/50, pesi secondo la volatilità). Con il criterio di allora alla lettera (prima ogni anno positivo) è quarta; la lettura resta incerta.
* Sharpe minimo, mediano e massimo: lunedì 0,33 / 1,21 / 2,15; ogni giorno 0,75 / 1,42 / 2,16.
* Con ogni anno positivo: 22 su 32 il lunedì, 21 su 32 ogni giorno. Con composto 2021-2024 positivo: 30 e 32 su 32.

### La prova come è scritta (citata, non riformulata) e scala di tempo
> Il segnale resta quello (meno il funding medio dei giorni prima, fra le 100 monete della settimana). La griglia è fissata qui, attorno alla regola usata, tutte le combinazioni: finestra del funding 3, 7 (usata), 14, 30 giorni; banda 20/20 (nessuna banda), 20/40 (usata), 10/30, 30/50; pesi secondo l'inverso della volatilità dei 30 giorni (usati), uguali. 32 regole decise il lunedì (F5) e le stesse 32 decise ogni giorno (G1). [...] Dal 4 gennaio 2021 al 29 dicembre 2024.

> Il criterio di allora: ogni anno positivo, poi lo Sharpe più alto (giorni, base 365). [...] La scelta regge se la regola usata è fra le prime 8 su 32 per Sharpe e ha almeno il 90% dello Sharpe della prima; non regge se è nella metà bassa (dalla 17 in giù) o sotto il 75% della prima; altrimenti incerta.

Scala: decisione settimanale o giornaliera, conto seguito con candele a 1 ora. Leva 300%, stop del conto vero, ordini limite, spese e funding delle prove 275 e 278.

### Implementazione (file, commit)
`research/programma7/duecentonovantaseiesima.py` (non committato; il commit scritto nel registro è quello del repo al momento del calcolo, 7b9ff1b). Importa senza modificarli i motori delle prove 257 e 275. Dati solo tramite `research/src/vault.py`.

Cancello di partenza: passato. F5 finale 29,213123 (salvato uguale, differenza massima di un giorno 4,4e-16), G1 17,095967 (2,2e-16); pesi identici a quelli originali, stessi giorni fermi.

### Varianti provate (numero totale, elenco, percorso del registro)
64 regole, tutte calcolate, nessuna fallita: decisione (lunedì, ogni giorno) x finestra (3, 7, 14, 30) x banda (20/20, 20/40, 10/30, 30/50) x pesi (volatilità, uguali). Registro `research/trials/duecentonovantaseiesima.csv`: 64 righe di regole più 2 righe del cancello. Varianti nel conto delle prove: 0 (regole, sezione 5).

### Risultati (per variante: operazioni o giorni, rendimento, discesa più grande, Sharpe su 365 giorni o 52 settimane, costo medio)
Tutte su 1456 giorni, Sharpe base 365. «Composto» è il guadagno totale dei quattro anni con reinvestimento, al 300%, su dati del passato. «Discesa più grande» con le chiusure orarie. Tutti i numeri anche in `risultati_duecentonovantaseiesima/tabella.csv`; serie giornaliere in `serie_parte_1.csv.gz`, `serie_parte_2.csv.gz`, `serie_parte_3.csv.gz`.

#### Decise il lunedì (F5)
| posizione | finestra | banda | pesi | Sharpe | quota della prima | composto 2021-24 | discesa più grande | 2021 | 2022 | 2023 | 2024 | stop | costo annuo | monete comprate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 **usata** | 7 | 20/40 | volatilità | 2,15 | 100% | +2821% | -43% | +415% | +58% | +50% | +139% | 2 | 4,9% | 24,6 |
| 2 | 7 | 20/40 | uguali | 1,75 | 82% | +1647% | -51% | +216% | +41% | +71% | +130% | 3 | 5,0% | 24,6 |
| 3 | 7 | 30/50 | volatilità | 1,75 | 81% | +1039% | -37% | +158% | +40% | +45% | +117% | 2 | 4,6% | 35,0 |
| 4 | 14 | 20/20 | uguali | 1,72 | 80% | +2339% | -56% | +398% | +50% | +62% | +101% | 3 | 5,6% | 18,6 |
| 5 | 14 | 20/20 | volatilità | 1,68 | 78% | +1750% | -54% | +281% | +63% | +28% | +133% | 3 | 5,7% | 18,6 |
| 6 | 7 | 10/30 | volatilità | 1,66 | 78% | +2414% | -56% | +144% | +54% | +41% | +376% | 4 | 4,9% | 14,5 |
| 7 | 3 | 30/50 | volatilità | 1,63 | 76% | +882% | -41% | +180% | +47% | +13% | +111% | 2 | 5,6% | 33,8 |
| 8 | 3 | 30/50 | uguali | 1,51 | 70% | +903% | -53% | +214% | +44% | +26% | +76% | 3 | 5,6% | 33,8 |
| 9 | 7 | 10/30 | uguali | 1,50 | 70% | +1911% | -56% | +157% | +36% | +92% | +201% | 7 | 5,1% | 14,5 |
| 10 | 7 | 20/20 | uguali | 1,47 | 68% | +1349% | -54% | +169% | +17% | +106% | +124% | 5 | 7,4% | 18,6 |
| 11 | 7 | 30/50 | uguali | 1,45 | 68% | +596% | -46% | +51% | +26% | +73% | +111% | 3 | 4,6% | 35,0 |
| 12 | 14 | 10/30 | volatilità | 1,42 | 66% | +1346% | -51% | +172% | +17% | +57% | +188% | 5 | 4,7% | 14,6 |
| 13 | 3 | 20/40 | volatilità | 1,37 | 64% | +865% | -40% | +112% | +61% | +12% | +154% | 5 | 5,8% | 23,4 |
| 14 | 14 | 20/40 | volatilità | 1,31 | 61% | +570% | -58% | +115% | +31% | +50% | +59% | 3 | 4,1% | 25,1 |
| 15 | 14 | 20/40 | uguali | 1,26 | 59% | +572% | -67% | +165% | +19% | +59% | +35% | 3 | 4,2% | 25,1 |
| 16 | 14 | 10/30 | uguali | 1,23 | 57% | +935% | -56% | +217% | +2% | +104% | +57% | 6 | 4,9% | 14,6 |
| 17 | 14 | 30/50 | volatilità | 1,19 | 56% | +412% | -42% | +79% | +23% | +27% | +84% | 1 | 3,5% | 35,4 |
| 18 | 7 | 20/20 | volatilità | 1,18 | 55% | +606% | -63% | +47% | +39% | +50% | +130% | 6 | 7,4% | 18,6 |
| 19 | 30 | 10/30 | volatilità | 1,13 | 53% | +670% | -46% | +72% | +15% | +114% | +82% | 4 | 4,6% | 15,1 |
| 20 | 30 | 10/30 | uguali | 1,06 | 49% | +547% | -55% | +103% | -1% | +178% | +16% | 5 | 5,0% | 15,1 |
| 21 | 30 | 30/50 | volatilità | 0,98 | 46% | +264% | -41% | +42% | +25% | +54% | +33% | 1 | 3,2% | 35,2 |
| 22 | 3 | 20/20 | volatilità | 0,97 | 45% | +431% | -67% | +258% | -2% | -31% | +119% | 9 | 8,5% | 18,0 |
| 23 | 30 | 20/20 | uguali | 0,96 | 45% | +346% | -71% | +170% | +12% | +67% | -12% | 5 | 4,9% | 18,6 |
| 24 | 30 | 20/20 | volatilità | 0,95 | 44% | +323% | -62% | +114% | +25% | +39% | +14% | 4 | 4,9% | 18,6 |
| 25 | 3 | 20/20 | uguali | 0,93 | 43% | +429% | -76% | +345% | -21% | -31% | +117% | 11 | 8,7% | 18,0 |
| 26 | 30 | 20/40 | volatilità | 0,91 | 42% | +262% | -51% | +108% | -19% | +49% | +44% | 3 | 3,8% | 25,3 |
| 27 | 30 | 20/40 | uguali | 0,87 | 41% | +241% | -55% | +110% | -31% | +73% | +36% | 4 | 3,9% | 25,3 |
| 28 | 3 | 20/40 | uguali | 0,83 | 39% | +243% | -54% | -2% | +29% | +25% | +116% | 7 | 6,0% | 23,4 |
| 29 | 14 | 30/50 | uguali | 0,75 | 35% | +145% | -55% | +15% | +7% | +42% | +39% | 2 | 3,7% | 35,4 |
| 30 | 30 | 30/50 | uguali | 0,42 | 20% | +38% | -49% | -0% | -35% | +73% | +24% | 3 | 3,3% | 35,2 |
| 31 | 3 | 10/30 | uguali | 0,35 | 16% | -17% | -90% | -24% | -33% | -43% | +183% | 15 | 7,7% | 13,2 |
| 32 | 3 | 10/30 | volatilità | 0,33 | 15% | -13% | -91% | -15% | -28% | -59% | +250% | 13 | 7,3% | 13,2 |

#### Decise ogni giorno (G1)
| posizione | finestra | banda | pesi | Sharpe | quota della prima | composto 2021-24 | discesa più grande | 2021 | 2022 | 2023 | 2024 | stop | costo annuo | monete comprate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 30/50 | volatilità | 2,16 | 100% | +1571% | -36% | +532% | +34% | +9% | +82% | 1 | 13,0% | 34,6 |
| 2 | 3 | 20/40 | volatilità | 2,01 | 93% | +2199% | -38% | +394% | +36% | +18% | +188% | 1 | 14,9% | 24,3 |
| 3 | 7 | 30/50 | volatilità | 1,94 | 90% | +1168% | -32% | +318% | +32% | -9% | +152% | 0 | 8,9% | 35,4 |
| 4 | 7 | 30/50 | uguali | 1,90 | 88% | +1279% | -37% | +367% | +30% | +3% | +119% | 1 | 8,7% | 35,4 |
| 5 | 3 | 20/20 | volatilità | 1,89 | 88% | +3600% | -57% | +1422% | +17% | -21% | +163% | 3 | 24,0% | 18,2 |
| 6 **usata** | 7 | 20/40 | volatilità | 1,86 | 86% | +1610% | -46% | +336% | +50% | +7% | +144% | 1 | 9,6% | 25,2 |
| 7 | 3 | 30/50 | uguali | 1,80 | 83% | +1147% | -50% | +561% | +32% | +19% | +20% | 1 | 13,1% | 34,6 |
| 8 | 7 | 20/40 | uguali | 1,66 | 77% | +1473% | -55% | +356% | +45% | +28% | +86% | 1 | 9,4% | 25,2 |
| 9 | 14 | 20/40 | volatilità | 1,66 | 77% | +982% | -49% | +252% | +40% | +12% | +96% | 2 | 6,8% | 25,5 |
| 10 | 14 | 20/20 | volatilità | 1,64 | 76% | +1516% | -50% | +244% | +13% | +20% | +248% | 3 | 11,2% | 18,6 |
| 11 | 3 | 20/40 | uguali | 1,64 | 76% | +1473% | -44% | +344% | +29% | +44% | +91% | 1 | 14,6% | 24,3 |
| 12 | 3 | 20/20 | uguali | 1,58 | 73% | +2529% | -64% | +1181% | +0% | -1% | +106% | 4 | 23,1% | 18,2 |
| 13 | 14 | 30/50 | volatilità | 1,56 | 73% | +605% | -32% | +107% | +14% | +27% | +136% | 0 | 6,3% | 35,7 |
| 14 | 14 | 20/40 | uguali | 1,49 | 69% | +819% | -60% | +258% | +18% | +39% | +57% | 3 | 6,8% | 25,5 |
| 15 | 14 | 10/30 | volatilità | 1,48 | 69% | +1295% | -51% | +125% | +47% | +48% | +187% | 2 | 7,9% | 15,1 |
| 16 | 14 | 30/50 | uguali | 1,43 | 66% | +533% | -48% | +136% | +1% | +49% | +78% | 1 | 6,2% | 35,7 |
| 17 | 14 | 20/20 | uguali | 1,42 | 66% | +1128% | -54% | +236% | -6% | +52% | +156% | 5 | 11,1% | 18,6 |
| 18 | 7 | 20/20 | volatilità | 1,38 | 64% | +886% | -66% | +143% | +48% | +11% | +147% | 5 | 16,1% | 18,6 |
| 19 | 7 | 20/20 | uguali | 1,35 | 62% | +1081% | -62% | +238% | +38% | +49% | +70% | 5 | 15,7% | 18,6 |
| 20 | 30 | 30/50 | volatilità | 1,30 | 60% | +405% | -39% | +73% | +4% | +67% | +69% | 2 | 4,7% | 35,7 |
| 21 | 14 | 10/30 | uguali | 1,29 | 60% | +912% | -56% | +134% | +17% | +103% | +81% | 6 | 8,1% | 15,1 |
| 22 | 30 | 20/20 | volatilità | 1,21 | 56% | +601% | -50% | +116% | +30% | +70% | +46% | 3 | 9,4% | 18,6 |
| 23 | 7 | 10/30 | volatilità | 1,20 | 56% | +682% | -55% | +75% | +85% | -19% | +198% | 5 | 10,8% | 14,9 |
| 24 | 7 | 10/30 | uguali | 1,19 | 55% | +734% | -56% | +150% | +58% | -8% | +129% | 6 | 10,8% | 14,9 |
| 25 | 30 | 20/20 | uguali | 1,15 | 54% | +539% | -60% | +116% | +8% | +135% | +16% | 5 | 8,5% | 18,6 |
| 26 | 30 | 10/30 | volatilità | 1,15 | 53% | +592% | -53% | +136% | +19% | +51% | +62% | 5 | 6,4% | 15,2 |
| 27 | 3 | 10/30 | volatilità | 1,13 | 53% | +683% | -71% | +170% | +37% | -32% | +214% | 8 | 17,4% | 14,2 |
| 28 | 30 | 10/30 | uguali | 1,07 | 50% | +518% | -64% | +186% | -6% | +105% | +12% | 5 | 6,1% | 15,2 |
| 29 | 30 | 30/50 | uguali | 1,06 | 49% | +274% | -48% | +89% | -23% | +97% | +29% | 2 | 4,4% | 35,7 |
| 30 | 30 | 20/40 | volatilità | 1,02 | 47% | +298% | -48% | +72% | +15% | +39% | +45% | 2 | 5,9% | 25,7 |
| 31 | 3 | 10/30 | uguali | 1,01 | 47% | +566% | -76% | +198% | +20% | -10% | +108% | 8 | 17,2% | 14,2 |
| 32 | 30 | 20/40 | uguali | 0,75 | 35% | +159% | -59% | +92% | -37% | +76% | +22% | 4 | 5,6% | 25,7 |

#### Sharpe medio per voce (solo per descrivere la griglia)
| | finestra | banda | pesi |
|---|---|---|---|
| lunedì | 3: 0,99, 7: 1,61, 14: 1,32, 30: 0,91 | 10/30: 1,09, 20/20: 1,23, 20/40: 1,31, 30/50: 1,21 | volatilità: 1,29, uguali: 1,13 |
| ogni giorno | 3: 1,65, 7: 1,56, 14: 1,50, 30: 1,09 | 10/30: 1,19, 20/20: 1,45, 20/40: 1,51, 30/50: 1,64 | volatilità: 1,54, uguali: 1,36 |

#### G11 e G1 neutra contro G1 (serie già salvate)
| confronto | Sharpe | Sharpe di G1 | composto | composto di G1 |
|---|---|---|---|---|
| G11, 2021-2024, 300% con stop | 2,22 | 1,86 | +3034% | +1610% |
| G1 neutra, 2021-2024, 100%, settimane, senza stop, a mercato | 1,92 | 1,84 | +659% | +636% |
| G1 neutra, solo 2022-2024, 300% con stop, senza regole di uscita | 1,44 | 1,46 | +254% | +292% |

G11 ha lo Sharpe più alto di G1. G1 neutra è quasi uguale a G1: di poco sopra al 100% sui quattro anni, di poco sotto al 300% sul 2022-2024. Le regole non scrivono una soglia per questi confronti.

### Variante migliore e sua sensibilità alle varianti vicine
Nessuna variante si propone. Per descrizione (Sharpe, cambiando una voce sola):

| regola di partenza | finestra 3 / 7 / 14 / 30 | banda 20/20 / 20/40 / 10/30 / 30/50 | pesi volatilità / uguali |
|---|---|---|---|
| lunedi: 7, 20/40, volatilità | 1,37 / 2,15 / 1,31 / 0,91 | 1,18 / 2,15 / 1,66 / 1,75 | 2,15 / 1,75 |
| giorno: 7, 20/40, volatilità | 2,01 / 1,86 / 1,66 / 1,02 | 1,38 / 1,86 / 1,20 / 1,94 | 1,86 / 1,66 |
| giorno: 3, 30/50, volatilità | 2,16 / 1,94 / 1,56 / 1,30 | 1,89 / 2,01 / 1,13 / 2,16 | 2,16 / 1,80 |

Il lunedì la regola usata sta da sola in cima: ogni cambio di una voce toglie almeno il 18% dello Sharpe. Ogni giorno le regole vicine sono più ravvicinate.

### Anomalie e possibili errori di motore o dati
Nessun errore trovato. Da sapere:
* Le regole con finestra 3 e banda 10/30 il lunedì perdono sul composto, con discesa oltre il 90% e 13-15 stop.
* Gran parte del composto viene dal 2021 in molte regole (per esempio ogni giorno, finestra 3, banda 20/20).
* G1 neutra non ha una serie salvata al 300% che copra il 2021: il confronto richiesto dalle regole è fatto a un altro metro (punto 14 della verifica).
* I numeri sono del passato e al 300%: non sono una previsione.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Il controllo guarda solo finestra, banda e pesi fra le 32 regole: il segnale (il funding), le 100 monete, la leva, lo stop e la scelta fra lunedì e ogni giorno erano già fissati e non sono controllati qui. La griglia è stata scritta attorno alla regola usata, da chi conosceva già i risultati. Va detto così al proprietario?
2. Per G1 neutra basta il confronto con l'altro metro, o si vuole la serie al 300% con lo stop sul 2021-2024 (un calcolo in più, da scrivere prima nelle regole)?

## Letture delle regole scelte
I 14 punti di `verifica_duecentonovantaseiesima.md`, fissati prima del primo numero della griglia e non più toccati.
