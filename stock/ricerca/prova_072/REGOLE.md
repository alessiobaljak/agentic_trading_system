# Prova 72: tutti gli scorpori dai moduli della SEC, comprati dopo il primo mese e coperti (seguito della prova 44 «non misurabile»; regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
Quando una società ne scorpora un'altra, gli azionisti ricevono azioni che non hanno scelto: fondi che non possono tenerle, grandi società con una piccola quota, chi non vuole la nuova attività. **Chi perde: chi è costretto a vendere** nei primi giorni; poi il prezzo rientra e nessun analista segue la società appena nata. Il guadagno non dipende dalla borsa (coperto con SPY o IWM).
Fonti: Cusatis, Miles e Woolridge 1993, «Restructuring through spinoffs», *Journal of Financial Economics* 33; McConnell e Ovtchinnikov 2004, «Predictability of the stock returns of spin-offs», *Financial Analysts Journal* 60; Greenblatt 1997, *You Can Be a Stock Market Genius*. Gli studi trovano il guadagno forte fino al 2000 e più debole dopo: la prova lo misura.
**Perché si riprova**: la prova 44 è «non misurabile» (solo 44 scorpori 2016-2023 su 942 quotazioni; l'84% di quelli senza dato era uscito dalla borsa). La sua domanda aperta n. 2 chiedeva un elenco completo. **Ora c'è**: i moduli `10-12B` di tutte le società da `data.sec.gov` (frames + `submissions`, scarico della prova 70) e il simbolo anche per le società uscite dal prefisso dei documenti dei bilanci (verificato su Citrix, Twitter, Medivation). Famiglia: scorpori, contata con la 44. **Cercato nel registro** (scorporo, spin-off, 10-12B, Cusatis): solo la 44.
Stima nostra: 4-8 punti l'anno coperti se regge, probabilità 0,15; guadagno atteso circa 1,0 (non è una misura). Rotazione bassissima (circa 15-40 scorpori l'anno, tenuta 6-12 mesi).

## Dato (verificato il 15 dicembre 2026, nessun rendimento calcolato)
1. Moduli e simboli: `stock/ricerca/dati/p70_sec/` (scarico della prova 70: se manca, `scarica.py` della 72 lo fa con le stesse regole, 3 richieste al secondo). Tenuti: `10-12B`, `10-12B/A`, `S-1`, `S-1/A`, `424B1`, `424B4`, `10-K`, `10-Q`, `25-NSE`, deposito fino al 31/12/2024. Simbolo come nella prova 70 (prefisso del `primaryDocument` del **primo** `10-K` o `10-Q` dopo il `10-12B`; per le società ancora quotate anche `dati/sec_company_tickers.json`, se i due simboli non coincidono si scarta e si conta).
2. Prezzi Alpaca barre giornaliere, `raw` e `all`, 2015-2024 (file in `dati/` o `_barre_molti`). SPY e IWM da `dati/`; contanti `DTB3`.
**Regole contro i simboli riusati** (KNOWN_PITFALLS 17-19, scritte prima): la prima barra del simbolo con volume > 0 deve cadere fra 10 giorni prima e 120 giorni dopo l'ultimo `10-12B` o `10-12B/A` della società; il simbolo non deve avere barre prima del primo `10-12B` meno 10 giorni; nessun vuoto oltre 20 giorni di borsa fra il giorno 1 e il giorno 21; nessuna barra con volume > 0 oltre 30 giorni dopo il `25-NSE`. Gli scartati sono elencati con il motivo.
**Scorporo, non quotazione nuova**: un `10-12B` senza nessun `S-1`, `424B1` o `424B4` depositato dalla società prima del giorno 1 (le quotazioni nuove si registrano con un `S-1`; i moduli `10-12B` con `S-1` restano nella variante 6).
**Copertura** (soglia della 44, qui sul totale degli scorpori trovati): se meno del 60% degli scorpori ha un simbolo valido, o gli scorpori usciti dalla borsa senza simbolo superano il 30% dei senza simbolo, o gli scorpori validi sono meno di 120 su 2016-2023, la prova dice «non misurabile» e non calcola rendimenti.

## Regole
- **Evento** = primo giorno di borsa del simbolo con prezzo e volume (giorno 1). **Decisione** alla chiusura del giorno `k`, **ordine all'apertura del giorno `k+1`**; uscita alla chiusura del giorno `k+H` o all'ultimo giorno con prezzo se esce prima. Filtro noto al giorno `k`: valore scambiato mediano (chiusura non aggiustata × volume) dei giorni 1..`k` ≥ 2 milioni di dollari al giorno (niente numero di azioni: il dato XBRL arriva dopo; è il limite che ha fermato la 44), prezzo di chiusura al giorno `k` ≥ 3 $.
- Ogni scorporo pesa **1/30 del capitale** (con più di 30 aperti si riducono in proporzione; lordo massimo 1,0); contro ogni posizione si vende in valore l'indice di copertura (SPY o IWM), ricalcolato ogni giorno. Il resto in contanti a `DTB3`. Entrate dal 1/1/2016 al 31/12/2023.
- Costi: commissione 0,05% per lato, scarto 0,05% per lato sulle azioni nuove (prova 21), 0,02% sul fondo di copertura, SEC 20,60 $ per milione venduto, prestito della copertura 0,3% l'anno; solo lunghi sugli scorpori.

## Varianti (6, tutte e sole queste)
1. Base: `k` = 21, `H` = 252, copertura SPY, scorpori puri (senza `S-1`).
2. Come la 1 con `H` = 126 (il guadagno è nei primi mesi?).
3. Come la 1 con copertura IWM (le scorporate sono più piccole).
4. Come la 1 con `k` = 63 (fine delle vendite dei fondi).
5. **Controllo «tenere lo stesso titolo»**: come la 1 **senza copertura** (lungo scorporo).
6. Come la 1 ma con tutti i `10-12B`, anche con `S-1` (quotazioni nuove incluse): misura quanto conta la pulizia dell'elenco.
Perché 6: base, tenuta, copertura, ritardo, controllo, pulizia dell'elenco.

## L'esame (2016-2024, oltre i contanti)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità almeno 0,80 con sconto **N = 15** (6 varianti + le 8 della prova 44, stessa famiglia + la famiglia vicina 7, una); accanto, senza giudicare, N = 6 e N = 75. Ogni anno solare positivo (conto oltre i contanti). **Confronti con probabilità almeno 0,80**: (1) la variante 5 (stesso scorporo tenuto, non coperto) per le varianti coperte; (2) la copertura tenuta da sola (SPY o IWM, a pari peso) — per un lungo coperto vince solo se il lungo rende più della copertura; (3) lo SPY tenuto, oltre i contanti.
Accanto, senza giudicare: scorpori per anno (se meno di 3 in un anno lo dice); rendimento medio per scorporo per anno; titoli sopra e sotto 500 milioni (valore al giorno `k` se c'è il dato); **2018, 2020, 2021, 2022**; correlazione con la prova 7 e con lo SPY; confronto con la 44 (sono quanti scorpori in più).
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`scarica.py`, `prova.py`, `RISULTATI.md` (max 25 righe), `varianti.csv` (6 righe), `risultati/scorpori.csv` (simbolo, CIK, `10-12B`, giorno 1, valore, scartato e perché), `risultati/copertura.md`, test (decisione al giorno `k`, ordine al `k+1`; filtro dei simboli riusati; nessun `S-1` prima del giorno 1; massimo 30 posizioni; copertura in valore; uscita all'ultimo prezzo; nessun dato dopo il 31/12/2024).
