# Scheda I80 — il mese del dividendo con pochi titoli

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I80 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le azioni rendono di più nel mese in cui si aspetta che stacchino il dividendo (chi vuole il dividendo le compra prima). La prova 55 ha
trovato l'effetto prima dei costi, ma con circa 400 titoli e il 153% del conto cambiato ogni mese le commissioni lo hanno cancellato.
Qui si tengono solo i titoli con il dividendo atteso più alto, coperti con lo SPY invece di 250 vendite allo scoperto.

* Hartzmark e Solomon, «The Dividend Month Premium», *Journal of Financial Economics* 109 (2013) (copia libera non controllata in questo
  giro); regole della prova 55: `prove/P055_mese_del_dividendo.md`.

## 2. La forma

**C** (un evento, il titolo seguito, coperto con lo SPY). L'evento è «stacca il dividendo nel mese che viene, secondo l'anno prima»;
tutti gli eventi del mese arrivano insieme, quindi serve un ordine (sotto).

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Chi:** i membri dell'S&P 500 di D che hanno staccato un dividendo in contanti nello **stesso mese di calendario dell'anno prima** del
  mese che viene (il «nel mese» della prova 55; decisione di fine gennaio 2018 → uno stacco nel febbraio 2017). Solo date passate.
* **Il dividendo atteso** = la **mediana** degli importi per azione dei dividendi in contanti staccati nei 12 mesi prima di D, riportati
  alla base di oggi per i frazionamenti; **rendimento atteso** = dividendo atteso / chiusura non rettificata di D.
* **La scelta:** i **40** con il rendimento atteso **più alto** (a parità in ordine alfabetico; se sono meno di 40, tutti). Per ognuno si
  compra il 2% del conto e si vende lo SPY per lo stesso valore, all'apertura del primo giorno di borsa del mese che viene; si chiude
  tutto all'apertura del primo giorno di borsa del mese dopo.
* **Il verso:** comprati i titoli con il dividendo atteso nel mese, coperti con lo SPY.

## 4. I dati

* Le date e gli importi dei dividendi dall'archivio delle azioni societarie di Alpaca (colonna `importo`, già nel lavoro di GitHub, usato
  dalla prova 55); i prezzi di Alpaca. Nessun caricatore nuovo.
* Serve un anno di dividendi: decisioni da fine **dicembre 2016** a fine novembre 2024.

## 5. La famiglia

**«dividendi»** (prove 40 e 55).

## 6. La previsione scritta prima (non decide)

Dalla riga del registro: la prova 55 ha trovato +0,17% al mese prima dei costi (t 2,32), più forte dal 2020 (t 2,61), cancellato dai
costi. **Sospetto forte:** l'idea nasce dopo aver visto la prova 55, stessa famiglia; decide solo il periodo chiuso o i giorni in
avanti. Nessun t stimato.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il numero N della forma C** è il mese (dal primo giorno di borsa del mese al primo del mese dopo), come la prova 55: il mese del
  dividendo è l'unità dell'idea.
* **La mediana dei dividendi dei 12 mesi** e non l'importo dell'anno prima nello stesso mese: un dividendo straordinario dell'anno prima
  non deve spingere il titolo in cima (l'archivio non separa gli straordinari, come scritto nella prova 55).
* **I 40** sono il tetto della forma C; il 2% per titolo dà l'80% del conto comprato e l'80% dello SPY venduto.
* **Gli stacchi dell'anno prima e non quelli annunciati:** solo date passate, come la prova 55.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo** — **deviazione dichiarata prima del calcolo:** un
  titolo scelto **due mesi di fila** (chi paga ogni mese, come Realty Income) dovrebbe chiudere e riaprire alla stessa apertura del primo
  giorno di borsa del mese. Il banco (forma C, un titolo per volta, regola comune a tutte le idee) lo chiude e il secondo mese lo
  **salta**, contandolo («titolo già aperto» nei risultati): quel titolo sta dentro un mese sì e uno no. Non si cambia il banco e non si
  allunga l'evento nella decisione del mese prima (sarebbe uno sguardo nel futuro). L'effetto è probabilmente piccolo (pochi titoli), ma
  non misurato: il numero dei salti è nei risultati.
