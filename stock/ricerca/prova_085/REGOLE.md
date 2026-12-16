# Prova 85: il mese a metà, i giorni di paga e la prima metà del mese sullo SPY, lungo e corto (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Il guadagno dell'indice non è uguale tutti i giorni del mese: sta soprattutto fra la fine del mese e la metà, quando arrivano stipendi, versamenti ai fondi pensione e ai piani di risparmio e i fondi comuni devono rispondere ai riscatti. Chi perde dall'altra parte è chi vende azioni per fare cassa a fine mese (Etula e altri) e chi non compra prima dei versamenti.
Fonti (da ricontrollare, non lette per intero): Ariel 1987, «A monthly effect in stock returns», *Journal of Financial Economics* 18(1), 161-174 (i rendimenti medi positivi sono nella prima metà del mese, dall'ultimo giorno del mese prima alla metà; nella seconda metà sono circa zero); Ogden 1990, «Turn-of-month evaluations of liquid profits and stock returns», *Journal of Finance* 45(4) (i giorni di pagamento e il reinvestimento); Etula, Rinne, Suominen e Vaittinen 2020, «Dash for Cash: Monthly Market Impact of Institutional Liquidity Needs», *Review of Financial Studies* 33(1), 75-111 (le vendite per fare cassa spingono giù i prezzi intorno a quattro giorni prima della fine del mese e poi i prezzi risalgono; più forte dove i fondi comuni pesano di più); Lakonishok e Smidt 1988, *Review of Financial Studies* (calendario). Video: «S&P 500, Nasdaq, DAX: Turn of the month effect explained» (`https://www.youtube.com/watch?v=iZaAf9NJqN8`, canale e data da verificare; non ascoltato, regole non verificate; i guadagni dichiarati non contano).
**Cercato nel registro** («giro del mese», «mezzo mese», «Ariel», «Etula», «stipendi», «paga», 2, 20, 45): la **2** è dal **ultimo giorno del mese al terzo giorno** del mese dopo (SPY e QQQ, 1993-2024: non passa, Sharpe 0,32-0,68); la **20** ha fine trimestre e vigilia di festa; la **45** il ribilanciamento di fine mese **dei fondi bilanciati** (azioni contro obbligazioni, 3 giorni prima). **Mancano**: la metà del mese (i giorni di paga del 15), la prima metà intera come in Ariel, **il corto nella seconda metà**, il giorno T−4 di Etula. **Famiglia nuova: «giorni di paga e metà mese» (vicine: 2 e 45).**
Stima nostra: 1-3 punti l'anno oltre i contanti, probabilità 0,06 (la 2 è già bocciata e l'effetto del giro del mese si è ristretto dopo la pubblicazione); guadagno atteso circa 0,12. **Ordine: terzo.** Il motivo per provarla lo stesso: è lungo-corto e a pochi cambi (3-4 al mese), e ha 1993-2015 accanto per vedere se l'effetto c'era prima.

## Dati (verificati, nessun rendimento)
SPY giornaliero (apertura e chiusura aggiustate): `stock/ricerca/dati/SPY.csv` (Yahoo dal 1993, tagliato al 31 dicembre 2024, usato dalla prova 2) e Alpaca dal 2016. Contanti `contanti_giornalieri(indice)` (DTB3). Nessun dato nuovo da scaricare.

## Calendario (giorni di borsa, scritto ora)
`T0` = ultimo giorno di borsa del mese; `T−4` = quattro giorni di borsa prima di `T0`; `M` = primo giorno di borsa con data di calendario **uguale o dopo il 15** (il giorno dello stipendio di metà mese); `M−1` il giorno di borsa prima. Tutti gli ordini alla **chiusura** (asta) del giorno scritto, il rendimento è chiusura su chiusura. Il calendario è noto in anticipo.

## Costi
0,01% per lato all'asta più la tassa SEC sulle vendite (0,00206%) come la prova 1; prestito del corto 1% l'anno (accanto 0% e 3%). Si paga solo quando la posizione cambia.

## Varianti (6, tutte e sole queste)
1. **Prima metà (Ariel)**: SPY comprato dalla chiusura di `T0` alla chiusura di `M`; contanti fino al `T0` dopo.
2. **Lungo e corto**: come la 1 e **venduto allo scoperto** dalla chiusura di `M` alla chiusura del `T0` dopo (seconda metà).
3. **Giorni di paga**: SPY comprato dalla chiusura di `M−1` alla chiusura del secondo giorno di borsa dopo `M` (finestra di 3 giorni di rendimento), contanti il resto.
4. **Da T−4 al giro**: SPY comprato dalla chiusura di `T−5` alla chiusura del terzo giorno di borsa dopo `T0` (Etula e il giro del mese insieme; la prova 2 parte da `T0`).
5. **Placebo spostato**: come la 1 con tutte le date **spostate di 10 giorni di borsa**.
6. **Controllo a caso**: 1.000 calendari casuali (seme 7) con lo stesso numero di giorni a mercato per mese della variante 1 e gli stessi anni; la 1 si confronta con la distribuzione.
Perché 6: Ariel (1), il corto (2), i giorni di paga da soli (3), il giorno T−4 (4), il placebo (5), il caso (6). Nessuna finestra scelta dopo.

## L'esame (2016-2024, oltre i contanti, contro lo SPY tenuto)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**: Sharpe oltre i contanti, t robusto da 3, probabilità con sconto **N = 8** (6 + le famiglie vicine 2 e 45; accanto, senza giudicare, N = 6 e N = tutte fino alla 82) almeno 0,80; **ogni anno solare positivo** (decide); la variante 1 sopra il 90° percentile del controllo (6) e sopra il placebo (5); batte lo SPY tenuto con probabilità almeno 0,80.
Accanto, senza giudicare: la colonna **1993-2015** (stesso codice) e 2016-2024 separate; rendimento medio della prima e della seconda metà in punti base per giorno; anni 2018, 2020, 2022; cambi di posizione l'anno; il lordo per cambio contro i costi.
Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: `M` è il primo giorno di borsa dal 15 in poi; `T−4` conta giorni di borsa; ordine alla chiusura del giorno scritto; il corto paga il prestito; spostamento del placebo di 10 giorni; controllo a caso con seme 7 e stessi giorni per mese; nessun dato dopo il 31/12/2024.
