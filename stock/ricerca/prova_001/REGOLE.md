# Prova 1: la notte su SPY e QQQ (regole scritte prima del calcolo, 11 dicembre 2026)

## L'idea e il perché
Comprati all'asta di chiusura (16:00 di New York), venduti all'asta d'apertura del giorno di borsa dopo (09:30). Gli studi dicono che dal
1993 quasi tutto il guadagno dell'indice americano è arrivato di notte (Cooper, Cliff e Gulen 2008; Lou, Polk e Skouras 2019). Se regge
dopo i costi, è una strategia di ogni giorno: lo scopo dell'area.

## I dati
* Prezzi giornalieri di apertura e chiusura di SPY (dal 1° febbraio 1993) e QQQ (dal 10 marzo 1999), aggiustati per dividendi e
  frazionamenti: apertura aggiustata = apertura × (chiusura aggiustata / chiusura). Fonte: Alpaca dal 2016 quando ci sono le chiavi;
  prima del 2016, e finché non ci sono, i prezzi giornalieri pubblici di Yahoo. Se le due fonti si sovrappongono, si scrive di quanto
  differiscono sui giorni comuni.
* **Solo fino al 31 dicembre 2024** (`stock/VAULT.md`). Il file dei dati scaricati si taglia a quella data prima di ogni calcolo.
* Controlli prima del calcolo: giorni mancanti rispetto al calendario di borsa, aperture uguali a zero o assenti, salti oltre il 15% in
  una notte (si guardano a mano e si scrivono, non si tolgono).

## Il calcolo
* Guadagno della notte del giorno t = apertura aggiustata(t) / chiusura aggiustata(t-1) − 1.
* Guadagno del giorno (per confronto) = chiusura aggiustata(t) / apertura aggiustata(t) − 1.
* Costi per ogni notte: 0,01% all'entrata e 0,01% all'uscita (ipotesi prudente sull'asta), più la tassa SEC sulle vendite (20,60 $ per
  milione = 0,00206%), in tutto **0,02206%** per notte. Si stampa anche il risultato senza costi, solo per capire; si giudica con i costi.
* Capitale sempre investito per intero, senza leva, nessun reinvestimento diverso dal valore del giorno.

## Le varianti (tutte e sole queste; famiglia «notte», una famiglia)
1. SPY, ogni notte.
2. QQQ, ogni notte.
3. Metà SPY e metà QQQ, ogni notte (dal 10 marzo 1999).

## L'esame (uguale per ogni area)
* Probabilità che non sia fortuna (Sharpe corretto, contando le famiglie) almeno **0,80**; ogni anno solare positivo; t robusto almeno 3;
  con i costi sopra. Strumento: lo stesso metodo di `research/programma6/asticella.py`, sui giorni di borsa.
* Confronto con lo SPY comprato e tenuto sugli stessi giorni: si scrivono rendimento, Sharpe e discesa più grande di entrambi. La variante
  passa se, oltre all'esame, ha uno Sharpe più alto dello SPY comprato e tenuto (meno tempo a mercato: si confronta il guadagno per
  rischio, non il guadagno totale).
* Si scrivono anche: giorni in guadagno sul totale, guadagno medio per notte, i 5 anni peggiori, gli ultimi 5 anni a parte (2020-2024)
  per vedere se l'effetto si sta spegnendo.

## Il periodo chiuso (scritto prima)
Se una variante passa esame e revisione: nel 2025-2026 deve avere rendimento netto positivo, Sharpe almeno metà di quello di sviluppo,
discesa più grande non oltre 1,5 volte. Poi paper e, con l'ok del proprietario, il conto demo con ordini «cls» e «opg».
