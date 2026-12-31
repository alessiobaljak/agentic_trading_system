# Prova 278: uscire dalla borsa solo quando disoccupazione e prezzo peggiorano insieme
Regole scritte il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato. Nessuna prova trovata per nome (disoccupazione, Sahm, Keller, Philosophical, recessione). Parenti per meccanismo (regime dello SPY con dati dell'economia): 53, 75, 105; qui il dato è la disoccupazione, com'era pubblicata quel giorno.

## Perché dovrebbe funzionare
I grandi ribassi lunghi arrivano quasi sempre con una recessione. Il filtro del solo prezzo esce anche nei falsi allarmi; chiedendo insieme disoccupazione in salita si esce solo quando i licenziamenti sono veri, e chi è costretto a vendere (chi perde il lavoro, chi ha debiti) deve ancora farlo.

Fonti:
* «Philosophical Economics» (autore sotto pseudonimo), «In Search of the Perfect Recession Indicator», 2016.
* W. J. Keller, «Growth-Trend Timing and 60-40 Variations: Lethargic Asset Allocation», SSRN, dicembre 2019; riassunto: https://www.cxoadvisory.com/equity-premium/optimizing-the-combination-of-economic-growth-and-price-trends/

## Dato
* Disoccupazione americana (UNRATE) **com'era pubblicata a ogni data** (archivio delle versioni, ALFRED): `https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=UNRATE&cosd=...&vintage_date=AAAA-MM-GG`. Provato il 31 dicembre 2026: risponde, gratuito, senza chiave (vintage del 8 maggio 2020: aprile 2020 = 14,7).
* SPY con i dividendi da `stock/ricerca/dati/SPY.csv` (dal 1993); contanti da `stock/ricerca/contanti.py`; IEF rettificato da Yahoo o dal file già in `stock/ricerca/dati/`.

## Segnale e ora in cui è noto
Alla chiusura dell'ultimo giorno di borsa di ogni mese:
* **lavoro cattivo**: l'ultimo valore di UNRATE pubblicato entro quel giorno è strettamente sopra la media degli ultimi 12 valori della stessa versione;
* **prezzo cattivo**: la chiusura con i dividendi dello SPY è strettamente sotto la media delle ultime 10 chiusure di fine mese.
Stato «difesa» solo se sono cattivi tutti e due; altrimenti «borsa».
Valori vicini alla soglia: nessun margine, vale il confronto stretto con i numeri pubblicati (un decimale). Si elencano i mesi con distanza sotto 0,1 punti (lavoro) o sotto lo 0,5% (prezzo); non si cambia niente.
La media dei 12 valori si prende sulla versione di quel giorno. Se un mese non è stato pubblicato (salto per chiusura del governo), valgono gli ultimi 12 pubblicati.

## Entrata, uscita, quote, spese
Il cambio si esegue all'apertura del primo giorno di borsa del mese dopo. Conto da 10.000 $, tutto in una posizione. Scarto 0,02% per lato su SPY e IEF, tasse sulle vendite, dividendi. Per il corto: prestito 3% l'anno, dividendi pagati, controllo del margine di `stock/README.md`.

## Versioni (tre, nessun'altra)
* **V1, fissata**: «borsa» = SPY; «difesa» = contanti agli interessi.
* **V2**: «difesa» = IEF.
* **V3**: «difesa» = SPY venduto allo scoperto per il 100% del conto (guadagna se la borsa scende); il ricavato non rende niente.

## Lettura scritta prima (V1), sul 2016-2024
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa massima non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80: Sharpe sopra quello dello SPY, e serie differenza V1 meno SPY con lo sconto per le 3 versioni.
3. Segnale rimescolato: 1.000 calendari ottenuti facendo scorrere in tondo la serie degli stati di un numero di mesi a caso (stesso numero e durata delle uscite). Il criterio 1 passa al massimo in 5 giri su 100.
4. Esame intero: `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` (le tre), `n_versioni=3`, giudizio di `stock/ricerca/giudizio.py`: al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Solo come informazione, fuori dal giudizio: la stessa V1 dal 1994 al 2015 (mai per cambiare regole o versione), con la data in cui scatta ogni uscita.

## Periodo chiuso
Solo se passano lettura, esame e revisione. Stesso codice. Passa se netto positivo, più dello SPY degli stessi giorni con discesa non peggiore, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire, e stima onesta
Nel 2016-2024 c'è una sola recessione, breve (2020): il segnale esce tardi e rientra tardi. Nel 2018 e nel 2022 la disoccupazione scendeva, quindi la regola resta nella borsa in due anni in cui lo SPY ha perso: l'esame intero, che ammette un solo anno in perdita, è quasi certamente non superabile da V1 e V2.
Probabilità di battere il criterio del proprietario circa 0,15; di passare anche l'esame intero meno di 0,01. Guadagno atteso sopra lo SPY: circa zero sul 2016-2024; il suo valore, se c'è, è nelle recessioni lunghe (2001, 2008), che stanno fuori dal periodo dell'esame.
La si scrive lo stesso perché la fonte è seria, il dato non era mai stato usato e la prova costa poco (decisione del proprietario per le azioni: nessuna idea si scarta con una stima).

## Cosa si consegna
`AMBIGUITA.md`, codice, `varianti.csv`, `RISULTATI` con lettura, esame intero e tabella delle versioni contro lo SPY.
