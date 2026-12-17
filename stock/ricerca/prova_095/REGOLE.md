# Prova 95: parità di rischio fra classi (azioni, titoli di Stato, oro, materie prime) (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Fonte: libreria del proprietario (n. 13 dell'immagine «20 strategie quant»); Qian, «Risk Parity Portfolios» (2005); Asness, Frazzini e Pedersen, «Leverage Aversion and Risk Parity», Financial Analysts Journal 2012. Chi paga: chi non può o non vuole usare la leva compra le classi rischiose e lascia care quelle tranquille (titoli di Stato); chi ha la leva incassa il premio. **Cercato nel registro** («parità», «risk parity», «TLT», «GLD», «DBC», «60/40»): nessuna prova mette insieme le quattro classi con pesi dal rischio; la 40 e la 88 usano IEF/TLT/GLD solo come rifugio o calendario; la 28 usa IEF/TLT come tendenza. Rischio principale: nel 2022 i titoli di Stato sono scesi insieme alle azioni (correlazione positiva) e la parità di rischio perde proprio lì; inoltre il 2016-2024 fu un periodo da azioni: un portafoglio a leva che rende meno dello SPY non lo batte. Stima nostra: guadagno atteso circa 0,15 (probabilità 0,10 di battere lo SPY; più probabile uno Sharpe più alto con rendimento più basso).

## Dati (già in casa)
SPY `dati/SPY.csv`; TLT `dati/p61_yahoo_TLT.csv`; IEF `dati/p28_yahoo_IEF.csv`; DBC `dati/p61_yahoo_DBC.csv`; GLD e TIP `dati/alpaca_GLD_1Day_2015-01-01_2024-12-31_all.csv.gz` e la gemella TIP. Rendimenti totali con `AdjClose` (dividendi inclusi). Contanti: tasso a 3 mesi FRED (`dati/chiuso_fred_DTB3.csv`, `contanti.contanti_giornalieri`). Da scaricare: niente. Il periodo parte dal 2016 con almeno 252 giorni di storia prima.

## Segnale e tempi
Ultimo giorno di borsa del mese, dopo la chiusura: volatilità di ogni classe sugli ultimi 63 giorni (V1, V3-V6) o matrice di covarianza a 252 giorni (V2). Pesi inversi alla volatilità, somma 1. Esecuzione all'apertura del giorno dopo. Leva L = volatilità dello SPY a 63 giorni / volatilità del portafoglio senza leva (tetto 3,0, minimo 0,5), così il portafoglio ha la volatilità dello SPY. Costo della leva: (L − 1) volte il tasso dei contanti **più 0,5% l'anno di spread** (scritto prima), ogni giorno.

## Varianti (6, tutte e sole queste)
1. SPY, TLT, GLD, DBC, pesi inversi alla volatilità, leva alla volatilità dello SPY.
2. Come la 1 con parità di rischio vera (contributi uguali al rischio, covarianza a 252 giorni).
3. Come la 1 con IEF al posto di TLT (meno durata).
4. Come la 1 con IEF e TIP insieme al posto di TLT (cinque classi).
5. Come la 1 **senza leva** (si giudica per Sharpe oltre i contanti).
6. **Controllo a caso**: come la 1 ma i pesi sono assegnati alle classi a caso ogni mese (1.000 estrazioni, seme 7, stessa somma e stessa leva); la 1 si confronta con la distribuzione.
Accanto, senza giudicare: 60/40 (SPY/IEF) e SPY con la stessa volatilità; correlazione SPY-TLT per anno; 2018, 2020, 2022.

## Costi e esame
Costi confermati dal proprietario: commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,01% su SPY e 0,02% sulle altre, solo quando il peso cambia (ribilancio mensile e leva ogni mese). Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024 soltanto (periodo chiuso, `stock/VAULT.md`); t robusto da 3; probabilità con sconto per il numero di versioni (N = 6 + famiglie vicine 28, 40, 88; accanto N = 6 e N = tutte) almeno 0,80; ogni anno solare positivo; batte lo SPY tenuto con probabilità almeno 0,80 (il 60/40 è confronto accanto); la V1 sopra il 95° percentile del controllo (V6).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: i pesi del mese usano solo dati fino all'ultima chiusura; la leva costa il tasso più lo spread; il seme del controllo è 7; nessun dato dal 2025.
