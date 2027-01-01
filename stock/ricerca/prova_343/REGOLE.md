# Prova 343: il giorno delle scorte di petrolio, l'ultima mezz'ora segue la mezz'ora della notizia
Scritta il 1° gennaio 2027, prima di ogni calcolo. Scout delle azioni. Nessun rendimento guardato: controllati solo i volumi di un giorno.

## Perché dovrebbe funzionare
Il mercoledì alle 10:30 l'agenzia americana dell'energia pubblica le scorte di petrolio. Chi ha studiato il dato si muove subito; chi deve muovere grandi somme o pareggiare le coperture lo fa verso la chiusura, nello stesso verso. Chi perde: chi offre la liquidità in chiusura pensando che la spinta del mattino sia finita.

Fonte: Wen, Indriawan, Lien e Xu, «Intraday Return Predictability in the Crude Oil Market: The Role of EIA Inventory Announcements», The Energy Journal, 2023 (SSRN 3822093): nei giorni delle scorte il rendimento della terza mezz'ora predice quello dell'ultima. Ho letto solo il riassunto: la grandezza media del guadagno e le spese **non le ho potute leggere**. Un lavoro vicino sul fondo USO (Wen e altri, 2020, «Intraday momentum and return predictability: Evidence from the crude oil market») trova che l'informazione delle scorte da sola non predice l'ultima mezz'ora: è un motivo di dubbio.

Dato mai usato nella ricerca: il calendario delle scorte di petrolio.

## Parenti
Prove 8 (mezz'ora finale dello SPY), 19 (idee in giornata), 145 (ultima mezz'ora e coperture degli operatori). Domanda diversa: petrolio, solo nei giorni delle scorte, segnale dalla mezz'ora della notizia.

## Dati e disponibilità
* Barre al minuto di Alpaca (sip) per USO, UCO, SCO, XLE, SPY: gratuite dal 2016; provato USO il 6/1/2016, con il salto di volume alla barra delle 10:30.
* Date: i **mercoledì delle settimane senza festa federale americana da lunedì a mercoledì** (regola dell'agenzia, pagina `eia.gov/petroleum/supply/weekly/schedule.php`). Le settimane con festa si saltano (il dato esce il giovedì a ore cambiate). La cartella `archive/` del sito è vietata agli scarichi automatici dal suo `robots.txt`: non si usa.
* Controllo prima dei rendimenti: nei giorni scelti il volume di USO della mezz'ora 10:30-11:00 deve superare quello della mezz'ora prima in almeno 8 giorni su 10. Un giorno noto di rinvio (per esempio giugno 2022, guasto dell'agenzia) si toglie se il salto di volume manca **e** la data è confermata dal rinvio; altrimenti resta.
* Circa 44-46 giorni l'anno, circa 400 in tutto.

## Segnale, entrata, uscita
* Segnale: rendimento di USO dalle 10:30 alle 11:00 (ora di New York), dall'apertura della barra delle 10:30 alla chiusura di quella delle 10:59. Noto alle 11:00.
* Entrata a mercato alle 15:30; uscita all'asta di chiusura. Segnale uguale a zero o barra mancante: niente. Giornate corte: niente. Nessuna posizione di notte.

## Spese
0,05% per lato all'entrata (USO, UCO, SCO), asta senza scarto più 0,0043 $ per azione per lato, tasse SEC e FINRA sulle vendite; SPY 0,02% per lato. Conto di partenza 10.000 $; quote intere per le vendite allo scoperto (nessuna posizione impossibile da aprire per questa grandezza).

## Versioni (3, tutte in `varianti.csv`)
1. **Fissata**: segnale positivo compra UCO (petrolio a leva 2), negativo compra SCO (a leva 2 al ribasso), con il 100% del conto; niente borsa sotto, contanti il resto del tempo.
2. USO comprato o venduto allo scoperto con il 100% del conto (senza fondi a leva). Se il divieto della regola 201 è attivo la vendita si salta.
3. SPY al 100% sempre, e sopra la versione 1 solo in giornata (150-200% nell'ultima mezz'ora, niente di notte, niente debito pagato).

## Come la fissata può guadagnare un anno di borsa in forte calo
Non ha borsa sotto: compra il rialzo o il ribasso del petrolio secondo il segnale, mezz'ora la settimana.

## Il conto a mente
45 operazioni l'anno. Lo studio non mi ha dato la grandezza; **stima mia** 0,10% di guadagno lordo sul petrolio per operazione: a leva 2 fa 0,20%, meno circa 0,06-0,10% di spese fa 0,10-0,14%, cioè **4-6% l'anno**. **Non arriva a battere lo SPY** da sola; la versione 3 ci arriva, ma non può reggere un anno di borsa in forte calo. Va in fondo alla fila, dopo la 342.

## La lettura scritta prima (sul 2016-2024)
Passa la versione fissata se tutte queste sono vere:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. le due probabilità di battere lo SPY almeno 0,80, con `prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato: 100 giri in cui i versi (compra UCO o SCO) sono mescolati fra i giorni delle scorte; il criterio del punto 1 passa al massimo in 5 giri.

Si riporta accanto, solo come informazione, la stessa regola nei giovedì e venerdì senza scorte: se rende uguale, la notizia non c'entra.

**Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contato oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80.

## Il 2025-2026
Si apre solo se passano lettura, esame e revisione. Stesso codice. Passa se la versione fissata rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la farebbe fallire
Effetto troppo piccolo per le spese; un solo anno speciale (2020) che fa tutto il guadagno; verso uguale anche nei giorni senza scorte.
