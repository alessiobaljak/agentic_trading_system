# Prova 383 — il giudizio sul 2023-2024

Calcolo del 2 gennaio 2027, fatto una volta sola da un ricercatore che non ha cercato le ricette. Programma e ricette del salvataggio `3a4e3a8d`, non cambiati. Il 2025-2026 non è stato letto.

## 1. Riepilogo

| condizione dell'esame (tutto il 2021-2024) | A | B | C |
|---|---|---|---|
| netto positivo | sì | sì | sì |
| ogni anno in guadagno (media settimanale per 52: 2021; 2022; 2023; 2024) | sì: 16,2; 5,98; 2,65; 1,89 | sì: 9,23; 3,45; 1,47; 1,00 | **no**: 3,85; 2,88; 0,96; **-0,84** |
| t robusto da 3 | 5,97 | 5,53 | 4,30 |
| probabilità che non sia fortuna da 0,80 | 1,00 | 1,00 | 1,00 |
| **in più, 2023-2024 da solo** | | | |
| i due anni in guadagno | sì | sì | **no** (2024) |
| probabilità da 0,95 | 1,00 | 1,00 | **no**: 0,56 |
| (t robusto sul solo 2023-2024, non richiesto) | 3,67 | 3,33 | 0,15 |
| **esito** | **passa** | **passa** | **non passa** |

* A e B passano il loro esame e, secondo «Ricette congelate», vanno avanti ognuna da sola, con la sua revisione. Questo non dice che sono valide: lo dice il revisore.
* **A e B superano la discesa del 35% scritta nel terreno** (è lo stop dei conti): A scende del 55% (dal 1° giugno all'8 novembre 2024, supera il 35% il 17 luglio; 56% riletta al minuto), B del 36-37% (dal 31 maggio al 5 agosto 2024). Non è una condizione dell'esame, ma un conto con quello stop si sarebbe fermato.
* Il guadagno cala molto nel tempo. Somma dei giorni di A nei quattro anni: 1.423%, 571%, 260%, 176%. Di B: 855%, 333%, 145%, 96%.
* Le cifre composte sono solo aritmetica. Con il tetto dello 0,5% del volume la somma dei giorni 2023-2024 è 75% per A (senza tetto 436%) e 85% per B (241%).

## 2. La prova come è scritta
`TRECENTOTTANTATREESIMA.md`: esame in vigore su tutto il 2021-2024 e, sul 2023-2024 da solo, i due anni in guadagno e probabilità da 0,95. Conto da 1.000 USDT, accanto 10.000. Settimane del 2023-2024 da lunedì 2 gennaio 2023.

## 3. Controllo del programma prima di leggere il 2023-2024
Nessun errore che cambi i risultati: nessun segnale usa ore non ancora chiuse.
* Massimi e somme mobili: provati con un picco solo, guardano indietro. Premio, rendimenti, blocco di 4 ore dei giorni prima (almeno 24 ore indietro), dati del giorno (giorno prima), universo (30 giorni prima), scatti di prezzo e volume del tetto: solo passato.
* Modelli: ogni trimestre si impara solo da esiti finiti entro l'inizio del trimestre.
* Conto: il funding dell'ora t tocca alla posizione di prima, non a quella aperta in quell'ora; segno giusto sui due lati.
* Entrata: l'apertura dell'ora t viene dopo la chiusura dell'ora t-1, ma **di un istante**. Per questo contano i controlli «due minuti dopo» e «un'ora dopo».
* Piccole cose viste, che non spostano i risultati in modo sensibile: (1) una moneta senza più candele si chiude subito perché il programma sa che non tornerà, all'ultimo prezzo già usato per valutarla; (2) il funding dopo l'ultimo movimento di un contratto finito è tolto sapendo che è finito; (3) un giorno a volume zero è tolto per intero; (4) minimi e passi sono quelli di oggi.

**Confronto con la ricerca**: le 103 settimane fino a dicembre 2022 di A, B e C sono identiche (differenza zero), come le operazioni chiuse prima della fine (33.297, 17.809, 22.705). Nei giorni cambia solo il 31 dicembre 2022: la ricerca lì faceva pagare l'uscita di tutto (0,07% del valore delle posizioni), perché era il suo ultimo giorno.

## 4. Implementazione e versioni
* `trecentottantatreesima.py` (congelato, commit `3a4e3a8d`) lanciato con `tutto`, 2 processori. Nessuna moneta senza ore o senza funding.
* `trecentottantatreesima_giudizio.py` (nuovo, non salvato in git): importa il programma senza cambiarlo e rifà i controlli per anno e trimestre, con le previsioni già salvate.
* Versioni provate: tre, le ricette A, B, C. Tre righe aggiunte a `research/trials/trecentottantatreesima.csv` (`giudizio_A`, `giudizio_B`, `giudizio_C`).
* File in `risultati_trecentottantatreesima/`: `settimane_`, `giorni_`, `operazioni_` (A, B, C), `misure.json` (programma congelato, anche i conti nuovi per anno), `giudizio_controlli.json` e `.csv`.

**Come ho fatto i controlli**
* «Due minuti dopo»: apertura del minuto HH:02 dove ci sono i minuti, altrimenti apertura dell'ora; scarto di almeno uno scatto intero. Giorni-moneta coperti fra le 150: 2021 89,8%, 2022 73,1%, 2023 69,2%, 2024 68,5%. Nel resto il ritardo non è misurato.
* «Solo le 50 più scambiate»: stesse previsioni, si possono tenere solo le prime 50 (nessun modello riallenato).
* «Senza i cinque giorni migliori»: quei giorni valgono zero; per un periodo di più anni sono cinque in tutto il periodo, per un trimestre i cinque del suo anno.
* Discesa al minuto: i dieci giorni peggiori di 2021-2022 e di 2023-2024, con le chiusure dei minuti; dove mancano (circa un quarto delle monete-giorno) la fine dell'ora.

## 5. Risultati per ricetta e per anno
«Lordo» è prima di spese e funding. Spese e funding sono somme in percentuale del conto. «Costo per ordine» è commissione più scarto sul valore scambiato. Il funding positivo è incassato. Nelle righe di più anni il composto moltiplica anni interi: non ha senso pratico.

### Ricetta A

| periodo | composto (solo aritmetica) | somma dei giorni | somma con tetto 0,5% | composto con tetto | lordo | discesa a fine ora | discesa ai prezzi peggiori | Sharpe | mesi in guadagno | giorno peggiore | spese | funding | costo per ordine | ordini | correlazione con Bitcoin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 75.385.874% | 1.423% | 1.070% | 2.599.838% | 1.732% | 22% | 38% | 14,7 | 12/12 | -12% | 354% | 45% | 0,070% | 55003 | -0,01 |
| 2022 | 23.294% | 571% | 63% | 82% | 709% | 23% | 34% | 8,5 | 12/12 | -8,4% | 162% | 24% | 0,070% | 25896 | 0,21 |
| 2023 | 1.056% | 260% | 56% | 72% | 368% | 18% | 35% | 4,8 | 10/12 | -7,9% | 138% | 30% | 0,070% | 24002 | 0,08 |
| 2024 | 340% | 176% | 19% | 19% | 331% | 55% | 59% | 2,3 | 8/12 | -13% | 172% | 17% | 0,070% | 28631 | 0,04 |
| 2021-2024 | 896.221.822.953% | 2.431% | 1.209% | 9.745.583% | 3.141% | 55% | 59% | 7,7 | 42/48 | -13% | 826% | 116% | 0,070% | 133532 | 0,06 |
| 2023-2024 | 4.982% | 436% | 75% | 105% | 699% | 55% | 59% | 3,3 | 18/24 | -13% | 310% | 47% | 0,070% | 52633 | 0,06 |

| operazioni | quante | vinte | vincita media | perdita media | durata mediana / media (ore) | la peggiore | dalle comprate | dalle vendute |
|---|---|---|---|---|---|---|---|---|
| 2021 | 23503 | 53% | 0,43% | -0,36% | 4 / 9 | -5,7% | 943% | 472% |
| 2022 | 9794 | 57% | 0,48% | -0,51% | 10 / 21 | -4,9% | 83% | 490% |
| 2023 | 8990 | 52% | 0,42% | -0,40% | 10 / 24 | -6,7% | 250% | 7,9% |
| 2024 | 10768 | 53% | 0,47% | -0,48% | 8 / 20 | -7,8% | 153% | 35% |
| 2021-2024 | 53055 | 54% | 0,45% | -0,42% | 6 / 16 | -7,8% | 1.428% | 1.005% |
| 2023-2024 | 19758 | 52% | 0,45% | -0,44% | 9 / 22 | -7,8% | 402% | 43% |

Trimestri (somma dei giorni; fra parentesi composto):

| controllo | 2023T1 | 2023T2 | 2023T3 | 2023T4 | 2024T1 | 2024T2 | 2024T3 | 2024T4 |
|---|---|---|---|---|---|---|---|---|
| base | 98% (152%) | 96% (153%) | -5,8% (-7,5%) | 73% (95%) | 128% (231%) | 17% (12%) | -36% (-33%) | 68% (77%) |
| senza i cinque giorni migliori | 98% (152%) | 87% (134%) | -5,8% (-7,5%) | 33% (34%) | 87% (125%) | 17% (12%) | -36% (-33%) | 38% (34%) |
| due minuti dopo e uno scatto | 60% (73%) | 76% (109%) | -19% (-19%) | 57% (68%) | 117% (195%) | 8,9% (3,7%) | -51% (-42%) | 60% (63%) |
| scarto 0,10% | 55% (66%) | 57% (72%) | -36% (-32%) | 27% (24%) | 65% (77%) | -31% (-31%) | -80% (-57%) | 26% (17%) |
| un'ora dopo | 51% (57%) | 60% (79%) | -20% (-19%) | 38% (39%) | 94% (136%) | -7,6% (-12%) | -62% (-48%) | 26% (18%) |
| tetto 0,5% del volume | 22% (24%) | 11% (11%) | 3,4% (3,2%) | 20% (21%) | 6,3% (6,0%) | 1,8% (1,4%) | -6,0% (-6,0%) | 17% (18%) |
| solo le 50 più scambiate | 32% (34%) | 63% (85%) | 19% (19%) | 52% (62%) | 24% (23%) | -25% (-24%) | -23% (-22%) | 75% (103%) |
| conto da 10.000 | 98% (152%) | 96% (153%) | -5,8% (-7,5%) | 73% (95%) | 128% (231%) | 17% (12%) | -36% (-33%) | 68% (77%) |

Anni (somma dei giorni; composto; Sharpe; discesa a fine ora):

| controllo | 2021 | 2022 | 2023 | 2024 | 2021-2024 | 2023-2024 |
|---|---|---|---|---|---|---|
| base | 1.423%; 75.385.874%; 14,7; 22% | 571%; 23.294%; 8,5; 23% | 260%; 1.056%; 4,8; 18% | 176%; 340%; 2,3; 55% | 2.431%; 896.221.822.953%; 7,7; 55% | 436%; 4.982%; 3,3; 55% |
| senza i cinque giorni migliori | 1.318%; 29.246.364%; 14,9 | 503%; 12.178%; 8,2 | 212%; 631%; 4,2 | 105%; 126%; 1,5 | 2.325%; 344.352.101.170%; 7,6 | 365%; 2.515%; 3,0 |
| due minuti dopo e uno scatto | 1.357%; 39.550.390%; 13,8; 25% | 484%; 9.847%; 7,3; 22% | 175%; 393%; 3,2; 26% | 134%; 191%; 1,8; 62% | 2.151%; 56.443.830.131%; 6,8; 62% | 309%; 1.335%; 2,4; 62% |
| scarto 0,10% | 1.009%; 1.384.380%; 10,6; 27% | 384%; 3.608%; 5,9; 25% | 103%; 143%; 1,9; 42% | -20%; -38%; -0,3; 81% | 1.477%; 77.791.808%; 4,8; 81% | 83%; 52%; 0,6; 81% |
| un'ora dopo | 1.019%; 1.563.367%; 11,1; 28% | 359%; 2.847%; 5,8; 23% | 129%; 216%; 2,4; 28% | 50%; 28%; 0,7; 73% | 1.557%; 185.538.558%; 5,3; 73% | 180%; 303%; 1,4; 73% |
| tetto 0,5% del volume | 1.070%; 2.599.838%; 11,7; 15% | 63%; 82%; 2,6; 21% | 56%; 72%; 3,4; 10% | 19%; 19%; 1,1; 17% | 1.209%; 9.745.583%; 5,6; 21% | 75%; 105%; 2,2; 17% |
| solo le 50 più scambiate | 916%; 599.356%; 10,6; 22% | 234%; 834%; 5,3; 21% | 166%; 380%; 3,9; 18% | 51%; 48%; 1,0; 48% | 1.367%; 39.813.062%; 5,6; 48% | 218%; 611%; 2,3; 48% |
| conto da 10.000 | 1.423%; 75.691.792%; 14,7; 22% | 571%; 23.294%; 8,5; 23% | 260%; 1.056%; 4,8; 18% | 176%; 340%; 2,3; 55% | 2.431%; 899.858.683.490%; 7,7; 55% | 436%; 4.982%; 3,3; 55% |

Discesa al minuto nei dieci giorni peggiori: 2021-2022 23% (2022-05-11), 2023-2024 56% (2024-11-15); monete-giorno senza minuti 271/1153.

Stop 53; ordini saltati per i minimi 27 (conto da 10.000: 0); monete finite con la posizione aperta 14; settimane 2023-2024 in guadagno 67%; valore medio delle posizioni 2023-2024 2,81 volte il conto.

### Ricetta B

| periodo | composto (solo aritmetica) | somma dei giorni | somma con tetto 0,5% | composto con tetto | lordo | discesa a fine ora | discesa ai prezzi peggiori | Sharpe | mesi in guadagno | giorno peggiore | spese | funding | costo per ordine | ordini | correlazione con Bitcoin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 377.543% | 855% | 855% | 377.616% | 952% | 25% | 41% | 12,6 | 12/12 | -5,1% | 127% | 30% | 0,070% | 28296 | 0,06 |
| 2022 | 2.388% | 333% | 155% | 350% | 375% | 18% | 29% | 7,3 | 12/12 | -8,6% | 60% | 18% | 0,070% | 13702 | 0,21 |
| 2023 | 298% | 145% | 60% | 78% | 172% | 15% | 29% | 3,9 | 10/12 | -5,3% | 49% | 22% | 0,070% | 12386 | 0,12 |
| 2024 | 126% | 96% | 25% | 25% | 139% | 37% | 44% | 1,8 | 9/12 | -11% | 56% | 13% | 0,070% | 13564 | 0,02 |
| 2021-2024 | 84.594.678% | 1.429% | 1.095% | 3.767.265% | 1.638% | 37% | 44% | 6,5 | 43/48 | -11% | 292% | 83% | 0,070% | 67948 | 0,09 |
| 2023-2024 | 801% | 241% | 85% | 122% | 312% | 37% | 44% | 2,6 | 19/24 | -11% | 105% | 34% | 0,070% | 25950 | 0,06 |

| operazioni | quante | vinte | vincita media | perdita media | durata mediana / media (ore) | la peggiore | dalle comprate | dalle vendute |
|---|---|---|---|---|---|---|---|---|
| 2021 | 12448 | 55% | 0,44% | -0,38% | 12 / 21 | -5,8% | 663% | 199% |
| 2022 | 5361 | 58% | 0,47% | -0,49% | 24 / 48 | -5,4% | 14% | 320% |
| 2023 | 4599 | 52% | 0,42% | -0,39% | 24 / 58 | -7,3% | 183% | -46% |
| 2024 | 5236 | 52% | 0,49% | -0,49% | 24 / 51 | -5,2% | 99% | 11% |
| 2021-2024 | 27644 | 54% | 0,45% | -0,42% | 16 / 38 | -7,3% | 959% | 484% |
| 2023-2024 | 9835 | 52% | 0,46% | -0,44% | 24 / 54 | -7,3% | 281% | -35% |

Trimestri (somma dei giorni; fra parentesi composto):

| controllo | 2023T1 | 2023T2 | 2023T3 | 2023T4 | 2024T1 | 2024T2 | 2024T3 | 2024T4 |
|---|---|---|---|---|---|---|---|---|
| base | 37% (42%) | 72% (103%) | -4,3% (-5,0%) | 41% (46%) | 70% (93%) | -5,8% (-7,5%) | -6,0% (-7,4%) | 37% (37%) |
| senza i cinque giorni migliori | 29% (31%) | 61% (81%) | -4,3% (-5,0%) | 23% (24%) | 62% (77%) | -5,8% (-7,5%) | -6,0% (-7,4%) | -0,1% (-4,0%) |
| due minuti dopo e uno scatto | 22% (23%) | 65% (89%) | -9,3% (-9,7%) | 36% (40%) | 64% (82%) | -9,1% (-10%) | -9,0% (-10%) | 33% (32%) |
| scarto 0,10% | 22% (22%) | 60% (79%) | -15% (-15%) | 24% (23%) | 50% (58%) | -21% (-20%) | -20% (-19%) | 23% (19%) |
| un'ora dopo | 12% (11%) | 55% (71%) | -11% (-12%) | 25% (26%) | 50% (59%) | -16% (-17%) | -7,5% (-8,8%) | 31% (29%) |
| tetto 0,5% del volume | 23% (25%) | 11% (11%) | 2,2% (1,9%) | 24% (26%) | 9,6% (9,0%) | 0,1% (-0,3%) | -9,7% (-9,8%) | 25% (27%) |
| solo le 50 più scambiate | 0,1% (-1,1%) | 42% (50%) | 8,9% (8,6%) | 34% (37%) | 1,1% (-1,1%) | -12% (-12%) | -28% (-25%) | 67% (91%) |
| conto da 10.000 | 37% (42%) | 72% (103%) | -4,3% (-5,0%) | 41% (46%) | 70% (93%) | -5,8% (-7,5%) | -6,0% (-7,4%) | 37% (37%) |

Anni (somma dei giorni; composto; Sharpe; discesa a fine ora):

| controllo | 2021 | 2022 | 2023 | 2024 | 2021-2024 | 2023-2024 |
|---|---|---|---|---|---|---|
| base | 855%; 377.543%; 12,6; 25% | 333%; 2.388%; 7,3; 18% | 145%; 298%; 3,9; 15% | 96%; 126%; 1,8; 37% | 1.429%; 84.594.678%; 6,5; 37% | 241%; 801%; 2,6; 37% |
| senza i cinque giorni migliori | 776%; 181.077%; 12,8 | 286%; 1.490%; 6,9 | 109%; 180%; 3,2 | 50%; 46%; 1,0 | 1.350%; 40.472.142%; 6,5 | 192%; 465%; 2,2 |
| due minuti dopo e uno scatto | 825%; 279.947%; 12,0; 26% | 303%; 1.758%; 6,7; 19% | 115%; 193%; 3,0; 17% | 80%; 93%; 1,5; 39% | 1.323%; 29.360.288%; 6,0; 39% | 194%; 464%; 2,1; 39% |
| scarto 0,10% | 709%; 90.183%; 10,5; 27% | 262%; 1.132%; 5,8; 19% | 90%; 130%; 2,4; 19% | 33%; 21%; 0,6; 50% | 1.094%; 3.080.962%; 5,1; 50% | 123%; 177%; 1,3; 50% |
| un'ora dopo | 725%; 104.830%; 10,5; 30% | 228%; 783%; 5,1; 22% | 81%; 110%; 2,2; 19% | 58%; 56%; 1,1; 41% | 1.092%; 3.036.171%; 5,1; 41% | 139%; 228%; 1,5; 41% |
| tetto 0,5% del volume | 855%; 377.616%; 12,6; 20% | 155%; 350%; 5,2; 10% | 60%; 78%; 2,9; 11% | 25%; 25%; 1,0; 24% | 1.095%; 3.767.265%; 6,2; 24% | 85%; 122%; 1,9; 24% |
| solo le 50 più scambiate | 524%; 15.116%; 8,6; 17% | 148%; 319%; 4,9; 13% | 85%; 122%; 2,7; 24% | 29%; 24%; 0,7; 42% | 786%; 175.375%; 4,5; 42% | 114%; 175%; 1,6; 42% |
| conto da 10.000 | 858%; 387.251%; 12,5; 25% | 333%; 2.388%; 7,3; 18% | 145%; 298%; 3,9; 15% | 96%; 126%; 1,8; 37% | 1.432%; 86.768.987%; 6,5; 37% | 241%; 801%; 2,6; 37% |

Discesa al minuto nei dieci giorni peggiori: 2021-2022 25% (2021-12-04), 2023-2024 37% (2024-08-05); monete-giorno senza minuti 214/979.

Stop 110; ordini saltati per i minimi 10 (conto da 10.000: 0); monete finite con la posizione aperta 15; settimane 2023-2024 in guadagno 62%; valore medio delle posizioni 2023-2024 2,40 volte il conto.

### Ricetta C

| periodo | composto (solo aritmetica) | somma dei giorni | somma con tetto 0,5% | composto con tetto | lordo | discesa a fine ora | discesa ai prezzi peggiori | Sharpe | mesi in guadagno | giorno peggiore | spese | funding | costo per ordine | ordini | correlazione con Bitcoin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | 3.065% | 361% | 361% | 3.065% | 417% | 16% | 36% | 6,9 | 12/12 | -8,3% | 119% | 62% | 0,070% | 27754 | 0,09 |
| 2022 | 1.486% | 285% | 287% | 1.512% | 340% | 14% | 27% | 7,3 | 11/12 | -6,3% | 108% | 52% | 0,070% | 23615 | 0,05 |
| 2023 | 143% | 96% | 70% | 88% | 134% | 28% | 39% | 2,5 | 8/12 | -6,0% | 82% | 43% | 0,070% | 18850 | -0,06 |
| 2024 | -62% | -85% | -90% | -63% | -13% | 77% | 78% | -1,9 | 5/12 | -8,5% | 110% | 38% | 0,070% | 24238 | 0,10 |
| 2021-2024 | 46.596% | 656% | 627% | 35.132% | 879% | 78% | 79% | 3,7 | 36/48 | -8,5% | 419% | 196% | 0,070% | 94457 | 0,05 |
| 2023-2024 | -7,0% | 10% | -20% | -31% | 121% | 78% | 79% | 0,1 | 13/24 | -8,5% | 193% | 82% | 0,070% | 43088 | 0,03 |

| operazioni | quante | vinte | vincita media | perdita media | durata mediana / media (ore) | la peggiore | dalle comprate | dalle vendute |
|---|---|---|---|---|---|---|---|---|
| 2021 | 12223 | 54% | 0,40% | -0,40% | 16 / 28 | -5,7% | 465% | -81% |
| 2022 | 10482 | 54% | 0,35% | -0,35% | 20 / 33 | -6,8% | -38% | 324% |
| 2023 | 7730 | 51% | 0,34% | -0,34% | 24 / 46 | -6,2% | 176% | -85% |
| 2024 | 10579 | 52% | 0,33% | -0,37% | 20 / 33 | -6,0% | -12% | -68% |
| 2021-2024 | 41014 | 53% | 0,36% | -0,37% | 20 / 34 | -6,8% | 591% | 90% |
| 2023-2024 | 18309 | 52% | 0,33% | -0,36% | 20 / 39 | -6,2% | 164% | -153% |

Trimestri (somma dei giorni; fra parentesi composto):

| controllo | 2023T1 | 2023T2 | 2023T3 | 2023T4 | 2024T1 | 2024T2 | 2024T3 | 2024T4 |
|---|---|---|---|---|---|---|---|---|
| base | 57% (72%) | 36% (42%) | 3,5% (2,4%) | -1,1% (-3,5%) | -22% (-22%) | -39% (-34%) | -27% (-25%) | 2,1% (-0,4%) |
| senza i cinque giorni migliori | 37% (41%) | 36% (42%) | 3,5% (2,4%) | -14% (-15%) | -31% (-29%) | -39% (-34%) | -32% (-28%) | -22% (-21%) |
| due minuti dopo e uno scatto | 49% (59%) | 31% (34%) | 1,6% (0,4%) | -5,8% (-7,8%) | -26% (-26%) | -39% (-34%) | -29% (-27%) | 2,9% (0,2%) |
| scarto 0,10% | 32% (34%) | 13% (13%) | -16% (-16%) | -25% (-24%) | -53% (-43%) | -70% (-52%) | -59% (-46%) | -31% (-28%) |
| un'ora dopo | 32% (34%) | 21% (23%) | 4,7% (3,7%) | -11% (-13%) | -35% (-32%) | -45% (-38%) | -32% (-29%) | -13% (-14%) |
| tetto 0,5% del volume | 50% (61%) | 27% (30%) | 0,0% (-1,0%) | -7,0% (-8,9%) | -26% (-25%) | -39% (-34%) | -28% (-25%) | 2,1% (-0,4%) |
| solo le 50 più scambiate | 19% (18%) | 25% (27%) | -9,4% (-9,8%) | -1,0% (-3,5%) | -28% (-27%) | -15% (-15%) | -44% (-37%) | -6,3% (-8,7%) |
| conto da 10.000 | 57% (72%) | 36% (42%) | 3,5% (2,4%) | -1,1% (-3,5%) | -22% (-22%) | -39% (-34%) | -27% (-25%) | 2,1% (-0,4%) |

Anni (somma dei giorni; composto; Sharpe; discesa a fine ora):

| controllo | 2021 | 2022 | 2023 | 2024 | 2021-2024 | 2023-2024 |
|---|---|---|---|---|---|---|
| base | 361%; 3.065%; 6,9; 16% | 285%; 1.486%; 7,3; 14% | 96%; 143%; 2,5; 28% | -85%; -62%; -1,9; 77% | 656%; 46.596%; 3,7; 78% | 10%; -7,0%; 0,1; 78% |
| senza i cinque giorni migliori | 312%; 1.893%; 6,4 | 248%; 1.011%; 6,9 | 63%; 76%; 1,8 | -124%; -74%; -3,0 | 604%; 28.511%; 3,5 | -32%; -38%; -0,4 |
| due minuti dopo e uno scatto | 344%; 2.567%; 6,5; 17% | 261%; 1.146%; 6,7; 16% | 75%; 98%; 2,0; 30% | -91%; -64%; -2,0; 78% | 588%; 23.615%; 3,3; 80% | -16%; -29%; -0,2; 80% |
| scarto 0,10% | 230%; 767%; 4,4; 20% | 165%; 380%; 4,3; 23% | 4,2%; -2,8%; 0,1; 50% | -213%; -89%; -4,7; 91% | 186%; 330%; 1,0; 95% | -209%; -90%; -2,5; 95% |
| un'ora dopo | 322%; 2.056%; 6,1; 15% | 215%; 695%; 5,5; 17% | 46%; 49%; 1,3; 34% | -125%; -74%; -2,7; 83% | 459%; 6.461%; 2,6; 85% | -79%; -62%; -0,9; 85% |
| tetto 0,5% del volume | 361%; 3.065%; 6,9; 16% | 287%; 1.512%; 7,4; 14% | 70%; 88%; 1,9; 29% | -90%; -63%; -2,0; 77% | 627%; 35.132%; 3,5; 79% | -20%; -31%; -0,2; 79% |
| solo le 50 più scambiate | 147%; 281%; 2,9; 26% | 127%; 232%; 3,5; 17% | 33%; 31%; 0,9; 29% | -93%; -64%; -2,1; 71% | 214%; 488%; 1,3; 76% | -60%; -53%; -0,7; 76% |
| conto da 10.000 | 363%; 3.130%; 6,9; 15% | 285%; 1.481%; 7,3; 14% | 96%; 143%; 2,5; 28% | -85%; -62%; -1,9; 77% | 658%; 47.412%; 3,7; 78% | 10%; -7,0%; 0,1; 78% |

Discesa al minuto nei dieci giorni peggiori: 2021-2022 17% (2021-08-21), 2023-2024 78% (2024-11-15); monete-giorno senza minuti 273/1298.

Stop 109; ordini saltati per i minimi 27 (conto da 10.000: 0); monete finite con la posizione aperta 13; settimane 2023-2024 in guadagno 43%; valore medio delle posizioni 2023-2024 2,92 volte il conto.

### Esame ripetuto sui controlli (informa)

| controllo | ricetta | 2021-2024: t, probabilità, esito | 2023-2024: t, probabilità, anni |
|---|---|---|---|
| base | A | 5,97, 1,00, PROMETTENTE | 3,67, 1,00, 2023: 265%, 2024: 189% |
| base | B | 5,53, 1,00, PROMETTENTE | 3,33, 1,00, 2023: 147%, 2024: 100% |
| base | C | 4,30, 1,00, NON PROMETTENTE: anni non positivi 2024 | 0,15, 0,56, 2023: 96%, 2024: -84% |
| due minuti dopo e uno scatto | A | 5,33, 1,00, PROMETTENTE | 2,76, 1,00, 2023: 175%, 2024: 146% |
| due minuti dopo e uno scatto | B | 5,12, 1,00, PROMETTENTE | 2,75, 1,00, 2023: 116%, 2024: 84% |
| due minuti dopo e uno scatto | C | 3,92, 1,00, NON PROMETTENTE: anni non positivi 2024 | -0,19, 0,42, 2023: 75%, 2024: -90% |
| scarto 0,10% | A | 4,41, 1,00, NON PROMETTENTE: anni non positivi 2024 | 0,84, 0,80, 2023: 102%, 2024: -11% |
| scarto 0,10% | B | 4,65, 1,00, PROMETTENTE | 1,80, 0,97, 2023: 91%, 2024: 37% |
| scarto 0,10% | C | 1,35, 0,92, NON PROMETTENTE: anni non positivi 2024; t robusto 1.35 sotto 3 | -2,52, 0,01, 2023: 3,8%, 2024: -208% |
| un'ora dopo | A | 4,64, 1,00, PROMETTENTE | 1,81, 0,97, 2023: 127%, 2024: 60% |
| un'ora dopo | B | 4,61, 1,00, PROMETTENTE | 2,09, 0,99, 2023: 81%, 2024: 61% |
| un'ora dopo | C | 3,09, 1,00, NON PROMETTENTE: anni non positivi 2024 | -1,00, 0,17, 2023: 46%, 2024: -122% |
| tetto 0,5% del volume | A | 3,03, 1,00, PROMETTENTE | 2,93, 1,00, 2023: 56%, 2024: 19% |
| tetto 0,5% del volume | B | 4,12, 1,00, PROMETTENTE | 2,40, 0,99, 2023: 60%, 2024: 25% |
| tetto 0,5% del volume | C | 4,09, 1,00, NON PROMETTENTE: anni non positivi 2024 | -0,26, 0,40, 2023: 69%, 2024: -89% |
| solo le 50 più scambiate | A | 4,62, 1,00, PROMETTENTE | 2,71, 1,00, 2023: 167%, 2024: 61% |
| solo le 50 più scambiate | B | 4,24, 1,00, PROMETTENTE | 1,74, 0,97, 2023: 84%, 2024: 31% |
| solo le 50 più scambiate | C | 1,91, 0,98, NON PROMETTENTE: anni non positivi 2024; t robusto 1.91 sotto 3 | -0,98, 0,17, 2023: 34%, 2024: -99% |
| conto da 10.000 | A | 5,97, 1,00, PROMETTENTE | 3,67, 1,00, 2023: 265%, 2024: 189% |
| conto da 10.000 | B | 5,52, 1,00, PROMETTENTE | 3,33, 1,00, 2023: 147%, 2024: 100% |
| conto da 10.000 | C | 4,31, 1,00, NON PROMETTENTE: anni non positivi 2024 | 0,15, 0,56, 2023: 96%, 2024: -84% |

## 6. Sensibilità
Il confronto fra le tre versioni: A e B (stessi modelli) tengono, C (formula fissa) perde nel 2024. Nei controlli:
* **B** passa l'esame su tutto il 2021-2024 con ogni controllo, anche con scarto 0,10% (sul solo 2023-2024: t 1,80, probabilità 0,97).
* **A** non lo passa con scarto 0,10% (il 2024 va in perdita: -20% di somma). Negli altri controlli lo passa; sul solo 2023-2024 il t scende da 3,67 a 1,81 con un'ora dopo.
* **C** non lo passa in nessun controllo.

## 7. Anomalie e possibili errori
* **Il premio del perpetuo manca a una parte delle monete nuove.** I dati in casa coprono 254 monete. Fra le 150 dell'universo manca (meno di 20 ore nel giorno) per il 4,5% dei giorni-moneta nel 2021, 3,0% nel 2022, 1,9% nel 2023, 7,4% nel 2024, e **20% a dicembre 2024**. C salta quelle monete; A e B le usano con il dato mancante. Non è un errore del programma, ma nel 2024 le ricette hanno lavorato con meno dati di quanti ne avrebbero dal vivo.
* **La discesa del 2024** di A viene dal lato comprato (da giugno a novembre: comprate -61% del conto, vendute +2%); per B è lo stesso lato (-63%, vendute +25%).
* **C** scende del 77% fra settembre 2023 e novembre 2024, tutto dalle vendute (-172% contro +55% delle comprate).
* **Capienza**: con il tetto dello 0,5% A nel 2024 fa 19% (discesa 17%), B 25%.
* **Spese**: nel 2024 le spese di A (172% del conto) sono circa quanto il guadagno netto (176%).
* La liquidazione non è simulata; lo stop sulle vendite si riempie al suo prezzo anche in uno strappo; l'effetto degli ordini sul prezzo non c'è, salvo lo scarto.
* **Blocco sulle prove indipendenti**: ha fermato due miei comandi. Il primo cercava la sezione 8 del documento dell'esame; non l'ho letta in altro modo. Il secondo componeva questo rapporto, faceva pulizia e lanciava i test; non so quale parte l'abbia fermato. Ho scritto il rapporto senza leggere niente di altre prove.

## 8. Versioni non previste che proporrei (non eseguite)
Premio del perpetuo scaricato per tutte le monete; un freno sulla discesa o una leva più bassa per restare sotto il 35% (sarebbe una versione nuova, scelta dopo aver visto il 2024: si potrebbe giudicare solo su dati non ancora letti).

## 9. Domande aperte
1. A e B passano l'esame ma scendono oltre il 35% del terreno (55% e 37%). Vanno avanti lo stesso, come dice «Ricette congelate», o il limite di discesa le ferma? E con quale leva si aprirebbe il 2025-2026, visto che le ricette non si cambiano?
2. Prima di aprire il 2025-2026 va deciso che cosa fare del premio che manca: nel 2025-2026 le monete nuove sono molte di più. Scaricarlo può cambiare anche il 2021-2024, e il controllo «stesse operazioni» non tornerebbe.

## 10. Letture delle regole che ho scelto
* «Ogni anno in guadagno» è quello dell'esame in vigore (media delle settimane). A e B sono positive anche sul conto composto di ogni anno.
* «Solo le 50 più scambiate», «senza i cinque giorni migliori» e «due minuti dopo»: come scritto in parte 4.
* L'esame è quello calcolato dal programma `asticella.py`, con le soglie scritte nel metodo e nelle regole.

## Fatti per la scheda
* Il premio del perpetuo in casa copre 254 monete: fra le 150 più scambiate manca per l'1,9% dei giorni-moneta nel 2023, il 7,4% nel 2024 e il 20% a dicembre 2024.
* Le candele a 1 minuto in casa coprono, dei giorni-moneta delle 150 più scambiate, il 90% nel 2021, il 73% nel 2022, il 69% nel 2023 e nel 2024.
