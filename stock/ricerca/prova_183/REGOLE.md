# Prova 183: la presa di profitto di notte con un ordine limite già sul mercato, sulla notte fra azioni (176 V2) (regole scritte prima del calcolo, 24/12/2026)
**Da dove viene**: nella 182 la presa di profitto al 3%, con un'uscita volutamente cattiva, lasciava uguale il guadagno (30,7% contro 30,4% l'anno) e alzava i giorni buoni (62,4 contro 58,0 su 100) e i mesi buoni (85,7 contro 78,6). **È stata scelta dopo averla vista fra sei**: sul 2018-2024 questa prova non può confermare niente da sola, misura solo l'esecuzione vera; la conferma è il 2025-2026, mai guardato con una presa di profitto.
**Perché può funzionare**: di notte pochi scambi spingono il prezzo oltre il giusto; un ordine limite già sul mercato vende a chi ha fretta, invece di aspettare l'apertura quando la mossa è in parte rientrata. A differenza dello stop, Alpaca lo permette davvero (di notte accetta ordini limite che restano, https://docs.alpaca.markets/us/docs/245-trading-for-trading-api).
**Perché può non funzionare**: taglia i guadagni grandi (offerte d'acquisto, risultati), da cui viene parte del rendimento.

## Regole
* Posizioni, conto, spese e dati della 182 (`prova_182/scarica.py`, stesse esclusioni di dividendi, frazionamenti e prezzi lontani): 10.000 $, leva 1, 25 per lato, azioni intere, 0,01% per lato.
* Subito dopo l'asta di chiusura si mette un ordine limite di uscita su ogni posizione: comprati a +s sul prezzo d'asta, venduti a −s. Vale dalla **seconda barra da 5 minuti dopo la chiusura fino alle 9:00** di New York; alle 9:00 si annulla e si va all'asta d'apertura come sempre (Alpaca non accetta due ordini di uscita sulle stesse azioni).
* **Eseguito** se una barra da 5 minuti con almeno 100 azioni **supera** il limite di almeno 0,05% (massimo per i comprati, minimo per i venduti); prezzo ottenuto: **il limite, mai meglio**. Toccarlo soltanto non basta.
* Barre `sip` fuori orario e, dove esistono (dal 13/9/2024), `boats` di notte.
## Versioni
s = **3% (fissata)**. Accanto solo per vedere se il risultato sta su un punto solo: 2% e 4%. `n_versioni` = 9 contando le sei della 182.
## Lettura fissata
**2018-2024**: la presa al 3% va avanti se, contro la strategia senza niente: giorni buoni più alti di almeno 2 punti e sopra 60, mesi buoni non più bassi, discesa non peggiore, guadagno annuo non più basso di oltre 1 punto, **e** 2% e 4% danno anche loro giorni buoni più alti e guadagno non più basso di oltre 3 punti.
**Controllo a caso** (200 volte): stesso numero di uscite per notte e stesse ore, su posizioni a caso, al prezzo vero di quella barra: il guadagno annuo della presa vera deve stare sopra il 95% dei casi; se no il vantaggio è solo «meno rischio», e si scrive.
**2025-2026**: si apre una volta sola, versione 3%, se il 2018-2024 passa (via libera del proprietario del 24/12 per versioni fissate prima). Passa se, sull'elenco completo (`tavola_completo.parquet`), i giorni buoni salgono, il guadagno non cala di oltre 1 punto e la discesa non peggiora. Poi backtest-auditor; con PASS entra nel paper accanto all'originale, mai al suo posto.
