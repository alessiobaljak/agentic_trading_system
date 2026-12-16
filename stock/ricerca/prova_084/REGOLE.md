# Prova 84: la notte scelta, SPY, QQQ e IWM tenuti solo certe notti (dopo l'ultima ora del giorno, nei fine settimana e prima delle feste) (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
La prova 1 ha tenuto **ogni** notte: il guadagno lordo c'è (Sharpe 0,90-0,97) ma 0,022% a notte ne mangia più di metà. Qui si tiene la notte **solo quando ha un motivo**, così il guadagno per notte sale e i costi pesano meno; con il lato corto la strategia può guadagnare anche nei cali.
Fonti (da ricontrollare, non lette per intero): Lou, Polk e Skouras 2019, «A tug of war: overnight versus intraday expected returns», *Journal of Financial Economics* 134(1) (il guadagno dell'indice sta quasi tutto di notte e dipende dal giorno prima); Branch e Ma 2012, «Overnight return, the invisible hand behind intraday returns», *Journal of Investment Strategies* (rendimento di notte e del giorno dopo di segno opposto); Gao, Han, Li e Zhou 2018, «Market intraday momentum», *Journal of Financial Economics* 129(2) (l'ultima mezz'ora segue la prima: segno del flusso dei fondi a leva e di chi copre); Ariel 1990, «High stock returns before holidays», *Journal of Finance* 45(2) (vigilie di festa). Video con regole su notti per giorno: «I Backtested S&P 500 Overnight Trades: Weekdays vs Weekends vs Holidays» (`https://www.youtube.com/watch?v=obY8l6-sTnY`, canale e data da verificare; non ascoltato, solo titolo e descrizione della ricerca; i guadagni dichiarati non contano); «4 Overnight Trading Strategies: Rules & Backtest» (`https://www.youtube.com/watch?v=_XVib3RF9sU`). Chi perde dall'altra parte: chi deve riequilibrare o coprirsi alla chiusura (fondi a leva, venditori che chiudono il rischio prima della notte) e paga il prezzo della fretta.
**Cercato nel registro** («notte», «ultima ora», «weekend», «vigilia», 1, 6, 12, 13, 19, 20, 59, 68): la 1 tiene ogni notte (nessuna scelta); le 6, 12, 13 sono notti **fra azioni**; la 19 è in giornata, **senza notte**; la 20 ha la vigilia di festa su SPY da 5 giorni prima a 5 dopo (non la sola notte); la 68 compra o vende nell'ultima mezz'ora. **Nessuna** sceglie la notte con il segno dell'ultima ora o con il tipo di notte. **Famiglia nuova: «notte scelta» (vicine: 1 e 20).**
Stima nostra: 3-6 punti l'anno se regge (50-70 notti l'anno a 5-10 punti base per notte, contro costo 2,2), probabilità 0,08; guadagno atteso circa 0,35. **Ordine: secondo.** Limite scritto: i costi veri dell'asta di chiusura non sono misurati qui (la prova 30 misura l'asta di apertura e di metà giornata); ogni notte costa 2,2 punti base (ipotesi della prova 1).

## Dati (verificati, nessun rendimento)
Barre al minuto di Alpaca (tutte le borse, aggiustate «all») di SPY, QQQ, IWM, **1° gennaio 2016 - 31 dicembre 2024**: file già scaricati in `stock/ricerca/dati/` (prova 19, 33,6 milioni di barre, controllati lì: sedute con meno di 380 barre escluse). Barre giornaliere dalle stesse (apertura = barra 0, chiusura = barra 389). Contanti `contanti_giornalieri(indice)`. Calendario delle feste di borsa: giorni feriali senza barre dello SPY (come nella prova 20).

## Segnale e tempi
Il tempo si conta in barre di seduta k = 0...389 (k = 0 è 09:30), come nella prova 19. **U** = media, sui 20 giorni di seduta prima, di (massimo − minimo) / apertura (unità di movimento dello strumento).
**Ultima ora** `x` = chiusura della barra 374 (15:44) / apertura della barra 315 (14:45) − 1; il segnale usa solo le barre fino alla 374. L'ordine parte alle 15:45 e si esegue **all'asta di chiusura**; il prezzo di entrata è la chiusura della barra 389 (sostituto dichiarato dell'asta); l'uscita è all'apertura della barra 0 del giorno di seduta dopo (sostituto dell'asta di apertura). Una notte per strumento al giorno.
«Debole» = `x ≤ −0,5·U`; «forte» = `x ≥ +0,5·U` (una soglia sola, scritta ora). «Notte del weekend» = da venerdì a lunedì; «vigilia di festa» = ultimo giorno di borsa prima di una festa feriale.

## Costi
0,01% per lato all'asta più la tassa SEC sulle vendite (0,00206%): **0,02206% a notte**, come la prova 1; il corto paga il prestito 1% l'anno (accanto 0% e 3%). Si stampa anche il lordo, solo per capire.

## Varianti (6, tutte e sole queste)
1. **SPY, solo dopo ultima ora debole, lungo** (la notte dopo che l'ultima ora ha perso).
2. **SPY, lungo dopo debole e corto dopo forte** («contro»: la notte rimbalza), flat altrimenti.
3. **SPY, il verso opposto** («con»: lungo dopo forte, corto dopo debole): è il controllo del segno.
4. **QQQ** come la 2.
5. **IWM** come la 2.
6. **SPY, notti del weekend e vigilie di festa, lungo** (dal video; nessun segnale), contanti le altre notti.
Perché 6: solo lungo (1), lungo-corto (2), segno opposto (3), altri due fondi (4, 5), il calendario da solo (6). Nessuna soglia o ora scelta dopo.
**Controllo a caso**: per ciascuna delle varianti 1, 2, 4, 5 e 6, 1.000 scelte casuali (seme 7) delle notti con lo **stesso numero** di notti lunghe e corte per anno; la variante deve stare sopra il 90° percentile.

## L'esame (febbraio 2016 - 31 dicembre 2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 8** (6 + le famiglie vicine 1 e 20; accanto, senza giudicare, N = 6 e N = tutte fino alla 82) almeno 0,80; **ogni anno solare positivo** (decide); sopra il 90° percentile del controllo a caso; batte lo SPY tenuto con probabilità almeno 0,80; almeno **200 notti** in tutto (sotto: «non misurabile»).
Accanto, senza giudicare: lordo medio per notte in punti base contro i 2,2 di costo; notti l'anno; media per tipo di notte (lunedì-venerdì, weekend, vigilia); anni 2018, 2020, 2022; correlazione con lo SPY tenuto.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: il segnale usa solo le barre fino alla 374; ordine alla chiusura e uscita all'apertura del giorno dopo; il corto paga il prestito e la tassa SEC; il controllo a caso ha lo stesso numero di notti lunghe e corte per anno; sedute con meno di 380 barre escluse; nessun dato dopo il 31/12/2024.
