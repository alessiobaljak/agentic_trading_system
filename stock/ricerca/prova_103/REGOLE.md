# Prova 103: la pendenza della curva dei tassi decide la durata dei titoli di Stato (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Fonte: Fama e Bliss, «The Information in Long-Maturity Forward Rates», American Economic Review 1987; Cochrane e Piazzesi, «Bond Risk Premia», AER 2005 (la forma della curva prevede i rendimenti in eccesso dei titoli lunghi); Koijen, Moskowitz, Pedersen e Vrugt, «Carry», Journal of Financial Economics 2018. Chi paga: chi vuole tassi sicuri (banche, assicurazioni, banche centrali) accetta di pagare un premio per i titoli lunghi quando la curva è ripida. **Cercato nel registro** («curva», «pendenza», «TLT», «IEF», «premio a termine»): la 88 usa IEF solo a fine mese; la 28, 61 e 73 la tendenza del prezzo; la 95 la parità di rischio; la 40 e la 96 TLT come rifugio; **nessuna decide la durata dalla pendenza della curva**. Famiglia nuova: «pendenza e premio a termine».
**Guadagna anche quando lo SPY scende?** Può (V4, curva invertita, preludio di recessione e di tassi in calo); accanto si misura la correlazione con lo SPY. Rischio dichiarato: il 2022 (tassi su di colpo con curva ancora ripida) è l'anno che può far cadere la V1.
Stima nostra, non misura: 3-4 punti l'anno oltre i contanti, probabilità 0,10 di passare l'esame; **guadagno atteso circa 0,35, terzo in ordine**.

## Dati (verificati il 18 dicembre, nessun rendimento guardato)
FRED: T10Y3M (dal 1982), DGS30 e DGS2 (dal 1977 e 1976), DGS10, tutti aggiornati al 16-17 dicembre. Da scaricare in `dati/p103_fred_*.csv` (solo fino al 31 dicembre 2024). TLT `dati/p61_yahoo_TLT.csv`, IEF `dati/p28_yahoo_IEF.csv`, contanti `dati/chiuso_fred_DTB3.csv`. Rendimenti totali con AdjClose.

## Segnale e tempi
Ultimo giorno di borsa del mese, dopo la chiusura; la pendenza usa il valore del giorno di borsa **precedente** (ritardo di un giorno scritto prima: FRED pubblica a fine giornata). Soglia: la mediana della pendenza nei 1.000 giorni **prima** (finestra che scorre, niente dati del futuro). Esecuzione all'apertura del giorno dopo. In posizione = 100% dello strumento, altrimenti 100% contanti. Prima del 2016 si tengono 1.000 giorni di storia.

## Varianti (6, tutte e sole queste)
1. TLT se la pendenza (T10Y3M) è sopra la sua mediana mobile, contanti altrimenti.
2. Come la 1 con IEF.
3. Come la 1 con la pendenza lunga (DGS30 meno DGS2).
4. **Il contrario della 1** (direzione scelta prima e dichiarata): TLT quando la pendenza è sotto la mediana.
5. Quota continua: peso di TLT = rango percentile della pendenza nei 1.000 giorni (da 0 a 1), il resto contanti.
6. **Controllo a caso**: come la 1 ma la sequenza dei mesi in posizione è sfasata (placebo): 1.000 sfasamenti casuali di almeno 6 mesi, seme 7; la 1 si confronta con la distribuzione.
Accanto, senza giudicare: TLT e IEF sempre tenuti; correlazione con SPY, con le promosse 88 e 96, e di una miscela 50% SPY + 50% V1 (e V4) per la regola delle compagne; 2018, 2020, 2022.

## Costi e esame
Costi confermati dal proprietario: commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,02% su TLT e IEF, solo quando il peso cambia. Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024 soltanto (`stock/VAULT.md`); t robusto da 3; probabilità con sconto (N = 6 + famiglie vicine 28, 61, 88, 95; accanto N = 6 e N = tutte) almeno 0,80; ogni anno solare positivo; batte lo SPY tenuto con probabilità almeno 0,80; la V1 sopra il 95° percentile del controllo (V6). Poiché la V4 è il contrario della V1, i giudizi contano **tutte e due** nelle versioni (N = 6).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: la pendenza usa il giorno precedente; la soglia usa solo i 1.000 giorni prima; la V4 è l'esatto contrario della V1; il seme è 7; nessun dato dal 2025.
