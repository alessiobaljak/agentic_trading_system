# Prova 101: tassi reali e dollaro decidono oro e mercati emergenti (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Fonte: Erb e Harvey, «The Golden Dilemma», Financial Analysts Journal 2013 (l'oro si muove con i tassi reali, non con l'inflazione); Barsky e Summers, «Gibson's Paradox and the Gold Standard», JPE 1988; Bruno e Shin, «Capital Flows and the Risk-Taking Channel of Monetary Policy», Journal of Monetary Economics 2015 (dollaro debole, credito facile ai paesi emergenti). Chi paga: chi tiene contanti o titoli reali quando il rendimento reale scende perde il costo opportunità e compra oro; chi si finanzia in dollari compra emergenti quando il dollaro cala. **Cercato nel registro** («oro», «tassi reali», «dollaro», «EEM», «emergenti», GLD): la 74 usa i tassi reali solo per valore contro crescita; la 80 usa le posizioni CFTC dell'oro; la 61 e la 73 la tendenza del prezzo dell'oro; **nessuna prova decide oro o emergenti dai tassi reali o dal dollaro**. Famiglia nuova: «tassi reali e dollaro su oro ed emergenti».
**Guadagna anche quando lo SPY scende?** Può: l'oro sale quando i tassi reali scendono, spesso nei ribassi; accanto si misura la correlazione con lo SPY, senza giudicare.
Stima nostra, non misura: 4-8 punti l'anno sul capitale intero, probabilità 0,12 di passare l'esame (il 2022 fu l'anno dei tassi reali in salita: regola fuori dall'oro); **guadagno atteso circa 0,7, primo in ordine**.

## Dati (verificati il 18 dicembre, nessun rendimento guardato)
FRED (`fredgraph.csv?id=`): DFII10 (tasso reale a 10 anni, dal 2003, aggiornato al 16 dicembre), DTWEXBGS (indice largo del dollaro, dal 2006, ultimo valore dell'11 dicembre). GLD `dati/p61_yahoo_GLD.csv` (controllo con `alpaca_GLD_1Day_2015-01-01_2024-12-31_all.csv.gz`), EEM `dati/alpaca_EEM_1Day_2015-01-01_2024-12-31_all.csv.gz`, contanti `dati/chiuso_fred_DTB3.csv`. Da scaricare: DFII10 e DTWEXBGS in `dati/p101_fred_*.csv` (solo fino al 31 dicembre 2024). Rendimenti totali con AdjClose.

## Segnale e tempi
Ultimo giorno di borsa del mese, dopo la chiusura. **Ritardo scritto prima**: il tasso reale usa il valore del giorno di borsa precedente; il dollaro usa l'ultimo valore con data almeno 7 giorni prima del segnale (l'indice si pubblica con ritardo, il lunedì per la settimana prima). Esecuzione all'apertura del giorno dopo. In posizione = 100% dello strumento, altrimenti 100% contanti. Variazione = valore (media degli ultimi 5 giorni) meno il valore di 63 o 126 giorni prima.

## Varianti (6, tutte e sole queste)
1. GLD se il tasso reale è sceso negli ultimi 63 giorni, contanti altrimenti.
2. Come la 1 con 126 giorni.
3. GLD se l'indice del dollaro è sceso negli ultimi 63 giorni.
4. GLD solo se **tutte e due** (tasso reale e dollaro in calo a 63 giorni).
5. EEM se l'indice del dollaro è sceso negli ultimi 63 giorni, contanti altrimenti.
6. **Controllo a caso**: come la 1 ma la sequenza dei mesi in posizione è sfasata (placebo): 1.000 sfasamenti casuali di almeno 6 mesi, seme 7; la 1 si confronta con la distribuzione.
Accanto, senza giudicare: GLD sempre tenuto, EEM sempre tenuto; correlazione con SPY e con le promosse 88 e 96; 2018, 2020, 2022; giorni in posizione.

## Costi e esame
Costi confermati dal proprietario: commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,01% su SPY e 0,02% sulle altre (GLD, EEM), solo quando la posizione cambia. Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024 soltanto (periodo chiuso, `stock/VAULT.md`); t robusto da 3; probabilità con sconto per il numero di versioni (N = 6 + famiglie vicine 61, 73, 74, 80; accanto N = 6 e N = tutte) almeno 0,80; ogni anno solare positivo; batte lo SPY tenuto (oltre i contanti, stessi giorni) con probabilità almeno 0,80; la V1 sopra il 95° percentile del controllo (V6). Regola delle promosse del 17 dicembre accanto (Sharpe oltre i contanti sopra lo SPY, 0,73).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: il segnale usa solo dati fino al ritardo scritto; la posizione entra all'apertura dopo; il seme è 7; nessun dato dal 2025.
