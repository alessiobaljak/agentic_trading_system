# Prova 116: ambiguità trovate nella verifica (20 dicembre 2026). Nessun calcolo eseguito.

## Che cambia i risultati (bloccante, solo per la variante 4)
**Variante 4 «Lungo-corto»**: il testo dice «come la 3; in più SPY corto al 100% quando G20 e D20 insieme (luci rosse piene); mai contanti negli altri giorni (lungo)».
Le due frasi non si accordano per i giorni con G20 e DIX fra il 20° e il 50° percentile (G20 vero, D50 falso, D20 falso):
* Lettura A («come la 3»): quei giorni restano contanti, come nella variante 3; corto solo con G20 e D20; lungo tutti gli altri giorni.
* Lettura B («mai contanti»): quei giorni sono lungo; la variante 4 è solo «lungo, tranne corto con G20 e D20», e «come la 3» non dice più niente.
D20 è dentro «non D50», quindi i giorni in disputa sono quelli di G20 non D50 e non D20: tolti dai contanti o no cambiano Sharpe, discesa e anni negativi della variante 4.
Per decidere: scrivere nelle regole la tabella dei tre casi (G20 e D20; G20, non D50, non D20; tutti gli altri). Le altre sette varianti non dipendono da questo punto.

## Scelte minori (non cambiano l'esito in modo da fermare; le scriverei in fondo a RISULTATI.md)
* Prezzi: le regole dicono barre Alpaca, il brief dice Yahoo; userei `stock/ricerca/dati/SPY.csv` (Yahoo) come le prove 96 e simili.
* Percentile: «sopra/sotto» stretto, percentile lineare di numpy sui 504 valori precedenti, righe del file DIX come giorni di borsa (controllate prima contro il calendario).
* Dimensionamento: riequilibrio al bersaglio ogni apertura con costo sul solo scambio; per V5 e V6 questo include il piccolo riequilibrio di ogni giorno.
* «N = tutte» e «N = 6 più vicine» (12): V presa dai soli Sharpe delle sei candidate; il numero di tutte le prove dal registro non lo leggo (lo darebbe la sessione principale).
* Accanto: la luce della prova 113-V1 non c'è nella cartella (nessuna `prova_113`); la 96-V4 sì, la leggerei solo per la colonna delle posizioni.
* I dati DIX sono già scaricati in `dati/DIX_raw.csv` (data in `dati/scarico.txt`, cartella ignorata da git); contengono righe fino al 18 dicembre 2026: si taglia con `vault.taglia` al caricamento, subito.
