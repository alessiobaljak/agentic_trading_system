# Video «I Tested The Viral Claude Day Trader Repo (11 Free Skills)» (visto il 13 dicembre 2026)

Mandato dal proprietario. Trascritto per intero (13 minuti e 38 secondi, trascrizione automatica, copia nella cartella temporanea della
sessione). Parla del repository `jakeschincariol/day-trader-skill`.

## Cosa contiene (11 skill)
Quasi tutte sono **strumenti**, non strategie: avvisi di prezzo, biglietto dell'ordine con stop e obiettivo (su Alpaca demo), calcolo della
grandezza della posizione, controllo del rischio, notizie da Yahoo e SEC, piano di uscita, lettura dei bilanci SEC, «scanner» dei grafici.
Le uniche idee di guadagno:
1. **Rottura del primo quarto d'ora** (opening range breakout: massimo e minimo dei primi 15 minuti, entrata quando una barra da 5 minuti
   chiude sopra il massimo). **Già provata** nella fabbrica in giornata (prova 19, famiglia «rottura dell'apertura», 48 varianti):
   Sharpe netto mediano −0,57, massimo −0,11, nessuna positiva.
2. **Le operazioni dei membri del Congresso** («Pelosi tracker»). Lo stesso autore del video dice che il ritardo di 45 giorni della
   dichiarazione toglie quasi tutto il vantaggio. Studi: Ziobrowski e altri 2004 e 2011 (guadagni in passato), Eggers e Hainmueller 2013
   (nessun vantaggio). **Non ancora provata**: serve l'elenco storico delle dichiarazioni (Camera e Senato, documenti pubblici; le banche
   dati comode sono a pagamento).
3. **«Time machine»**: rifà un piano su 58 sedute passate. Nell'esempio del video (Oracle) l'obiettivo arriva prima il 9,1% delle volte e
   lo stop il 39%: un piano perdente. È un controllo su pochi giorni, senza costi né periodo chiuso: più debole del nostro metodo.

## Cosa ne prendiamo
* Nessuna strategia nuova con un perché forte, salvo le operazioni del Congresso: da mettere in coda come prova, se il dato storico si
  trova gratis.
* L'idea di uno «scanner» all'apertura e degli avvisi sul telefono serve solo quando avremo una strategia che passa.
