# Scheda I49 — la fine del divieto di vendita dei soci dopo la quotazione

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I49 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Dopo una quotazione i soci e i dirigenti non possono vendere per un periodo fisso (di solito 180 giorni). Quando il divieto scade arrivano
le vendite e il titolo scende nei giorni intorno alla scadenza.

* Field e Hanka, «The Expiration of IPO Share Lockups», *Journal of Finance* 56 (2001): −1,5% di rendimento anomalo nei tre giorni
  intorno alla scadenza, volumi +40% per sempre (riga del registro; **non riletto in questa scheda**).

## 2. La forma

**C**, **venduto allo scoperto**, **N = 3** giorni di borsa (i tre giorni dello studio: −1, 0 e +1), con i titoli appena quotati invece
dell'S&P 500.

## 3. L'evento esatto

* **Quali quotazioni:** quelle del calendario del Nasdaq con le regole della prova 62 (fuori le società vuote, le unità e i diritti, i
  fondi; il giorno 0 della quotazione è la prima barra di Alpaca dal giorno del prezzo d'offerta, entro 5 giorni di borsa).
* **La scadenza (giorno S):** il primo giorno di borsa **dal 180° giorno di calendario** dopo il primo giorno di scambi in poi. È nota dal
  giorno della quotazione (il divieto è scritto nel prospetto).
* **Ingresso:** all'apertura del giorno di borsa **prima di S** si vende allo scoperto il titolo per il 2% del conto e si compra lo SPY
  per lo stesso valore, se la chiusura del giorno prima è almeno 5 dollari e lo scambiato medio dal primo giorno è almeno 2 milioni di
  dollari al giorno (i filtri delle prove 27 e 62).
* **Uscita:** all'apertura del secondo giorno di borsa dopo S (si tengono −1, 0 e +1). Prima, se il titolo sparisce (all'ultimo prezzo).
* Al massimo 40 eventi aperti.

## 4. I dati

* Il calendario delle quotazioni del Nasdaq (`dati/quotazioni.py`, già usato dalla prova 62, fuori dal repository) e i prezzi giornalieri
  di Alpaca, aziende sparite comprese. Nessun caricatore nuovo. Scadenze dal 2016 al 31 dicembre 2024 (quotazioni da metà 2015).
* **Dati che mancano:** (1) la durata vera del divieto di ogni quotazione sta nel prospetto (424B4 su EDGAR, gratis ma da leggere nel
  testo): qui si suppone 180 giorni per tutte; (2) **il costo storico del prestito** dei titoli appena quotati non è gratis (S&P Global
  Securities Finance, ex IHS Markit, o S3 Partners: abbonamenti istituzionali, prezzo su richiesta, non verificato); (3) se Alpaca li
  prestava allora (l'elenco dei titoli facili da prendere in prestito non ha uno storico).

## 5. La famiglia

**«quotazioni nuove»** (prova 62).

## 6. La previsione scritta prima (non decide)

Nessun t stimato. La riga del 21 novembre chiudeva l'idea senza prova perché Alpaca vende allo scoperto solo i titoli facili da prendere
in prestito, il prestito in quei giorni supera in media il 15% l'anno (lavoro del MIT citato nella riga) e uno studio del 2017 (EFMA)
conclude che il calo è il compenso di quel costo.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il prestito al 15% l'anno** (non lo 0,5% della forma), il 30% nella versione con i costi doppi: la stima della riga del registro.
* **I costi di scarto** dei titoli appena quotati come la prova 62: metà scarto 15 punti base e slittamento 5 per lato; commissioni di
  Interactive Brokers «fisso».
* **180 giorni per tutte:** le quotazioni con un divieto diverso (90 o 365 giorni, o scadenze anticipate) entrano nel giorno sbagliato e
  tolgono forza al risultato: lettura prudente (non si sceglie la durata guardando i prezzi).
* **La copertura con lo SPY** (la forma), non con l'IWM della prova 62.
* **Sul demo** potrebbe non essere eseguibile (titoli difficili da prendere in prestito): si scrive nei risultati, non cambia l'esame.
