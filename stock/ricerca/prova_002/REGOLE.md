# Prova 2: il giro del mese su SPY (regole scritte prima del calcolo, 12 dicembre 2026)

## L'idea e il perché
Dal 1926 al 2005 tutto il guadagno delle azioni americane è arrivato nei 4 giorni intorno al cambio del mese: l'ultimo giorno di borsa del
mese e i primi tre del mese dopo (McConnell e Xu 2008, *Financial Analysts Journal*). Perché: stipendi e versamenti nei fondi a inizio
mese, ribilanciamenti. Solo 24 ordini l'anno: i costi pesano poco (la lezione della prova 1).

## I dati
Come la prova 1 (`ricerca/prova_001/`, stesso scaricatore, stessi controlli): SPY giornaliero aggiustato per dividendi, Yahoo, dal
29 gennaio 1993 al **31 dicembre 2024** (`stock/VAULT.md`, `taglia()` e `controlla_serie()`).

## Il calcolo
* Giorni di borsa reali della serie (le feste sono quelle della serie). Per ogni mese: il giorno T = ultimo giorno di borsa del mese.
* Entrata all'asta di chiusura del giorno T−1 (cioè si è comprati durante il giorno T), uscita all'asta di chiusura del terzo giorno di
  borsa del mese dopo. Guadagno = chiusura aggiustata(uscita) / chiusura aggiustata(T−1) − 1. Fuori da quei giorni: contanti a zero.
* Costi per giro: 0,01% all'entrata + 0,01% all'uscita + tassa SEC sulla vendita 0,00206% = **0,02206%** per giro (come la prova 1).
* Senza leva, capitale intero.

## Le varianti (tutte e sole queste; famiglia «giro del mese», una famiglia)
1. Entrata alla chiusura di T−1, uscita alla chiusura del 3° giorno del mese dopo (4 giorni a mercato).
2. Entrata alla chiusura di T−1, uscita alla chiusura del 1° giorno del mese dopo (2 giorni).
3. Entrata alla chiusura di T−4, uscita alla chiusura del 3° giorno del mese dopo (7 giorni).

## L'esame
Come la prova 1 e con le stesse scelte di `ricerca/prova_001/VERIFICA.md` (giorni di borsa, 252 l'anno, t robusto con 20 ritardi,
probabilità contro zero con una famiglia): probabilità che non sia fortuna almeno 0,80; ogni anno solare positivo; t robusto almeno 3;
con i costi. Accanto: lo SPY comprato e tenuto sugli stessi anni (rendimento, Sharpe, discesa più grande) e la probabilità di batterlo per
Sharpe. Anche gli anni 2020-2024 a parte, il guadagno medio per giro, i giri in guadagno sul totale. Per un'idea fuori mercato l'80% del
tempo si scrive anche lo Sharpe sui soli giorni a mercato, solo per capire.

## Il periodo chiuso (scritto prima)
Regola di base di `stock/VAULT.md`.
