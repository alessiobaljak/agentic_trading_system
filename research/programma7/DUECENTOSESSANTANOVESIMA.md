# Prova 269 (FB5): F5 su Bybit, con le monete e il funding di Bybit

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026: «potremmo fare trading anche su bybit nessuno ci obbliga a stare solo su binance». La strategia che rende di più
è F5 (prova 24): ogni lunedì compra le monete dove chi tiene la posizione corta paga il funding più alto e vende quelle dove lo paga chi tiene la lunga.
Il motivo per cui guadagna (la folla con la leva paga gli altri) non è di Binance: se è vero, **F5 deve funzionare anche su Bybit**, con le sue monete e il
suo funding. Se funziona: (1) è la conferma di F5 su dati indipendenti, (2) un secondo conto con F5 su Bybit, poco legato a quello su Binance, divide il
rischio di una borsa sola.

## Le regole (fisse: quelle di F5, `research/programma6/VENTIQUATTRESIMA.md`, con Bybit al posto di Binance)
* Universo di ogni lunedì: i 100 perpetui in USDT di Bybit con il controvalore scambiato più alto nei 30 giorni prima (candele di un giorno di Bybit,
  colonna `controvalore`), con almeno 30 giorni di storia; fuori i contratti che non sono monete (nomi come in `seconda.ESCLUSI`, e quelli con un nome di
  azione, indice o materia prima).
* Segnale, lati, banda (entrata al 20%, uscita al 40%), pesi e ribilancio del lunedì: **come F5**, con il funding di Bybit sommato per giorno UTC.
* Esposizione **200%** (come F5 nella prova 24) e anche **300%** (come oggi); senza stop del conto (come la prova 24), e lo stop del conto vero solo da
  mostrare. Prezzi: chiusure giornaliere di Bybit; costi di Bybit (0,055% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre;
  le variazioni del lunedì a mercato, come la prova 24); funding vero di Bybit.
* Due varianti: **A** 200%, **B** 300%.

## Quando passa
L'esame in vigore (`research/programma6/asticella.py`, `esame`) con ogni anno positivo, sul 2022-2024 (il 2021 su Bybit ha poche monete: si calcola e
si scrive, ma si giudica dal 3 gennaio 2022 se nel 2021 l'universo ha meno di 60 monete in più della metà dei lunedì). Si scrivono anche: F5 su Binance
sugli stessi lunedì, la correlazione settimana per settimana fra le due, e la miscela metà e metà (un conto per borsa).

## Dati, periodo
`ops/results/bybit/`: **solo i file degli anni 2020-2024** (il 2025 e il 2026 sono il periodo chiuso, `research/VAULT.md`); la riga di funding di LDOUSDT del
1970 si scarta. F5 su Binance di confronto: `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (mai `risultati_ventiquattresima`, voce P44).

## Cosa si consegna
`research/programma7/duecentosessantanovesima.py`, `RISULTATI_DUECENTOSESSANTANOVESIMA.md`, `risultati_duecentosessantanovesima/` con `settimane_A.csv.gz`
e `settimane_B.csv.gz` (colonna `netto`), registro delle varianti. A schermo al massimo 20 righe.

## Conto delle prove
Famiglia di F5 (stessa regola su un'altra borsa: una conferma, 2 serie).

## Correzione dopo il primo calcolo (19 dicembre 2026, sessione principale)
Il ricercatore ha trovato due differenze fra queste regole e F5 vera: la storia minima (qui scritto «30 giorni», in F5 sono **200**, `terza.STORIA_MIN`)
e il volume minimo di 2 milioni di F5 (non scritto qui; il ricercatore l'ha tenuto); in più nell'universo di Bybit c'è USDCUSDT, una moneta stabile. Lo
sbaglio è della sessione principale, che ha descritto F5 male. A e B restano come sono state calcolate (no). Si aggiungono, scritte **dopo** aver visto A e
B e quindi contate nel conto delle prove: **C** = F5 vera su Bybit (storia minima 200 giorni, volume minimo di 2 milioni, fuori le monete stabili) al
200%; **D** = lo stesso al 300%. Stesso esame, stessi confronti.
