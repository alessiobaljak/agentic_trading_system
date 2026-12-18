# Prova 102: «vendi a maggio» come rotazione dei settori (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Fonte: Bouman e Jacobsen, «The Halloween Indicator, "Sell in May and Go Away": Another Puzzle», American Economic Review 2002 (da novembre ad aprile i rendimenti sono molto più alti, in 36 paesi su 37); Jacobsen e Visaltanachoti, «The Halloween Effect in U.S. Sectors», Financial Review 2009 (l'effetto sta nei settori ciclici, non nei difensivi); Jacobsen e Zhang, «Are Monthly Seasonals Real? A Three Century Perspective», Review of Finance 2018. Chi paga: i gestori che riducono il rischio d'estate (ferie, liquidità) e ricomprano in autunno; il motivo economico regge solo se il premio sta nei settori ciclici. **Cercato nel registro** («maggio», «Halloween», «stagional», XLP, XLU, XLY): le prove 2, 20, 45, 85 e 86 usano il calendario del mese o le feste; **nessuna usa la stagione di sei mesi né i settori ciclici contro difensivi**. Famiglia nuova: «stagione di sei mesi».
**Guadagna anche quando lo SPY scende?** V3 e V4 in parte: d'estate sono in difensivi (V4 corta sui ciclici). Rischio dichiarato: nel 2016-2024 ci sono solo 9 stagioni; lo studio del 2018 mostra l'effetto più debole dopo la pubblicazione.
Stima nostra, non misura: 3-6 punti l'anno oltre i contanti, probabilità 0,10 di passare l'esame; **guadagno atteso circa 0,5, secondo in ordine**.

## Dati (già in casa)
SPY `dati/SPY.csv`; settori Alpaca `dati/alpaca_<SIMBOLO>_1Day_2015-01-01_2024-12-31_all.csv.gz`: ciclici XLY, XLI, XLB; difensivi XLP, XLV, XLU (tutti presenti, verificati il 18 dicembre); IEF `dati/p28_yahoo_IEF.csv`; contanti `dati/chiuso_fred_DTB3.csv`. Da scaricare: niente. Rendimenti totali con AdjClose.

## Segnale e tempi
Solo calendario, nessun dato di mercato. Inverno = dal primo giorno di borsa di novembre all'ultimo di aprile; estate = dal primo giorno di borsa di maggio all'ultimo di ottobre. Il cambio si ordina all'apertura del primo giorno della nuova stagione (la data è nota da anni: nessuno sguardo avanti). Settori a pesi uguali dentro il gruppo.

## Varianti (6, tutte e sole queste)
1. SPY d'inverno, contanti d'estate.
2. SPY d'inverno, IEF d'estate.
3. Ciclici (XLY, XLI, XLB) d'inverno, difensivi (XLP, XLV, XLU) d'estate, sempre investito.
4. Lungo-corto in pari di dollari: d'inverno lunghi i ciclici e corti i difensivi, d'estate il contrario; costo del prestito 0,3% l'anno sul lato corto (scritto prima; ETF liquidi); accanto si scrive la beta verso lo SPY.
5. SPY d'inverno, difensivi d'estate.
6. **Controllo a caso**: tutti i **924 calendari** di 6 mesi su 12 (ogni scelta di sei mesi dell'anno, nessun seme: sono tutti), applicati come nella 1; la 1 si confronta con la distribuzione (il suo rango).
Accanto, senza giudicare: ogni stagione una per una (9 inverni), correlazione con SPY e con la 20; 2018, 2020, 2022.

## Costi e esame
Costi confermati dal proprietario: commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,01% su SPY e 0,02% sulle altre, solo ai due cambi dell'anno (nelle V3 e V4 anche la quota corta). Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024 soltanto (`stock/VAULT.md`); t robusto da 3; probabilità con sconto (N = 6 + famiglie vicine 20, 85, 86; accanto N = 6 e N = tutte) almeno 0,80; ogni anno solare positivo (oltre i contanti); batte lo SPY tenuto con probabilità almeno 0,80; la V1 nel 5% più alto dei 924 calendari.

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: le date del cambio sono primo di novembre e primo di maggio; i 924 calendari sono tutti e distinti; il costo del prestito è 0,3%; nessun dato dal 2025.
