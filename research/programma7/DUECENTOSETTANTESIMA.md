# Prova 270 (GB1): G1, G11 e G1 neutra su Bybit

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026: «prova anche bybit perché da quello che so gestisce crypto che binance non gestisce per cui forse tutte le
strategie potranno essere riviste per bybit». La prova 269 rifà F5 su Bybit; questa rifà le altre tre strategie del paper che tengono posizioni ogni
giorno: **G1** (F5 decisa ogni giorno, `programma7/PRIMA.md`, prova 57), **G11** (G1 con il funding fresco, `programma7/TREDICESIMA.md`, prova 69) e
**G1 neutra** (G1 con i lati scalati perché la somma dei beta sia zero, `programma7/VENTISEIESIMA.md`). Gli eventi non si rifanno: la regola delle
monete appena quotate è già stata provata su Bybit (prova 266, no).

## Le regole (fisse: quelle delle tre prove, con Bybit al posto di Binance)
* Universo di ogni giorno, segnale, lati, banda, pesi: **come nelle tre prove**, con le monete di Bybit (i 100 perpetui in USDT con il controvalore
  scambiato più alto nei 30 giorni prima, con **la storia minima e il volume minimo delle prove originali** (quelli di F5: 200 giorni,
  `terza.STORIA_MIN`, e 2 milioni), solo monete: fuori anche le monete stabili come USDCUSDT) e il funding di Bybit sommato per giorno UTC.
* Esposizione **300%** (come oggi nel paper), senza lo stop del conto (lo stop del conto vero solo da mostrare); chiusure giornaliere di Bybit; costi
  di Bybit (0,055% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre); le variazioni del giorno **a limite** come nelle
  tre prove, con la regola di esecuzione delle prove 57 e 69 sulle candele di un giorno (se quella regola chiede candele a 1 ora, che di Bybit non
  abbiamo, le variazioni si fanno a mercato e si scrive).
* Tre varianti: **G1**, **G11**, **G1N** su Bybit.

## Quando passa
L'esame in vigore (`research/programma6/asticella.py`, `esame`) con ogni anno positivo, sul 2022-2024 se nel 2021 l'universo di Bybit ha meno di 60
monete in più della metà dei giorni (come la 269). Si scrivono anche: la stessa strategia su Binance sugli stessi giorni (dal suo file della prova
originale), la correlazione fra le due e la miscela metà e metà (un conto per borsa), e quante monete scelte non hanno il perpetuo su Binance.

## Dati, periodo
`ops/results/bybit/`: **solo i file degli anni 2020-2024** (il 2025 e il 2026 sono il periodo chiuso, `research/VAULT.md`); la riga di funding di LDOUSDT del
1970 si scarta. Il beta di G1 neutra dai rendimenti giornalieri di Bybit e di Bitcoin di Bybit.

## Cosa si consegna
`research/programma7/duecentosettantesima.py`, `RISULTATI_DUECENTOSETTANTESIMA.md`, `risultati_duecentosettantesima/` con `giorni_<variante>.csv.gz`
(colonne `rendimento` e `capitale_fine_giorno`, come la 257), registro delle varianti. A schermo al massimo 20 righe.

## Conto delle prove
Famiglie di G1, G11 e G1 neutra (la stessa regola su un'altra borsa: conferme, 3 serie).

## Il periodo chiuso, aperto per decisione del proprietario (19 dicembre 2026, prima di aprirlo)
Il proprietario, alla domanda «Provo G1 su Bybit sul 2025-2026, quando Bybit ha 100 monete, come eccezione?»: «Prova G1 Bybit 2025-26». Il periodo
chiuso si apre **una volta sola** per la prova 270, per sua scelta (come le prove 205, 229, 258 e 264). Cosa si calcola, scritto prima: **G1 su Bybit**
(e, con lo stesso codice e la stessa apertura, G11 e G1 neutra, solo da mostrare) con le regole e il codice di sopra, senza cambiare niente, dal 30 dicembre
2024 all'ultimo giorno con i dati di Bybit interi (file 2025 e 2026 in `ops/results/bybit/`), al 300% e tutto a mercato come sopra; contro G1 su Binance sugli
stessi giorni al 300% (le basi del periodo chiuso già calcolate: `risultati_duecentocinquantottesima_chiuso/giorni_chiuso_G1_senza_regola.csv.gz`, o
`allocazione/confronto_gennaio/strategia_G1.csv.gz`, che sono G1 a limite e con lo stop del conto vero: si scrive anche G1 su Binance tutto a mercato e senza
stop, rifatto con lo stesso codice di questa prova, per un confronto alla pari). Per ognuna: guadagno l'anno e composto, Sharpe, discesa più grande, 2025 e
2026 separati, monete in media, correlazione con G1 su Binance e la miscela metà e metà. Nessuna decisione: i numeri al proprietario prima di ogni passo.
Il programma `duecentosettantesima_chiuso.py` si controlla prima dell'apertura (sui giorni dello sviluppo deve ridare i numeri di sopra) e legge i file di
Bybit del 2025 e del 2026 e il pannello di Binance (`vault.pannello_aperto(270)`) solo dopo che l'apertura è scritta.
