# Prova 12: verifica delle regole (scritta PRIMA del calcolo, 12 dicembre 2026)

`REGOLE.md` è salvato e `git status` non lo segnala come modificato. `git log` è bloccato dall'area «stock» ripartita da zero: verificato solo
lo stato pulito. Si riusano senza cambiarle le scelte 1-16 di `ricerca/prova_006/VERIFICA.md` (apertura già aggiustata, notte, universo del
mese, 5 $, 60 giorni di storia, notti mancanti = 0 con costo pagato, SEC, prestito, beta su giorno e notte dello SPY, anni parziali, parità
alfabetica, salti oltre il 40% contati e non tolti). Il codice di prova 6 è importato (`prepara`, `carica`, `regressione`), non copiato né toccato.

Scelte nuove, tutte prudenti:

1. **Notti valide del segnale**: le regole dicono «almeno 200 notti valide su 252». Si usa 200 (non il 90% di prova 6, cioè 227): la serie parte
   quindi nell'autunno 2016, non nel 2017. Il 2016 è un anno parziale e deve essere positivo come ogni altro: scritto, può pesare sull'esito.
   Il segnale comprende la notte del giorno della decisione (come prova 6: l'apertura è già avvenuta alla chiusura).
2. **Variante 1, universo**: «universo del mese dopo» = la lista di `universo_mensile(500)` del mese che comincia il giorno dopo il ribilancio
   (nota già alla chiusura, perché fatta con i dati del mese appena finito). Entrano solo i titoli con chiusura del giorno ≥ 5 $, almeno 60
   giorni di storia e segnale valido. Numero per lato = 10% degli eleggibili, arrotondato al più vicino (circa 50); se gli eleggibili sono
   meno di 100 il ribilancio è saltato e si tiene il portafoglio (segnalato).
3. **Variante 1, pesi che scorrono**: i pesi sono uguali solo al ribilancio e poi scorrono con i prezzi (comprato e tenuto). Rendimento di un
   titolo = chiusura/chiusura del giorno prima; barra mancante = 0 (non si inventa un guadagno; un titolo uscito resta fermo all'ultimo prezzo
   fino al ribilancio, dove è venduto con costo). Il conto non rimette a posto i pesi fra un ribilancio e l'altro.
4. **Variante 1, costi**: 0,01% sul valore cambiato di ogni posizione (entrata e uscita contano), tutti i titoli allo stesso tasso (come scritto,
   senza distinguere le prime 100); costo pieno accanto (0,02%). Tassa SEC 0,00206% sul valore venduto (riduzioni dei lunghi + aumenti dei corti).
   Prestito 3%/365 per giorno di calendario sul valore corto di quel giorno (che scorre coi prezzi). Costi tolti dal rendimento del giorno del
   ribilancio. Il primo ingresso paga tutto. Nessun costo di chiusura alla fine del 2024.
5. **Variante 2, «le 100 più scambiate del mese prima»**: sono le prime 100 righe di ogni mese di `universo_mensile(500)`, che le ordina per
   dollari scambiati del mese prima (`nlargest`); il codice lo ricontrolla con `mensili_tutti()` e si ferma se non coincide. Dentro le 100: solo
   gli eleggibili del giorno (5 $, storia, segnale valido); 10 per lato fissi (pesi 0,05); se gli eleggibili sono meno di 50 il giorno è saltato.
   Costo 0,01% per lato su tutti, costo pieno 0,02% accanto; SEC e prestito come prova 6.
6. **Variante 3**: lista decisa all'ultimo giorno del mese con le regole della variante 1 (universo del mese dopo, 10%, ≥100 eleggibili), poi fissa
   per tutti i giorni di borsa del mese dopo; ogni notte si entra e si esce da tutti (come prova 6). Titolo senza barra la sera prima o senza
   notte: notte = 0 e costo pagato. Tassi di prova 6 (0,01% prime 100 per valore scambiato a 60 giorni fra gli eleggibili del giorno, 0,025% gli
   altri; un titolo non più eleggibile paga 0,025%); pieni 0,02% e 0,05%. Prima del primo ribilancio nessuna posizione.
7. **Conto delle prove 6 e 12 insieme (non ufficiale)**: la famiglia «notte fra azioni» resta una famiglia (il conto «10 famiglie» di prova 6 non
   cambia): V = varianza degli Sharpe giornalieri (metà costi) delle 6 varianti (3 di prova 6 letti da `prova_006/risultati/risultati.json`,
   3 di prova 12), N = 10. Accanto N = 12 (le prove contate una per una, più severo). Il verdetto resta quello di una famiglia (soglia 0).
8. **Confronto con lo SPY, beta, anni positivi, t robusto**: come prova 6 (`esame()` della prova 1).
9. **Periodo di sviluppo**: sia i prezzi sia le serie sono controllati con `controlla_serie(..., prova=12)`.

Esito: nessuna scelta cambia in modo evidente passaggio o bocciatura (la 1 sul 2016 parziale può pesare solo contro la prova). Nessuna fermata.
