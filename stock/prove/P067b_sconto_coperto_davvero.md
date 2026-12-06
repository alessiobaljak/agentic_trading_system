# Prova 67b — lo sconto dei fondi chiusi, con la copertura che toglie davvero il mercato: SPY e PCEF venduti nelle quote stimate sul passato

Regole scritte il 6 dicembre 2026 **dopo aver visto il risultato della prova 67 e prima di qualsiasi calcolo di questa variante**,
committate prima del programma. È una **variante nata dal risultato** (come la prova 21 per la 20): lo si scrive qui, conta come **2
prove** in più (la strategia da sola e la miscela con lei: 163 nel conto) e, se passa, decide il periodo chiuso, che la famiglia «prezzo
contro valore netto dei fondi chiusi» non ha mai usato. Valgono le regole di `METODO.md`.

## Perché

La prova 67 (`P067_risultati.md`) ha mostrato un segnale forte: divisi ogni mese i fondi ammessi in cinque gruppi per lo z dello sconto,
il gruppo più a sconto batte il più a premio di +1,07% al mese (t 4,95), in modo ordinato dal primo al quinto gruppo; la strategia ha
guadagnato ogni anno. È stata bocciata per la miscela **solo per la correlazione** (0,40 contro la soglia 0,3), perché la copertura non ha
fatto quello che le regole della 67 promettevano («così si tolgono il mercato e l'allargamento degli sconti di tutti»): la correlazione con
lo SPY è rimasta 0,50. I fondi comprati si muovono con le azioni più di PCEF (molti fondi di azioni e di opzioni), quindi metà conto in PCEF
venduto non basta a togliere il mercato.

La variante copre il lato comprato con **due** vendite, nelle quote che il passato dice: SPY per il mercato delle azioni e PCEF per gli
sconti di tutti i fondi chiusi. È la copertura che la prova 67 voleva, fatta con una regressione invece che a occhio.

**Sospetti scritti prima.**
* Nasce dopo aver visto che la 67 falliva per la correlazione: è il rischio classico di «aggiustare finché passa». Per questo conta come
  prove nuove, nessun numero è scelto guardando i dati della 67, e se passa la decide il periodo chiuso.
* Lo SPY e PCEF si muovono insieme (correlazione 0,77 nel 2016-2024, dal revisore dell'idea): i due coefficienti della regressione
  possono essere instabili da un mese all'altro.
* Togliere il mercato toglie anche una parte del guadagno: il lato comprato contro lo SPY rendeva −0,3% l'anno, contro PCEF +7,6%.
* Lo Sharpe corretto da sola resta quasi irraggiungibile: la strada è la miscela.

## La regola (uguale alla prova 67 tranne la copertura)

* **Universo, sconto, z, filtri, scelta dei 20 fondi, pesi del lato comprato, tenuta nel 40%, date delle decisioni, costi dei fondi**:
  identici alla prova 67 con le sue ambiguità chiuse (`P067_sconto_dei_fondi_chiusi.md` e la costante AMBIGUITA di `p067.py`), stesse
  funzioni e stessi dati (salvati fuori dal repository dal primo lancio della 67).
* **La copertura**: a ogni decisione T, con i dati fino a T−1, la regressione (minimi quadrati, con l'intercetta) del rendimento di ogni
  giorno del paniere dei 20 fondi scelti (la media a pesi uguali dei rendimenti rettificati dei fondi che hanno il rendimento quel giorno)
  sui rendimenti dello SPY e di PCEF dello stesso giorno, nelle **252 sedute che finiscono a T−1** (servono almeno 200 giorni con tutti e
  tre). Coefficienti b_SPY e b_PCEF. Alla chiusura di T si vende allo scoperto lo SPY per **b_SPY × il lato comprato** e PCEF per **b_PCEF
  × il lato comprato** (il lato comprato è il 50% del conto). Un coefficiente sotto zero vale zero (le coperture si vendono soltanto). Se la
  regressione non si può fare: b_SPY = 0 e b_PCEF = 1 (la copertura della prova 67). Fra due decisioni le vendite seguono i prezzi
  rettificati; a ogni decisione si torna alle quote nuove.
* **I contanti**, compresi quelli delle vendite, al tasso dei buoni del Tesoro, come la prova 67.
* **Periodo**: lo stesso della prova 67 (decisioni dal 29 gennaio 2016, rendimenti dal 1° febbraio 2016 al 31 dicembre 2024).

## I costi (fissati prima)

I fondi e PCEF come la prova 67 (lo scarto misurato, 2 punti base di slittamento, Interactive Brokers «fisso», il prestito di PCEF all'1%
l'anno). **Lo SPY**: metà scarto di 1 punto base e slittamento di 2 punti base per lato, Interactive Brokers «fisso», prestito 0,5% l'anno
(come l'IWM venduto nella prova 63). Versione con tutti i costi raddoppiati.

## L'esame (uguale alla prova 67)

**Da sola** e **per entrare nella miscela**: le stesse condizioni della prova 67 (Sharpe oltre i contanti più alto dello SPY, Sharpe
corretto ≥ 0,80 con tutte le serie del conto, costi doppi sopra zero, 60% dei trimestri; per la miscela: costi doppi sopra zero,
correlazione con la miscela della prova 25 sotto 0,3, miscela nuova più alta della miscela e dello SPY, t della parte almeno 1,3 anche senza
marzo 2020, 80% dei 2000 campionamenti a blocchi di 20 giorni).

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; b_SPY e b_PCEF di ogni anno (media, minimo, massimo) e
quante volte un coefficiente è stato messo a zero o la regressione non si è potuta fare; la correlazione con lo SPY e con la miscela, contro
quelle della prova 67; l'anno per anno, il 2020 e il 2022 a parte; i costi pagati.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta, con la regola
della 67b: è la prima apertura della famiglia.

## Ambiguità chiuse il 6 dicembre 2026, prima del calcolo (dalla revisione del programma)

* Un coefficiente sotto zero vale zero **senza rifare** la regressione con l'altro da solo; **nessun tetto**: b_SPY + b_PCEF può superare 1.
* La regressione «non si può fare» anche con meno di tre colonne indipendenti o con coefficienti non finiti: allora b_SPY = 0 e b_PCEF = 1.
* Il paniere di un giorno è la media dei fondi scelti a T che hanno il rendimento quel giorno (riga del giorno e della seduta prima),
  senza allungare un rendimento sopra un giorno senza riga.
* Le vendite si misurano sul lato comprato pari al 50% del conto alla chiusura di T, prima dei costi.
* «Metà scarto di 1 punto base» dello SPY vale 1 punto base per lato (come la prova 63); con i costi doppi il prestito dello SPY è all'1% e
  quello di PCEF al 2%.
* Il 31 dicembre 2024 si chiude tutto pagando i costi d'uscita (come la prova 67).
* **Stessi dati della 67**: il programma ricalcola la prova 67 e si ferma se non è identica alla serie salvata
  `P067_sconto_fondi_chiusi` (i dati non sarebbero quelli della 67).
