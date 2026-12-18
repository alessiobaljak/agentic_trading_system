# Prova 104: l'effetto Luna sullo SPY e sullo IWM (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Fonte: Dichev e Janes, «Lunar Cycle Effects in Stock Returns», Journal of Private Equity 2003 (rendimenti circa doppi nei 15 giorni attorno alla luna nuova, in 24 borse su 100 anni); Yuan, Zheng e Zhu, «Are Investors Moonstruck? Lunar Phases and Stock Returns», Journal of Empirical Finance 2006 (48 paesi, differenza 3-5 punti l'anno, non spiegata da altri effetti di calendario). Chi paga: nessun motivo di flusso chiaro (umore degli investitori, spiegazione debole): **rischio dichiarato, effetto probabilmente sparito dopo la pubblicazione**.
**Cercato nel registro** («luna», «lunare», Dichev, Yuan, «calendario»): nessuna prova la usa; le vicine sono i calendari 84, 88 e 102 (fine mese, vendi a maggio). Famiglia: «calendario lunare» (vicine 84, 88, 102). Idea di riserva del 18 dicembre.
**Guadagna anche quando lo SPY scende?** No nelle V1-V4 (lunghe o contanti); sì in parte nella V5 (lungo-corto).
Stima nostra, non misura: 1-2 punti l'anno oltre i contanti, probabilità 0,05 di passare l'esame; **guadagno atteso circa 0,1, ultimo in ordine** (si prova perché costa poco: nessun dato da scaricare).

## Dati
SPY `dati/SPY.csv`; IWM `dati/alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz`; contanti `dati/chiuso_fred_DTB3.csv`. Date delle lune nuove e piene: formula di Meeus («Astronomical Algorithms», cap. 49, in UTC), scritta nel codice, senza librerie né rete (precisione di minuti); il giorno di borsa è il giorno di New York dell'istante. Rendimenti totali con AdjClose. Solo 2016-2024 (`stock/VAULT.md`).

## Segnale e tempi
Solo calendario, nessun dato di mercato. Finestra A (Dichev e Janes) = dalla chiusura del 3° giorno di borsa **prima** della luna nuova alla chiusura del 3° giorno di borsa prima della luna piena (circa 15 giorni). Finestra B = il resto. Ordine di entrata e di uscita all'apertura del giorno dopo la chiusura indicata (date note da anni: nessuno sguardo avanti).

## Varianti (6, tutte e sole queste)
1. SPY nella finestra A, contanti nella B.
2. Il contrario della 1: SPY nella B, contanti nella A (direzione dichiarata prima).
3. SPY solo nei 7 giorni di borsa centrati sulla luna nuova (3 prima, il giorno, 3 dopo), contanti altrimenti (Yuan e altri).
4. Come la 1 con IWM.
5. Lungo-corto in pari: lungo SPY nella A, corto SPY nella B (prestito come nelle prove 83-84).
6. **Controllo a caso**: come la 1 con la fase del ciclo spostata a caso (stessa lunghezza del ciclo, 1.000 sfasamenti, seme 7); la 1 si confronta con la distribuzione.
Accanto, senza giudicare: SPY sempre tenuto, correlazione con SPY e con 102/88, anni 2018, 2020, 2022.

## Costi e esame
Costi come le prove 83-84 (commissione 0,05% a mercato, 0,02% con ordine limite, scarto di prezzo solo quando il peso cambia, come scritto lì per SPY e IWM). Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024; t robusto da 3; probabilità con sconto (N = 6; accanto N = 6 + vicine 84, 88, 102 e N = tutte) almeno 0,80; ogni anno solare positivo; batte lo SPY tenuto con probabilità almeno 0,80; la V1 sopra il 95° percentile del controllo. V1 e V2 sono una il contrario dell'altra: contano tutte e due.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: le date delle lune tornano con 5 lune nuove note (6/1/2000, 5/2/2000, 6/3/2000, 4/4/2000, 4/5/2000 UTC, tolleranza 1 ora; dal calendario astronomico); V2 è l'esatto contrario di V1; seme 7; nessun dato dal 2025.
