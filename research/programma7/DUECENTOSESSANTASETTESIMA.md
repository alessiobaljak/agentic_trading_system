# Prova 267 (LB): le monete che arrivano su Binance dopo essere salite su Bybit

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026 (vedi la 264). Molte monete hanno il perpetuo su Bybit prima che su Binance. Quando Binance le quota arriva una domanda nuova
in pochi giorni; se il prezzo **era già salito molto su Bybit** prima, chi ha comprato presto vende su Binance e il prezzo tende a scendere (la stessa
idea dello sbilancio dopo una corsa: prove 18 e 30). Si opera solo su Binance: nessun conto nuovo.

## Le regole (fisse)
* Eventi: i perpetui in USDT quotati su Binance (prima candela del pannello) fra il 1° gennaio 2021 e il 30 novembre 2024, con un perpetuo della stessa moneta
  su Bybit almeno 14 giorni prima; R = rendimento su Bybit dalla chiusura di 15 giorni prima alla chiusura del giorno prima della quotazione su Binance.
* **A**: se R ≥ +50%, short su Binance all'apertura del secondo giorno di quotazione, long Bitcoin di Binance per la stessa somma, uscita alla chiusura del
  giorno 7; **B**: lo stesso con R ≥ +25% e uscita al giorno 14. Uscita di protezione a +30% come N3 (massimo del giorno, +1% di scarto). Costi di Binance,
  funding vero di Binance.
* Controllo: gli stessi eventi senza la condizione su R (tutte le quotazioni su Binance già su Bybit), e quelli con R sotto +25%.

## L'esame
Per evento come la prova 30 (media sopra zero con p ≤ 0,01 a una coda, mediana, quota vinta, ogni anno), e la differenza con il controllo senza condizione.
Serie delle settimane per il conto delle prove.

## Dati, costi, periodo
**I dati di Bybit** sono in `ops/results/bybit/` (scaricati dalla macchina il 18 dicembre, `LEGGIMI.md`): si leggono **solo i file degli anni 2020-2024**; i file del 2025 e del 2026 sono il periodo chiuso (`research/VAULT.md`) e non si aprono. La riga di funding di LDOUSDT con l'ora 0 del 1970 si scarta. Il funding di Bybit si somma per giorno UTC (dalle 00:00 alle 24:00) come quello di Binance nel pannello. Le monete si abbinano per simbolo del contratto. Costi: Binance come `programma7/METODO.md` (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre); **Bybit 0,055% a mercato e 0,02% a limite** (commissioni base pubbliche dei perpetui), stesso scarto. F5 di confronto: dal suo motore sugli stessi giorni o `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (mai `risultati_ventiquattresima`, voce P44). Solo il periodo di sviluppo.

## Cosa si consegna
`research/programma7/duecentosessantasettesima.py`, `RISULTATI_DUECENTOSESSANTASETTESIMA.md`, `risultati_duecentosessantasettesima/` con le serie (`settimane_<variante>.csv.gz` con la colonna `netto`, o `giorni_<variante>.csv.gz` come la 257), ogni variante nel registro delle varianti; a schermo al massimo 20 righe.

## Conto delle prove
Famiglia «dati di Bybit» (prove 262-267).
