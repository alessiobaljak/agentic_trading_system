# Scheda I71 — le coppie di azioni

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I71 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Due azioni che per un anno si sono mosse quasi insieme, quando si allontanano molto, di solito si riavvicinano: si compra quella rimasta
indietro e si vende quella andata avanti, fino a quando i prezzi si incrociano.

* Gatev, Goetzmann e Rouwenhorst, «Pairs Trading: Performance of a Relative Value Arbitrage Rule», NBER Working Paper 7032 (1999),
  https://www.nber.org/papers/w7032 (PDF: https://www.nber.org/system/files/working_papers/w7032/w7032.pdf, sezione III, letta il 7
  dicembre); pubblicato nella *Review of Financial Studies* 19 (2006).

## 2. La forma

**Nessuna delle quattro senza cambiarla.** La più vicina è la **C** (un evento seguito per alcuni giorni) con una differenza: la copertura
non è lo SPY ma **l'altra azione della coppia**. Il resto della forma C resta: 2% del conto per lato, al massimo 40 posizioni aperte,
ordini all'apertura del giorno dopo.

## 3. Il segnale esatto

* **La formazione:** alla chiusura dell'ultimo giorno di borsa di ogni mese M (la prima a fine **dicembre 2016**), fra i membri dell'S&P
  500 di quel giorno con una barra in **ogni** giorno di borsa dei 12 mesi prima (lo studio scarta chi ha un giorno senza scambi): per
  ognuno l'indice del rendimento totale (chiusure rettificate con i dividendi) dei 12 mesi, posto a 1 il primo giorno. Per ogni coppia la
  distanza = somma dei quadrati delle differenze fra i due indici, giorno per giorno. Ogni azione prende il compagno più vicino; si tengono
  le **20 coppie con la distanza più piccola**, ogni azione in una sola coppia (se un'azione è già in una coppia più vicina, la coppia
  dopo si salta). σ = deviazione standard della differenza fra i due indici nei 12 mesi.
* **Gli scambi**, nei **6 mesi** dopo M: i due indici si continuano con la stessa base. Alla chiusura di ogni giorno, se una coppia è
  chiusa e la differenza supera **2σ**, si apre: all'apertura del giorno dopo si compra l'azione con l'indice più basso e si vende allo
  scoperto quella con l'indice più alto, 2% del conto ciascuna. Si chiude alla prima chiusura in cui i due indici si incrociano (ordini
  all'apertura dopo); una coppia può riaprire nello stesso periodo. Alla fine dei 6 mesi si chiude tutto all'apertura dopo.
* **Sei portafogli sovrapposti**, uno nuovo ogni mese (come lo studio). Per aprire servono entrambe le azioni nell'S&P 500 del giorno;
  se un'azione sparisce si chiude la coppia (come la prova 70). Oltre le 40 posizioni aperte, le nuove aperture si saltano e si contano.
* **Il verso:** comprata l'azione rimasta indietro, venduta quella andata avanti.

## 4. I dati

* Prezzi giornalieri rettificati di Alpaca nel lavoro di GitHub. Nessun caricatore nuovo.
* Formazioni da fine dicembre 2016 a fine novembre 2024; scambi da gennaio 2017 al 31 dicembre 2024 (lì si chiude tutto).

## 5. La famiglia

**«rimbalzo»** (prove 3, 11, 57), come scrive la riga del registro.

## 6. La previsione scritta prima (non decide)

Nessun t stimato nella riga. La riga dice: famiglia del rimbalzo con moltissime varianti e un vantaggio **quasi sparito dopo il 2002**
negli studi stessi. Nello studio, 1962-1997, le 20 coppie migliori rendono fino al 12% l'anno oltre i contanti, prima dei costi.

## 7. I punti che la forma lascia aperti, chiusi prima

* **La copertura con il compagno** al posto dello SPY: è l'idea stessa, senza non c'è coppia.
* **Il ritardo di un giorno:** si osserva alla chiusura e si scambia all'apertura dopo; lo studio mostra che aspettare un giorno toglie
  una parte del guadagno (il rimbalzo fra denaro e lettera). È la lettura prudente.
* **Le coppie solo dentro l'S&P 500** e senza limite di settore (la versione principale dello studio è «senza restrizioni»).
* **2% per lato** e il tetto di 40 della forma C: lo studio conta un dollaro per lato per coppia; con sei portafogli da 20 coppie il tetto
  può tagliare delle aperture, e il loro numero si scrive nei risultati.
