# Prova 271 (PR): prevedere il resto della giornata di G1 per chiudere prima del calo

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026, con il grafico dei giorni di G1 nel paper (oggi +3,9% durante la giornata, il più alto dall'inizio): «tu per G1 sai
giorno per giorno dal 2021 quale è stato il picco raggiunto ma non contabilizzato? sei riuscito a prevedere ogni giorno anche del passato quale è stata
l'oscillazione massima durante la giornata prima della chiusura per effettivamente capire se e come chiudere prima per non perdere profitto?». Le prove
257 e 258 hanno misurato ogni giorno il massimo e la chiusura (G1 sul 2021-2024: massimo medio del giorno +1,30% alle chiusure orarie, chiusura media
+0,15%, cioè 1,15 punti al giorno fra il massimo e la chiusura) e hanno provato soglie fisse sul guadagno; **non hanno mai provato a prevedere** il resto
della giornata con quello che si sa a quell'ora. Questa prova lo fa con due modelli che imparano dal passato e si provano sull'anno dopo.

## Il motore e la giornata
G1 al 300% nel motore orario della prova 257 con **tutti** i punti della sua sezione «Chiuso prima del calcolo» (1-15), giorni dal 4 gennaio 2021 al 29
dicembre 2024. Il valore del conto ora per ora dentro la giornata (pesi fissi dalle 00:00) è quello del motore.

## Cosa si prevede e con che cosa (fisso)
Per ogni giorno e ogni ora chiusa h da 0 a 22, il **resto della giornata**: rendimento del conto dalla chiusura dell'ora h alle 00:00 del giorno dopo.
Le informazioni, tutte note alla chiusura dell'ora h: (1) guadagno del giorno fino a h; (2) il massimo del giorno fino a h; (3) la distanza dal massimo;
(4) l'ora h; (5) il rendimento del conto nell'ultima ora e nelle ultime 3 ore; (6) il rendimento di Bitcoin dalle 00:00 e nelle ultime 3 ore; (7) la
volatilità dei rendimenti orari del conto dalle 00:00; (8) il rendimento del conto del giorno prima; (9) il giorno della settimana; (10) le ore dall'ultimo
regolamento del funding (00, 08, 16 UTC); (11) la quota delle monete del conto che salgono dalle 00:00 (nel verso della posizione).

## I modelli e la prova in avanti (fissi)
* **A**: regressione lineare con penalità (ridge, alpha 1, informazioni standardizzate sugli anni di allenamento);
* **B**: alberi a gradiente (`HistGradientBoostingRegressor` di scikit-learn, profondità 3, 200 alberi, passo 0,05, seme 271).
Per ogni anno Y fra 2022, 2023 e 2024 il modello impara sulle ore dei giorni dal 4 gennaio 2021 al 31 dicembre di Y−1 e prevede le ore di Y.
**La regola**: alla prima ora chiusa h (0-22) in cui il resto della giornata previsto è sotto **−K**, si chiude tutto a mercato e si resta fermi fino alle
00:00, come nelle prove 257 e 258 (stessi costi, stessa riapertura); K = **0,30%** (circa le spese di una chiusura e di una riapertura al 300%) o **0,60%**.
Quattro varianti: A e B per i due K.

## Cosa si misura prima della regola (dice se il resto della giornata si può prevedere)
Sulle ore dell'anno dopo, per A e B: la correlazione per rango fra il previsto e il vero (con il t sui giorni), e il rendimento medio del resto della
giornata nel quinto delle ore con la previsione più bassa e in quello più alto. Accanto: il tetto impossibile della 257 (chiudere al massimo).

## Quando passa (sulle serie in avanti 2022-2024, contro G1 senza regola nello stesso motore)
1. Sharpe dei giorni almeno 0,10 sopra e guadagno composto più alto; 2. discesa non più profonda; 3. nessun anno negativo; 4. l'esame in vigore
(`research/programma6/asticella.py`, `esame`) con le 4 serie, nella famiglia della prova 257 («chiudere il conto dentro la giornata»).

## Il periodo chiuso
Solo lo sviluppo (`research/VAULT.md`). Una regola che passa va dal revisore; poi il periodo chiuso si apre una volta sola.

## Cosa si consegna
`research/programma7/duecentosettantunesima.py`, `RISULTATI_DUECENTOSETTANTUNESIMA.md`, `risultati_duecentosettantunesima/` con
`giorni_avanti_<variante>.csv.gz` (colonne `rendimento` e `capitale_fine_giorno`), la tabella della previsione per anno, registro delle varianti. A schermo
al massimo 20 righe.
