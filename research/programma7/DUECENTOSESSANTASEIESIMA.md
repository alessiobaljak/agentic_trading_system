# Prova 266 (NB): N3 sulle monete nuove di Bybit

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026 (vedi la 264). La prova 30 (N3: short le monete appena quotate con l'uscita a +30%) voleva i dati di Bybit e li ha fatti su
Gate.io («Bybit non è raggiungibile da qui», idea 7). Ora ci sono: è la **conferma su eventi indipendenti** di una regola che gira nel paper degli eventi.

## Le regole (fisse, quelle della prova 30 con Bybit al posto di Gate.io)
* Monete: i perpetui in USDT di Bybit con la prima candela giornaliera fra il 1° gennaio 2021 e il 30 novembre 2024 (in modo che i 30 giorni finiscano entro il
  2024), senza un perpetuo di Binance della stessa moneta il giorno dell'ingresso (prima candela di Binance dal pannello), solo monete (nomi esclusi come in
  `seconda.ESCLUSI`, e fuori i contratti con un nome che non è una moneta).
* Ingresso: short all'apertura del giorno 7 dalla prima candela, long Bitcoin di Bybit per la stessa somma, come N3.
* Uscita di protezione: se il **massimo del giorno** (candele giornaliere: Bybit qui non ha quelle a 1 ora) arriva a +30% dal prezzo d'ingresso, si esce a +30%
  più l'1% di scarto; altrimenti alla chiusura del giorno 30 dopo l'ingresso. Costi: la moneta 0,055% + 0,10% di scarto all'entrata e all'uscita, il Bitcoin
  0,055% + 0,01%; il funding vero di Bybit delle due gambe.

## L'esame (della prova 30)
Per evento: media sopra zero con p ≤ 0,01 a una coda; si riportano la mediana, la quota vinta, ogni anno, quante volte scatta l'uscita di protezione e lo
stesso senza l'uscita. Si scrive anche la serie delle settimane (una quota uguale per evento aperto) per il conto delle prove.

## Dati, costi, periodo
**I dati di Bybit** sono in `ops/results/bybit/` (scaricati dalla macchina il 18 dicembre, `LEGGIMI.md`): si leggono **solo i file degli anni 2020-2024**; i file del 2025 e del 2026 sono il periodo chiuso (`research/VAULT.md`) e non si aprono. La riga di funding di LDOUSDT con l'ora 0 del 1970 si scarta. Il funding di Bybit si somma per giorno UTC (dalle 00:00 alle 24:00) come quello di Binance nel pannello. Le monete si abbinano per simbolo del contratto. Costi: Binance come `programma7/METODO.md` (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre); **Bybit 0,055% a mercato e 0,02% a limite** (commissioni base pubbliche dei perpetui), stesso scarto. F5 di confronto: dal suo motore sugli stessi giorni o `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (mai `risultati_ventiquattresima`, voce P44). Solo il periodo di sviluppo.

## Cosa si consegna
`research/programma7/duecentosessantaseiesima.py`, `RISULTATI_DUECENTOSESSANTASEIESIMA.md`, `risultati_duecentosessantaseiesima/` con le serie (`settimane_<variante>.csv.gz` con la colonna `netto`, o `giorni_<variante>.csv.gz` come la 257), ogni variante nel registro delle varianti; a schermo al massimo 20 righe.

## Conto delle prove
Famiglia «dati di Bybit» (prove 262-267).
