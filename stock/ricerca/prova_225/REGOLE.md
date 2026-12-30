# Prova 225: la salita prima della data di decisione dell'autorità dei farmaci americana (PDUFA)
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e fonti
Una società che aspetta il sì o il no sul suo farmaco ha una data pubblica, annunciata mesi prima. Prima della data arrivano compratori attirati dalla scommessa e dall'attenzione; chi vende prima della data incassa quella
domanda senza correre il rischio della decisione. Paga chi compra tardi. Fonti: video dei trader sulla «PDUFA run-up» (per esempio «How to Trade PDUFA Run Up Stocks?», youtube.com/watch?v=-KSwvYzLK3I, autore e data
da annotare); studio a eventi pubblico github.com/rgosmano/biotech-event-study e github.com/lukahere007/biotech-fda-event-study (non sottoposti a revisione fra pari: i loro numeri sono piccoli e incerti, qui non fanno prova).

## Dato e disponibilità
* Depositi 8-K con i comunicati allegati, ricerca a testo intero della SEC (efts.sec.gov), gratis. Controllato il 30 dicembre: «PDUFA goal date» 37-77 documenti l'anno (2016-2024), «PDUFA target action date» 59 nel 2018
  e 103 nel 2022. Sono documenti, non eventi: gli eventi unici vanno contati. Sotto 150 eventi buoni in tutto la prova si ferma («non misurabile»).
* La data si legge dal testo vicino a «PDUFA» / «goal date» / «target action date». Controllo a mano di 40 date prese a caso: sotto 36 giuste ci si ferma. Date date solo a trimestre: scartate.
* Società dai depositi (`legame.py`), prezzi Alpaca dal 2016 anche delle uscite (`simboli.py`, `rettifiche.py`, barre a volume zero tolte). XBI e SPY: totale da Yahoo (XBI controllato: 2015-2024).

## Universo
Società con un 8-K che dà una data PDUFA; prezzo almeno 2 $ e scambi medi (mediana 20 sedute) almeno 2 milioni di dollari il giorno prima dell'entrata.

## Segnale e ora
Noto all'ora di accettazione del deposito. Se la data è rinviata (nuovo comunicato) vale l'ultima nota in quel giorno.

## Entrata, uscita, quote, spese
* Entrata: all'apertura di 30 sedute prima della data; se l'annuncio arriva dopo, alla prima apertura dopo l'annuncio, purché manchino almeno 10 sedute.
* Uscita: alla chiusura della seconda seduta prima della data. Se la decisione esce prima (8-K), all'apertura dopo.
* Conto 10.000 $. Ogni posizione 10% del conto, al massimo 10 insieme (oltre: si saltano, in ordine di arrivo); contro ogni posizione, XBI venduto per lo stesso valore. Il resto in contanti a interesse.
* Spese: `stock/README.md`: 0,05% per lato sulle azioni, 0,02% su XBI e SPY, tasse SEC e FINRA, prestito XBI 3%, margine dei corti, nessun ricavato dei corti contro il debito. Azioni intere sul corto.

## Versioni (tre; fissata V1)
* **V1 (fissata)**: 30 sedute, coperta con XBI.
* V2: 10 sedute prima, stessa uscita, coperta.
* V3: V1 ma la posizione prende il posto di SPY (base 100% SPY, nessuna vendita allo scoperto).

## Lettura scritta prima (sulla V1, 2016-2024)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni, con discesa non peggiore.
2. Probabilità di battere lo SPY almeno 0,80 nelle due misure (Sharpe sopra lo SPY; serie differenza), con `prova_001/esame.py` (`contanti=`, `sharpe_versioni=` e `n_versioni=3`, solo queste).
3. Segnale rimescolato: 100 giri con le stesse società e una data finta presa a caso (almeno 60 sedute lontana da ogni data vera): il criterio passa al massimo in 5.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

## Nel 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice. Rende più dello SPY con discesa non superiore; netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
La salita è già nel prezzo; una o due decisioni anticipate o aumenti di capitale durante la tenuta; prestito e spese; eventi troppo pochi o date lette male.
