# Prova 242 (AM): anticipare le grandi mosse delle monete

Regole della sessione principale del 17 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (17 dicembre 2026, sulle schermate di CoinMarketCap): «tu stai pensando a comprare o vendere dopo che l'evento è accaduto,
io voglio che tu capisca prima perché quelle crypto si sono mosse così, anticipando, e facendo un ordine per quelle crypto a salire o
scendere». Quindi non si segue la mossa (prova 241): si cerca **quello che si vedeva prima** delle mosse grandi, e si compra o si vende
**prima** che avvengano.

## Due parti
1. **Perché si sono mosse (lo studio)**: su tutte le settimane del 2022-2024, le monete che nei 7 giorni dopo hanno fatto almeno 15 punti
   più del Bitcoin («grande salita») o almeno 15 punti meno («grande discesa»); per ogni segnale qui sotto, quanto era più frequente prima
   di una grande mossa che prima di una settimana normale (rapporto fra le frequenze, con l'intervallo di confidenza), e lo stesso a 1 giorno
   (soglie ±8 punti). Si scrive quali segnali vengono prima delle grandi mosse e quali no.
2. **L'algoritmo**: un modello che ogni settimana (e ogni giorno) dà a ogni moneta la probabilità di una grande salita e di una grande
   discesa, e l'ordine si fa prima.

## Dati e universo
Pannello della ricerca fino al 31 dicembre 2024 (`research/src/vault.py`, `pannello_sviluppo`), le **200 monete per volume** del giorno
(le grandi mosse stanno spesso fra le più piccole). I file `metrics` di data.binance.vision già scaricati per la prova 185
(`research/data/p7oi/`), che oltre all'interesse aperto hanno **tre colonne mai usate**: il rapporto fra comprati e venduti dei trader
grandi (`sum_toptrader_long_short_ratio`), il rapporto fra i conti comprati e venduti (`count_long_short_ratio`) e il rapporto fra
acquisti e vendite aggressive (`sum_taker_long_short_vol_ratio`); si scaricano per le monete che mancano, solo fino al 2024. Storia utile dal
dicembre 2021: **lo studio e l'algoritmo partono dal 3 gennaio 2022**.

## I segnali (tutti con i soli dati chiusi prima della decisione, alle 00:00 UTC)
* **prezzo**: rendimento meno il Bitcoin a 1, 7 e 28 giorni; distanza dal massimo e dal minimo dei 30 giorni; volatilità a 7 e a 30 giorni
  e il loro rapporto;
* **volume**: volume del giorno e dei 7 giorni rispetto alla media dei 30 (le impennate); rango del volume in dollari;
* **funding**: livello del giorno e dei 7 giorni, cambio in 7 giorni, rango;
* **interesse aperto e chi compra**: cambio dell'interesse aperto a 1 e 7 giorni, interesse aperto sul volume; i tre rapporti nuovi qui
  sopra, livello dei 7 giorni e cambio rispetto ai 30 giorni prima;
* **eventi**: annunci di Binance già nel repo (`research/programma6/annunci.py`, `scarico_annunci.json`: quotazione a pronti, rimozione,
  nuovo perpetuo) nei 7 giorni prima e quelli già annunciati per i 7 giorni dopo; giorni dalla quotazione del perpetuo; uno sblocco di
  gettoni annunciato nei 7 giorni dopo, se i dati della prova 74 lo permettono (se no, si scrive e si lascia fuori);
* **mercato**: rendimento del Bitcoin a 7 giorni e sua volatilità.
Le notizie lette ogni mattina esistono solo dal 30 ottobre 2026: non entrano qui (si misurano già in avanti, i «fatti gravi» e la voce 14).

## L'algoritmo (fisso)
`sklearn.ensemble.HistGradientBoostingClassifier` (profondità 3, 300 alberi, passo 0,05, `random_state=242`), tre classi (grande salita,
normale, grande discesa); stimato di nuovo ogni primo lunedì del mese su tutte le settimane prima (si comincia quando ci sono almeno 52
settimane di storia: la prova vera dal gennaio 2023 al dicembre 2024).
* **A, a settimana**: ogni lunedì long le 5 monete con la probabilità di grande salita più alta e short le 5 con la probabilità di grande
  discesa più alta (una moneta in tutte e due le liste si salta), pesi uguali, ogni lato al 100% (200%), tenute 7 giorni; ordini a limite e
  costi come F5.
* **B, ogni giorno**: lo stesso con il bersaglio a 1 giorno (soglie ±8 punti), tenute 1 giorno, costi come G1.
* **C, a settimana, solo acquisto**: le 5 di A con la probabilità di grande salita più alta, 100%, il resto in contanti.

## Cosa si misura e come si giudica (sul 2023-2024)
* **Quanto indovina**: delle 5 monete scelte ogni settimana, quante hanno fatto davvero la grande mossa prevista, contro la frequenza di base;
  e quali segnali pesano di più nel modello (questo risponde al «perché»).
* Composto, Sharpe, discesa, ogni anno, spese, contro F5 e G1 sugli stessi giorni; correlazione con F5 e G1.
* **Promettente** se, per almeno una variante: (1) indovina le grandi mosse almeno il doppio della frequenza di base; (2) l'esame in vigore
  (`asticella.esame`, famiglia nuova, +3) è PROMETTENTE, oppure la regola delle compagne (15 dicembre) accanto a F5 all'80/20; (3)
  **contro il caso**: 200 giri con le probabilità del modello mescolate fra le monete dentro lo stesso lunedì (semi 242+i), la variante sopra
  il 95° percentile.

## Il periodo chiuso
Dal 1° gennaio 2025 resta chiuso; si apre una volta sola, con lo stesso codice, solo per una variante promettente dopo la revisione
(`research/VAULT.md`).

## Cosa si consegna
`research/programma7/duecentoquarantaduesima.py`, `RISULTATI_DUECENTOQUARANTADUESIMA.md` (con la tabella dello studio: segnale per segnale,
quanto viene prima delle grandi mosse), `risultati_duecentoquarantaduesima/` con `settimane_A/B/C.csv.gz`. A schermo al massimo 20 righe.

## Conto delle prove
Tre varianti, una famiglia nuova: «anticipare le grandi mosse».
