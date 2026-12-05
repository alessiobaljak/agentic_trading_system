# Prova 63 — le piccole con gli utili contro tutte le piccole: IJR comprato, IWM venduto

Regole scritte il 5 dicembre 2026 **prima di qualsiasi calcolo** (idea I88 di `REGISTRO.md`, cercata fuori dalle 500 grandi e tenuta dal
revisore il 4 dicembre), committate prima del programma. Contano come **2 prove** (la strategia da sola, e la miscela con lei). Valgono
le regole di `METODO.md`: contanti al tasso dei buoni del Tesoro, Sharpe oltre i contanti, due campioni per le idee su fondi, le tre
letture accanto all'esame. Nessun dato guardato prima di scrivere.

## Perché dovrebbe funzionare

Asness, Frazzini, Israel, Moskowitz e Pedersen, «Size matters, if you control your junk», Journal of Financial Economics 129 (2018): il
premio delle aziende piccole sembrava sparito perché fra le piccole ci sono molte aziende «spazzatura» (senza utili, molto indebitate);
togliendole, l'alfa delle piccole passa da 14 a 49 punti base al mese (t 4,9), in 30 settori e 24 paesi. L'indice S&P 600 (il fondo IJR)
prende solo aziende piccole con utili positivi; il Russell 2000 (il fondo IWM) le prende tutte. Comprato l'uno e venduto l'altro, resta la
differenza «con gli utili meno tutte», senza il rischio del mercato. Due dei fondi più scambiati d'America: costi minimi.

**Sospetti scritti prima.**
* La differenza fra i due fondi oscilla poco e rende poco: da sola difficilmente batte lo SPY. La strada vera è la miscela, se la
  correlazione resta bassa.
* Nel 2020-2021 la corsa delle aziende senza utili ha fatto perdere chi le vendeva: un periodo può decidere tutto.
* I due indici differiscono anche in altro (settori, regole di ingresso, data del ribilanciamento): la differenza non è solo «gli utili».
* Gli anni prima del 2016 sono in parte quelli dello studio (fino al 2012): si leggono e basta.

## I dati

* **IJR, IWM e SPY** da Yahoo, chiusure rettificate per dividendi e frazionamenti, dal giugno 2000 (come la prova 54, `p054.spy` con il
  simbolo); **DTB3** di FRED. Nessun prezzo nel repository.
* La serie della miscela della prova 25 e tutte le serie del conto (`carica_serie`).

## La regola

* **Sempre:** metà del conto comprata in IJR e metà venduta allo scoperto in IWM, stessi dollari.
* **Il ribilanciamento:** all'asta di chiusura dell'ultimo giorno di borsa di ogni mese le due parti tornano al 50% del valore del conto
  ciascuna (rendimento da chiusura a chiusura). I contanti (compresi i soldi della vendita allo scoperto) rendono il tasso dei buoni del
  Tesoro.
* **Periodi:** decide dal 4 gennaio 2016 al 31 dicembre 2024; da leggere con lo stesso esame dal primo mese pieno con tutti e due i fondi
  (luglio 2000) al 31 dicembre 2015. Il periodo chiuso non si usa.
* Nessun numero scelto sui dati: la metà e il mese sono quelli delle prove sorelle.

## I costi (fissati prima)

All'asta di chiusura: metà scarto di 1 punto base e slittamento di 2 punti base per lato su ciascun fondo (come la prova 54), commissioni
di Interactive Brokers «fisso», prestito dell'IWM 0,5% l'anno. Versione con tutti i costi raddoppiati.

## L'esame (uguale alle prove 28 e 30-62; lo Sharpe oltre i contanti dalla prova 59)

**Da sola, sul 2016-2024:** (1) Sharpe annuo con i costi più alto del tenere lo SPY sugli stessi giorni; (2) Sharpe corretto ≥ 0,80 con
tutte le serie del conto (le prove che perdono di sicuro fuori dalla varianza, `METODO.md`, sezione 1); (3) Sharpe sopra zero con i costi
doppi; (4) almeno il 60% dei trimestri in guadagno. Ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti.

**Per entrare nella miscela:** Sharpe con i costi sopra zero, anche con i costi doppi; correlazione con la miscela della prova 25 sotto
0,3; la miscela nuova (tre quarti la miscela, un quarto la parte nuova) con lo Sharpe più alto della miscela e del tenere lo SPY; il t
dello Sharpe della parte almeno 1,3, anche senza marzo 2020; la miscela nuova più alta in almeno l'80% di 2000 campionamenti a blocchi
di 20 giorni.

**Da leggere accanto (non cambiano l'esito):** le tre letture di `confronti.righe`; la correlazione con lo SPY; l'anno per anno; il 2020-2021
e il 2022 a parte; il 2000-2015 con lo stesso esame.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta, se la
famiglia «piccole» non l'ha già usato (va controllato nel registro prima: la prova 29 è stata bocciata nel periodo chiuso).
