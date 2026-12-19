# Prova 108: la rotazione con la leva (SPY sopra la media a 200 giorni = fondo a leva, sotto = contanti), regole scritte prima del calcolo, 19 dicembre 2026

## Perché
Fonti: Gayed e Bilello, «Leverage for the Long Run: A Systematic Approach to Managing Risk and Magnifying Returns in Stocks» (marzo 2016, SSRN, premio Charles H. Dow 2016; sintesi lette: CXO Advisory e QuantConnect «Leveraged ETFs with Systematic Risk Management», lo studio intero non è stato letto): quando l'indice sta sopra la media a 200 giorni si tiene l'indice con leva 1,25, 2 o 3 volte, sotto si va nei buoni del Tesoro; circa 5 cambi l'anno. Discussioni di trader: Bogleheads («Hedgefundie's excellent adventure», 2019, fondi a leva 3x con titoli di Stato) e la comunità dei fondi a leva (r/LETFs). Video (titolo, non ascoltato per intero, i guadagni dichiarati non contano): «Can You Time Leveraged ETFs? I Tested 4 Rules on the TQQQ», https://www.youtube.com/watch?v=aVRDVXtBUmg; «S&P500 2X Leveraged ETF (SSO) - Best Strategy of Buy And Hold (Backtesting)», https://www.youtube.com/watch?v=5mkSucJbY0w (autori e date da verificare).
Chi paga dall'altra parte: chi vende il rischio ai fondi a leva (finanziamento dei contratti) e chi tiene fermo; il filtro serve a stare fuori nelle discese lunghe, dove la leva fa più danno (decadimento quotidiano e perdite a catena).
**Cercato nel registro** («leva», «TQQQ», «SSO», «200 giorni», «Gayed», «Faber», «tendenza nel tempo», prove 28, 43, 60, 68, 69, 75, 106): la 28 (B) prova lo SPY sopra la media senza leva (1996-2024, nessuna candidata, minimo 3 anni negativi); la 60 dosa la leva dalla volatilità (non dalla tendenza, leva simulata con prestito, 2016-2024: nessuna passa); la 43, 68 e 69 usano i fondi a leva in altri modi. **Nessuna usa i fondi a leva veri con il filtro a 200 giorni e i titoli di Stato come rifugio.** Sostanziale rispetto alla 28: la leva vera (costo di gestione e rendimento dei contratti già dentro il prezzo del fondo, decadimento incluso) e il rifugio; il segnale è lo stesso della 28 (resta una vicina, dichiarata).
**Guadagna anche quando lo SPY scende?** Sta fuori (contanti o IEF) dopo il segnale; la leva peggiora le discese prima del segnale (2018, febbraio 2018, dicembre 2018): rischio dichiarato, «ogni anno positivo» è la parte più dura.
Stima nostra, non misura: se regge 12-20% l'anno oltre i contanti con leva 2, probabilità 0,05 (la 28 e la 75 dicono che le regole di tendenza sullo SPY faticano nel 2016-2024); **guadagno atteso circa 0,8**.

## Dati e data di uscita
SPY: `dati/SPY.csv` (Yahoo, dal 1993, AdjClose). Fondi: SSO (SPY 2x, dal giugno 2006), SPXL (SPY 3x, dal novembre 2008) da Yahoo con `dati_comuni.giornalieri_yahoo` (prezzi non aggiustati e aggiustati, AdjOpen = Open × AdjClose / Close); IEF e contanti come nella prova 28 e `contanti_giornalieri`. Il controllo UPRO c'è in `dati/alpaca_UPRO_1Day_2016-01-01_2024-12-31_all.csv.gz` (si confronta con SPXL, non si usa per giudicare). I prezzi del giorno t escono alla chiusura di t. Tutto passa da `vault.taglia`: nessun dato dal 2 gennaio 2025. Il costo di gestione e il finanziamento dei fondi sono già nel prezzo: non si aggiungono.

## Segnale e tempi
Stato alla chiusura del giorno t: ACCESO se AdjClose di SPY > media semplice delle ultime 200 AdjClose di SPY (comprese t); SPY AdjClose = rendimento totale. Ordine di cambio **all'apertura di t+1** (la posizione vecchia guadagna da chiusura t ad apertura t+1, la nuova da apertura t+1 a chiusura t+1, poi chiusura-chiusura). Un cambio sono due gambe (vendita e acquisto), costo sul valore di ciascuna.

## Varianti (7, tutte e sole queste)
1. SSO se ACCESO, contanti altrimenti (la regola dello studio con leva 2).
2. SPXL (leva 3) se ACCESO, contanti altrimenti.
3. SSO se ACCESO, IEF altrimenti.
4. SPXL se ACCESO, IEF altrimenti.
5. SSO con banda: si entra se AdjClose > media × 1,01 e si esce se < media × 0,99 (resta nello stato di prima nel mezzo); contanti fuori.
6. SPY senza leva se ACCESO, contanti altrimenti (misura quanto aggiunge la leva; vicina della prova 28).
7. **Controllo a caso**: come la 1 con la sequenza dello stato ACCESO sfasata (1.000 sfasamenti di almeno 126 giorni, seme 108; V1 deve stare sopra il 95° percentile dei suoi Sharpe).
Accanto, senza giudicare: SSO e SPXL sempre tenuti, SPY tenuto, numero di cambi l'anno, correlazione con SPY, anni 2018, 2020, 2022; lo stesso calcolo della V1 e della V2 su **2007-2015 (V1) e 2009-2015 (V2)** come seconda storia (comprende il 2008, il 2011 e il 2015), solo riportata e non usata per scegliere.

## Costi
Commissione 0,05% a mercato (0,02% con ordine limite) per gamba; scarto 0,01% su SPY e IEF e 0,02% su SSO e SPXL; niente prestito (solo lunghi). Sensibilità, non contata come variante: scarto raddoppiato.

## Esame
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; giudizio 2016-2024 (dati 2015 solo per la media); t robusto da 3; probabilità non fortuna con sconto (N = 7; accanto N = 7 + vicine 28, 60 e 61, e N = tutte) almeno 0,80; **ogni anno positivo**; batte lo SPY tenuto con probabilità almeno 0,80 (scritto anche il confronto con il fondo sempre tenuto). Promozione: Sharpe oltre i contanti più alto dello SPY (0,73) nel 2016-2024 e nel 2025-2026 (0,46), rendimento positivo in entrambi; il 2025-2026 si apre una volta sola per chi passa (`stock/ricerca/vault.py`).
**Non passa** se: un anno non positivo; t robusto sotto 3; Sharpe oltre i contanti sotto 0,73 (anche solo la V1); V1 sotto il 95° percentile del controllo; V6 (senza leva) fa meglio della V1 per Sharpe (la leva non aggiunge); i cambi l'anno sono più di 12 (il segnale è troppo nervoso per i costi).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (7 righe, solo aggiunta), test: lo stato usa solo dati fino alla chiusura di t; il cambio avviene all'apertura di t+1; nessun dato dal 2025; seme 108; la banda della V5 non guarda il futuro; SPXL e UPRO coincidono per correlazione sopra 0,99 nei rendimenti giornalieri.
