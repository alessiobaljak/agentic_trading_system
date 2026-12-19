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
