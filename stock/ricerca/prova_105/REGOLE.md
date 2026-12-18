# Prova 105: il petrolio anticipa le azioni (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Fonte: Driesprong, Jacobsen e Maat, «Striking Oil: Another Puzzle?», Journal of Financial Economics 2008 (un aumento del prezzo del petrolio prevede rendimenti più bassi delle azioni il mese dopo, in 18 su 18 borse; la borsa reagisce lenta). Chi paga: chi non aggiorna in fretta l'effetto del costo dell'energia sugli utili. **Rischio dichiarato**: dopo il 2008 l'effetto è più debole e nel 2016-2024 ci sono solo 108 mesi.
**Cercato nel registro** («petrolio», «WTI», «USO», «Driesprong», «XLE»): la 82 usa i settori XLE e XME (prezzi di azioni) per decidere lo SPY; la 80 le posizioni CFTC dei futures; **nessuna usa il prezzo del petrolio stesso** come segnale. Famiglia: «prezzo del petrolio come segnale» (vicine 82, 80). Idea di riserva del 18 dicembre.
**Guadagna anche quando lo SPY scende?** Può (petrolio in forte rialzo prima di cali: 2018, 2022); accanto si misura.
Stima nostra, non misura: 2-3 punti l'anno oltre i contanti, probabilità 0,08; **guadagno atteso circa 0,2**.

## Dati
FRED: DCOILWTICO (WTI, dal 1986) e DCOILBRENTEU (Brent, dal 1987), controllati il 18 dicembre (aggiornati al 15 dicembre), scaricati con curl senza «Mozilla/5.0» in `dati/p105_fred_*.csv`, solo fino al 31 dicembre 2024; i giorni con «.» sono mancanti (si usa l'ultimo valore valido, e prezzi ≤ 0, cioè 20 aprile 2020, contano come mancanti). SPY `dati/SPY.csv`, contanti `dati/chiuso_fred_DTB3.csv`. Se FRED non risponde si fermano (non si sostituiscono). AdjClose.

## Segnale e tempi
Ultimo giorno di borsa del mese, dopo la chiusura; il prezzo del petrolio usato è quello del giorno di borsa **precedente** (ritardo di un giorno, FRED pubblica a fine giornata). Variazione = prezzo di quel giorno / prezzo del corrispondente giorno del mese prima − 1. Ordine all'apertura del giorno dopo; in posizione 100% o contanti 100%.

## Varianti (6, tutte e sole queste)
1. SPY se la variazione mensile del WTI è ≤ 0, contanti altrimenti.
2. Come la 1 con il Brent.
3. Come la 1 con la variazione a 3 mesi del WTI.
4. **Il contrario della 1** (direzione dichiarata): SPY solo se il WTI è salito.
5. Quota continua: peso di SPY = 1 − rango percentile della variazione mensile del WTI nei 60 mesi prima (finestra che scorre, prima dei 60 mesi si tiene tutta la storia dal 1986), resto contanti.
6. **Controllo a caso**: come la 1 con la sequenza dei mesi in posizione sfasata (1.000 sfasamenti di almeno 6 mesi, seme 7).
Accanto, senza giudicare: SPY sempre tenuto, correlazione con SPY e con la 82, anni 2018, 2020, 2022; miscela 50% SPY + 50% V1 (regola delle compagne).

## Costi e esame
Commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,01% su SPY, solo quando il peso cambia. Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024; t robusto da 3; probabilità con sconto (N = 6; accanto N = 6 + vicine 80, 82 e N = tutte) almeno 0,80; ogni anno positivo; batte lo SPY tenuto con probabilità almeno 0,80; V1 sopra il 95° percentile del controllo. V1 e V4 contano tutte e due.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: ritardo di un giorno; i prezzi ≤ 0 sono mancanti; V4 contrario di V1; la finestra dei 60 mesi usa solo il passato; seme 7; nessun dato dal 2025.
