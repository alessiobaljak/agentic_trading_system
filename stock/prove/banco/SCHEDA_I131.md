# Scheda I131 — le misure dai rendimenti giornalieri del mese (DRIF)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I131 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Un modello impara, dai 21 rendimenti giornalieri dell'ultimo mese (in ordine di tempo e in ordine di grandezza), quali azioni renderanno
di più il mese dopo: riassume in una misura sola il rimbalzo di breve, le azioni lotteria e simili.

* Cakici, Fieberg, Neszveda, Bianchi e Zaremba, «A Unified Framework for Anomalies Based on Daily Returns», gennaio 2026: **solo su SSRN,
  non letto**. Letti solo riassunti di terzi: CXO Advisory,
  https://www.cxoadvisory.com/technical-trading/applying-machine-learning-to-recent-daily-returns/ ; Alpha Architect,
  https://alphaarchitect.com/daily-stock-returns/ ; https://mrzepczynski.blogspot.com/2026/04/unified-framework-for-anomalies-all-in.html
* Cosa dicono i riassunti: ogni mese si regrediscono i rendimenti del mese dopo sui rendimenti giornalieri dell'ultimo mese con un
  «elastic net», due parti (l'ordine nel tempo e il rango), ristimato ogni anno con tutti i dati fino ad allora; decili, comprato il più
  alto e venduto il più basso, pesi per capitalizzazione. **La regola qui sotto è la versione più vicina a questi riassunti**; i dettagli
  mancanti sono chiusi nella sezione 7.

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Le 42 variabili di ogni titolo:** i **21 rendimenti giornalieri** che finiscono a D (servono 22 chiusure rettificate, nessuna
  mancante), messi in ordine di tempo (dal più vecchio al più recente), e gli stessi 21 messi in ordine dal più piccolo al più grande.
* **Quello che il modello impara:** per ogni coppia (titolo, mese) del passato, il rendimento del titolo nel mese dopo D (dalla chiusura
  di D alla chiusura dell'ultimo giorno di borsa del mese dopo) **meno la media** dello stesso rendimento di tutti i membri con le
  variabili quel mese.
* **Il modello:** regressione lineare con «elastic net» (metà penalità sui valori assoluti e metà sui quadrati; la forza della penalità
  scelta con una validazione incrociata in 5 blocchi di mesi consecutivi, senza mescolare, **solo dentro i dati di allenamento**);
  variabili non riscalate (sono tutte rendimenti giornalieri).
* **L'allenamento:** alla fine di ogni dicembre, con tutte le coppie il cui mese dopo è già finito; il primo a fine **dicembre 2016**
  (variabili da fine febbraio a fine novembre 2016); il modello di fine dicembre si usa per le decisioni da quella fine di dicembre a
  fine novembre dell'anno dopo.
* **Il verso:** il segnale è il rendimento previsto; si compra il 20% più alto, si vende allo scoperto il 20% più basso, al massimo 50 per
  lato.

## 4. I dati

* Prezzi giornalieri di Alpaca nel lavoro di GitHub. Nessun caricatore nuovo; serve una libreria con l'elastic net (per esempio
  scikit-learn), da aggiungere ai requisiti se manca.
* Decisioni da fine dicembre 2016 a fine novembre 2024; il 2016 serve solo ad allenare.

## 5. La famiglia

**«rimbalzo»** (prove 3, 11, 57; con la lotteria della prova 70): segnali dai rendimenti dell'ultimo mese.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 5): t **circa 0,25** con i costi, Sharpe oltre i contanti circa
0,08 contro 0,78 dello SPY; nel caso ottimista t 1,5-1,9; con i costi doppi sotto zero.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Studio non letto:** la penalità, la validazione, la sottrazione della media del mese, la mancanza di un giorno saltato sono chiusure
  di questa scheda, non dello studio; si scrivono qui perché il calcolo non le scelga dopo.
* **Poca storia per allenare:** lo studio allena dal 1937 su migliaia di azioni; noi dal 2016 su circa 500, e il primo modello impara da
  10 mesi. Si prova «la stessa macchina sui nostri dati», non lo studio.
* **Si toglie la media del mese** al rendimento da prevedere: la forma A è comprata e venduta, serve la differenza fra azioni, non il
  mercato.
* **Decili e pesi per capitalizzazione** → il 20% e i pesi uguali della forma A.
