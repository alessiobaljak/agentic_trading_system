# Prova 264 (FX): il funding fra Binance e Bybit preso senza rischio di prezzo

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026: «con i dati di bybit hai provato solo quelle strategie? Davvero non puoi provare altro?». Le prove 231-233 hanno usato il
funding di un'altra borsa (Gate) **come segnale** per comprare e vendere su Binance (no: era F5 con un altro nome). Qui l'idea è diversa e classica: la
**stessa moneta comprata su una borsa e venduta sull'altra**, così il prezzo si annulla e resta solo la **differenza dei due funding** (chi paga di più su
una borsa paga noi). Serve anche un conto su Bybit: la prova dice se ne vale la pena.

## Le regole (fisse)
* Monete: quelle con il perpetuo in USDT su tutte e due le borse, nell'universo di F5 del lunedì.
* Ogni lunedì alle 00:00: per ogni moneta d7 = media dei 7 giorni prima di (funding del giorno su Bybit − funding del giorno su Binance).
* **A**: le 10 monete con |d7| più grande; **B**: le 20. Per ognuna: dove il funding è più alto si **vende**, dove è più basso si **compra**, stessa quantità
  in dollari; ogni gamba il 15% del conto (A) o il 7,5% (B): esposizione lorda 300%. Si tiene fino al lunedì dopo; la coppia che resta si tiene.
* Guadagno di una coppia: funding incassato meno funding pagato, giorno per giorno, più la differenza dei prezzi (chiusure dei due perpetui: di solito
  vicina a zero), meno le spese di entrata e di uscita delle due gambe (a limite).
* Si scrive anche quanto deve essere grande |d7| perché le spese di una settimana siano pagate.

## Quando passa
Esame in vigore (`research/programma6/asticella.py`, `esame`), ogni anno positivo, discesa più grande sotto il 15% (è una strategia senza prezzo: una discesa
grande vuol dire che il prezzo non si annulla); si scrive la correlazione con F5 settimana per settimana.

## Dati, costi, periodo
**I dati di Bybit** sono in `ops/results/bybit/` (scaricati dalla macchina il 18 dicembre, `LEGGIMI.md`): si leggono **solo i file degli anni 2020-2024**; i file del 2025 e del 2026 sono il periodo chiuso (`research/VAULT.md`) e non si aprono. La riga di funding di LDOUSDT con l'ora 0 del 1970 si scarta. Il funding di Bybit si somma per giorno UTC (dalle 00:00 alle 24:00) come quello di Binance nel pannello. Le monete si abbinano per simbolo del contratto. Costi: Binance come `programma7/METODO.md` (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre); **Bybit 0,055% a mercato e 0,02% a limite** (commissioni base pubbliche dei perpetui), stesso scarto. F5 di confronto: dal suo motore sugli stessi giorni o `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (mai `risultati_ventiquattresima`, voce P44). Solo il periodo di sviluppo.

## Cosa si consegna
`research/programma7/duecentosessantaquattresima.py`, `RISULTATI_DUECENTOSESSANTAQUATTRESIMA.md`, `risultati_duecentosessantaquattresima/` con le serie (`settimane_<variante>.csv.gz` con la colonna `netto`, o `giorni_<variante>.csv.gz` come la 257), ogni variante nel registro delle varianti; a schermo al massimo 20 righe.

## Conto delle prove
Famiglia «dati di Bybit» (prove 262-267).

## Il periodo chiuso, aperto per decisione del proprietario (19 dicembre 2026, prima di aprirlo)
Il proprietario, dopo i risultati: «Quella interessante: il funding preso fra le due borse, senza rischio di prezzo portala avanti anche nel 2025
e 2026 anche se un anno è andato in perdita». Il periodo chiuso si apre **una volta sola** per la prova 264, per sua scelta (come le prove 205, 229
e 258). Cosa si calcola, scritto prima: A e B con le regole e il codice di sopra, senza cambiare niente, sulle settimane dal lunedì 30 dicembre 2024
all'ultimo lunedì con una settimana intera di dati sulle due borse (funding di Bybit dei file 2025 e 2026 in `ops/results/bybit/`, funding e prezzi di
Binance dal pannello aperto con `vault.pannello_aperto(264)`); per ognuna: guadagno l'anno e composto, Sharpe, discesa più grande, 2025 e 2026 separati,
coppie in media, spese e funding incassato, correlazione con F5 sulle stesse settimane. Nessuna decisione: i numeri al proprietario prima di ogni passo.
Il programma `duecentosessantaquattresima_chiuso.py` si controlla prima dell'apertura (sui giorni dello sviluppo deve ridare i numeri di sopra) e legge i
file di Bybit del 2025 e del 2026 solo dopo che l'apertura è scritta.
