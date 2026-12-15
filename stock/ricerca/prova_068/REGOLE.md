# Prova 68: i fondi a leva comprano nell'ultima mezz'ora dopo i giorni grandi: SPY e QQQ nella direzione del giorno, 15:30-16:00 (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
I fondi a leva (3 volte lunghi e 3 volte inversi sull'S&P 500 e sul Nasdaq) devono riportare la leva al valore di partenza **a fine giornata**: dopo una giornata di rialzo i fondi lunghi comprano, dopo una di ribasso i fondi inversi comprano ancora più contratti, cioè in tutti e due i casi **comprano nel senso del movimento del giorno**, e la quantità cresce con il quadrato della leva e con il valore del movimento. I ribilanciamenti avvengono nell'ultima ora e soprattutto nell'ultima mezz'ora (aste di chiusura incluse). Chi perde: chi fa da controparte nell'ultima mezz'ora nei giorni di movimenti grandi. Fonti (estremi da ricontrollare, non letti per intero): Cheng e Madhavan, «The Dynamics of Leveraged and Inverse Exchange-Traded Funds» (Journal of Investment Management 7(4), 2009); Tuzun, «Are Leveraged and Inverse ETFs the New Portfolio Insurers?» (Federal Reserve Board, FEDS 2013-67); Shum, Hejazi, Haryanto e Rodier, «Intraday Share Price Volatility and Leveraged ETF Rebalancing» (Review of Finance 20(6), 2016); Bessembinder, «Predictable ETF Order Flow and Market Quality» (2015).
**Perché è diversa dalle prove già fatte**: la 8 (mezz'ora finale segue la prima mezz'ora) e la 14 (stessa mezz'ora del giorno prima) guardano ogni giorno e perdono per i costi; la 19 è una fabbrica generale. Qui il segnale è **condizionato a giorni di movimento grande** (circa il 5-12% dei giorni nel 2016-2024, soprattutto 2018, 2020, 2022), quando il ribilanciamento è più grande dei costi, e il segno è quello del giorno **fino alle 15:30** (nessuna informazione dopo).
**Guadagna anche quando la borsa scende?** Sì: corto nei giorni di forte ribasso, lungo in quelli di forte rialzo; in posizione solo 30 minuti, nessuna esposizione notturna. **2020-2021**: molti giorni grandi nei due sensi (l'unico rischio è la fine di una discesa con rimbalzo negli ultimi 30 minuti); **2018 e 2022**: giorni grandi in discesa, il corto lavora.
Stima nostra: 1-3 punti l'anno sul capitale con quota 100% (circa 12-25 giorni l'anno, circa 8-12 punti base per giorno meno 2-3 di costo), probabilità 0,15; guadagno atteso circa 0,3. Il valore è piccolo: serve come mattone a bassa correlazione accanto alle strategie più grandi, non da solo.

## Dato (verificato il 15 dicembre 2026, una richiesta, nessun rendimento calcolato)
Barre al minuto Alpaca (`barre_alpaca` in `stock/ricerca/dati_comuni.py`, `1Min`, aggiustate): una richiesta per **QQQ** dal 16 marzo al 17 marzo 2020 → **1.838 barre** (comprese quelle fuori seduta; la seduta normale 09:30-16:00 è tagliata dal codice, come nella prova 8). SPY ha già i minuti 2016-2024 (prova 8: 2.238 giorni). Giornalieri e FRED `DTB3` come sempre. Periodo 2016-2024; nessun dato dal 2025. Il valore di partenza di un giorno è la chiusura del giorno prima (seduta normale).
**Limiti scritti**: la chiusura a 16:00 è l'asta di chiusura, non una barra al minuto: l'uscita si prende alla **chiusura dell'ultima barra della seduta** (15:59) come stima, e il vero prezzo d'asta è diverso (rischio dichiarato; se la prova lo mostra, serve un dato dell'asta); le mezze sedute (3 giorni l'anno circa) sono escluse; i dati al minuto Alpaca includono poco volume fuori dalla seduta, qui non usato.

## Segnale e tempi
Per ogni giorno di borsa con seduta intera: `r15` = rendimento fra la **chiusura del giorno prima** e il **prezzo di apertura della barra delle 15:30** (cioè solo dati fino alle 15:29:59). Se `|r15| ≥ S` (soglia della variante), si entra **a mercato all'apertura della barra delle 15:30** nel **senso di `r15`** (lungo se positivo, corto se negativo) e si esce alla **chiusura della barra delle 15:59**. Una posizione per giorno; nessun'altra regola.

## Varianti (6, tutte e sole queste)
1. SPY, `S = 2,0%`, quota 100% del capitale.
2. SPY, `S = 1,5%`, quota 100%.
3. SPY, `S = 3,0%`, quota 100%.
4. QQQ, `S = 2,0%`, quota 100%.
5. SPY, `S = 2,0%`, quota 200% (leva 2, costo del prestito della leva a `DFF` + 1% sull'eccesso, ogni giorno di calendario sul valore preso a prestito per la sola mezz'ora: si conta un giorno).
6. SPY, `S = 2,0%`, **entrata solo se anche il volume della barra 15:00-15:29 è oltre 1,5 volte la mediana del volume della stessa fascia dei 20 giorni prima** (il volume dice che i fondi stanno già lavorando).
Perché 6: base (1), soglie (2, 3), Nasdaq (4), leva (5), filtro di volume (6). Nessuna soglia decisa dopo il calcolo. Il corto di un giorno sullo SPY non ha costo del prestito (1 giorno, 1% annuo circa 0,004%, si conta).

## Costi
SPY e QQQ: 0,01% per lato (valore del brief), tassa SEC sulla vendita (lunga o corta), nessun'altra commissione; accanto, senza giudicare, 0,03% per lato (ordine a mercato a fine giornata nei giorni di volatilità). I giorni grandi hanno spread più larghi: **la prova 30** ha la misura dello scarto per momento della giornata; se ha celle per le 15:30 nei giorni sopra l'1,5% si usa come colonna accanto.

## Confronto con il tenere lo stesso titolo
Base principale: **lo SPY (o il QQQ per la 4) tenuto nella stessa mezz'ora degli stessi giorni, sempre lungo** (la strategia lunga/corta deve batterlo con probabilità almeno 0,80, ovvio nei giorni di ribasso: lo si scrive). Secondo confronto: lo stesso segnale al **contrario** (nel senso opposto a `r15`), scritto accanto: se il contrario guadagna lo stesso, il segno non è quello dei fondi.

## L'esame (2016-2024)
`stock/ricerca/prova_001/esame.py`: Sharpe netto sul calendario di tutti i giorni (giorni senza posizione a zero), t robusto da 3, **settimane efficaci** (pochi giorni con posizione), probabilità almeno 0,80 con sconto **N = 9** (6 varianti + le famiglie vicine 8, 14 e 19, una ciascuna); accanto, senza giudicare, N = 6 e N = 71. Ogni anno solare positivo (un anno con meno di 8 giorni di posizione lo dice senza giudicarlo); batte la base lunga con probabilità almeno 0,80. Accanto, senza giudicare: 2018, 2020, 2021, 2022; numero di giorni con posizione per anno e per segno; rendimento medio in punti base per giorno con posizione lordo e netto; correlazione con lo SPY; la serie del segno opposto.

## Cosa si consegna
`scarica.py` (minuti SPY e QQQ 2016-2024, solo i giorni con `|r15|` ≥ 1,5% si tengono in tabella oltre alla serie intera per i controlli), `prova.py`, `RISULTATI.md`, `varianti.csv` (6 righe), `risultati/controllo_dati.md` (elenco dei giorni con posizione, `r15`, ora della barra, ritorno 15:30-15:59), test (`r15` senza la barra delle 15:30 in poi; ordine all'apertura della barra delle 15:30 e uscita alla chiusura delle 15:59; mezze sedute escluse; una posizione per giorno; il segno opposto è davvero l'opposto).
