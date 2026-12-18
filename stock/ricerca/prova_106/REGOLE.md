# Prova 106: azioni a pesi uguali contro indice a capitalizzazione (RSP contro SPY), quale tenere (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Fonte: DeMiguel, Garlappi e Uppal, «Optimal Versus Naive Diversification», Review of Financial Studies 2009 (il peso uguale batte spesso i pesi ottimali); Plyakha, Uppal e Vilkov, «Why Does an Equal-Weighted Portfolio Outperform Value- and Price-Weighted Portfolios?», 2014 (il peso uguale inclina verso titoli piccoli e di valore e ribilancia: premio medio ma anni lunghi di ritardo, come 2023, quando i 7 titoli grandi hanno guidato lo SPY). Chi paga: chi segue l'indice per capitalizzazione compra di più i titoli già saliti; la scelta fra i due dipende da quanto è concentrato il mercato.
**Cercato nel registro** («RSP», «pesi uguali», «ampiezza», «concentrazione», 31, 55): la 31 usa RSP solo come confronto di dati; la 55 l'ampiezza per decidere solo lo SPY. **Nessuna prova sceglie fra RSP e SPY né le mette una contro l'altra.** Famiglia nuova: «pesi uguali contro capitalizzazione». Idea di riserva del 18 dicembre.
**Guadagna anche quando lo SPY scende?** Solo V4 (lungo-corto) e V5 (contanti); le altre sono quasi lo SPY (correlazione 0,95-0,99 con RSP, `METODO_REVISIONE.md` riga 31): **rischio dichiarato, la differenza è piccola e il guadagno si misura sulla differenza**.
Stima nostra, non misura: 1-3 punti l'anno oltre lo SPY, probabilità 0,08; **guadagno atteso circa 0,15**.

## Dati
RSP `dati/alpaca_RSP_1Day_2016-01-01_2024-12-31_all.csv.gz`, SPY `dati/SPY.csv`, contanti `dati/chiuso_fred_DTB3.csv`. Se Yahoo risponde (senza 429) si controlla RSP anche lì; altrimenti restano le copie. Rendimenti totali con AdjClose. Prima del 2016 si tengono i dati dal 2015 solo per le finestre (non per i giudizi).

## Segnale e tempi
Ultimo giorno di borsa del mese, dopo la chiusura; differenza D = rendimento totale RSP − SPY sulla finestra, fino a quella chiusura. Esecuzione all'apertura del giorno dopo; il cambio fra RSP e SPY è un solo ordine (due gambe) e il costo si paga solo quando il peso cambia.

## Varianti (6, tutte e sole queste)
1. Tendenza relativa 12 mesi: RSP se D > 0, altrimenti SPY (sempre 100% investito).
2. Come la 1 con 6 mesi.
3. **Il contrario della 1** (ritorno alla media, direzione dichiarata): SPY se D > 0, altrimenti RSP.
4. Lungo-corto in pari: se D (12 mesi) > 0 lungo RSP e corto SPY, altrimenti lungo SPY e corto RSP (prestito come le prove 83-84); misura la differenza pura.
5. RSP se lo SPY è sopra la media a 200 giorni, contanti altrimenti (qui si sceglie lo strumento; l'ampiezza della 55 non c'entra).
6. **Controllo a caso**: come la 1 con la sequenza dei mesi sfasata (1.000 sfasamenti di almeno 6 mesi, seme 7).
Accanto, senza giudicare: RSP sempre tenuto, SPY sempre tenuto, correlazione di ogni variante con SPY, anni 2018, 2020, 2022, 2023.

## Costi e esame
Commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,01% su SPY e 0,02% su RSP, solo quando il peso cambia. Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024; t robusto da 3; probabilità con sconto (N = 6; accanto N = 6 + vicine 55 e 31 e N = tutte) almeno 0,80; ogni anno positivo; **batte lo SPY tenuto** con probabilità almeno 0,80 (scritto anche il confronto con RSP tenuto); V1 sopra il 95° percentile del controllo. V1 e V3 contano tutte e due.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: D usa solo dati fino alla chiusura del segnale; V3 contrario di V1; seme 7; nessun dato dal 2025.
