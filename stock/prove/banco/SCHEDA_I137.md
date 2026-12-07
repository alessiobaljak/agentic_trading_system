# Scheda I137 — le ore intorno al dato settimanale sul gas (EIA)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I137 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Ogni giovedì alle 10:30 di New York l'agenzia americana dell'energia (EIA) pubblica le scorte di gas. Nei giorni del dato il future sul
gas rende in media molto meno degli altri giorni: chi lo vende un'ora e mezza prima del dato e lo ricompra mezz'ora dopo guadagna.

* Prokopczuk, Wese Simen e Wichmann, *The Energy Journal* 42 (2021), versione accettata degli autori (University of Reading,
  https://centaur.reading.ac.uk/90003/1/NG_paper_final_round.pdf), testo intero: giorni del dato −0,37% contro −0,09% (tabelle 3 e A.3);
  la regola della tabella 8 vende il future alle 9:00 e lo ricompra alle 11:00, sempre corto, senza prevedere la sorpresa: intero
  campione 12,01% l'anno netto (Sharpe 1,76); **dopo il 2011** lordo 2,91% (Sharpe 0,50, p 0,558), con i costi −0,90%.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 11, e allegato C.

## 2. La forma

**Nessuna delle cinque senza cambiarla.** La più vicina è la **B** (un fondo per il 98% del conto, se no contanti) con tre differenze:
il fondo è **UNG** invece dello SPY, è **venduto** allo scoperto, ed è **in giornata** (poco più di un'ora alla settimana).

## 3. La regola esatta

* **Il calendario:** la data e l'ora di ogni rapporto settimanale sulle scorte di gas dal 2016 al 2024, dall'archivio dell'EIA (di norma il
  giovedì alle 10:30; nelle settimane con le feste un altro giorno o un'altra ora), copiate in un file prima del calcolo.
* **La finestra:** dall'ora più tarda fra le 9:30 e (dato − 90 minuti), fino a (dato + 30 minuti). Per il dato delle 10:30: dalle 9:30
  alle 11:00. Se la finestra non sta nella seduta (dato prima delle 9:30 o dopo le 15:30), quella settimana si salta e si conta.
* **Il verso:** UNG venduto allo scoperto per il 98% del conto all'inizio della finestra (all'asta d'apertura se la finestra parte alle
  9:30, altrimenti al prezzo di chiusura della barra da 1 minuto che finisce all'inizio della finestra) e ricomprato al prezzo di chiusura
  della barra da 1 minuto che finisce alla fine della finestra. Fuori dalla finestra, contanti al tasso dei buoni.

## 4. I dati

* Barre da 1 minuto di Alpaca di UNG (caricatore già nel repository); DTB3 di FRED.
* **Caricatore nuovo piccolo:** il calendario dei rapporti EIA (date e ore), gratis dal sito dell'EIA (archivio dei rapporti e calendari
  delle feste). Dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**«giorni degli annunci programmati»** (prove 7, 9, 14 e 54: le ore intorno a un dato con la data nota prima).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 11): t atteso con i costi **da −1,0 a +0,3**: dopo il 2011, e nel
2014-2018, l'effetto non c'è più (tabelle 7, 8 e A.3 dello studio).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Dalle 9:30 e non dalle 9:00:** UNG prima dell'apertura scambia poco; la mezz'ora 9:00-9:30 si perde.
* **UNG e non il future:** UNG tiene il future del mese vicino con i suoi rinnovi; è quello che si compra sul conto.
* **I costi** di `p011.costi_per` per UNG, due giri a settimana di finestra; nessun prestito notturno (la posizione non passa la notte).
* **Sempre corto**, come lo studio: nessuna previsione della sorpresa (le stime degli analisti sono a pagamento).
* **98% del conto in un fondo così nervoso** per un'ora: la taglia della forma B, senza scegliere una taglia guardando i dati.
