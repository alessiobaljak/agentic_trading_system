# Scheda I125 — la stagionalità delle vendite

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I125 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le aziende che entrano nel loro trimestre di vendite **basse** (secondo gli anni passati) rendono di più di quelle che entrano nel
trimestre di vendite alte: il titolo dello studio è «quando il basso batte l'alto».

* Grullon, Kaba e Núñez-Torres, «When Low Beats High: Riding the Sales Seasonality Premium», *Journal of Financial Economics* 138 (2020).
  **Nessuna copia libera trovata.** Letti il riassunto (https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:2:p:572-591) e il
  riassunto di terzi di CXO Advisory (https://www.cxoadvisory.com/fundamental-valuation/firm-sales-seasonality-as-stock-return-predictor/,
  letto il 7 dicembre): vendite del trimestre / vendite dell'anno, media degli ultimi due anni per lo stesso trimestre, decili, comprato
  il decile **più basso** e venduto il più alto, pesi per capitalizzazione, aziende non finanziarie, giro circa 100% a trimestre.
* **La regola qui sotto è la versione più vicina a quello che si legge.**

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il trimestre che viene:** per ogni membro, il trimestre dell'esercizio dopo l'ultimo trimestre con le vendite depositate alla SEC
  prima di D.
* **La quota:** per ognuno dei **due esercizi più recenti** con tutti e quattro i trimestri depositati prima di D: vendite dello stesso
  trimestre (dell'esercizio) del trimestre che viene / vendite dell'intero esercizio. Il quarto trimestre = l'anno meno i primi tre. Se un
  trimestre di quei due esercizi ha vendite zero o negative, il titolo resta fuori.
* **Il segnale** = media delle due quote.
* **Il verso:** si compra il 20% con il segnale **più basso** (sta per entrare nel trimestre di vendite basse), si vende allo scoperto il
  20% **più alto**; al massimo 50 per lato. Escluse le finanziarie (codice di settore SEC da 6000 a 6999).
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: **il quarto trimestre** si calcola solo se l'anno
  e i primi tre vengono dallo stesso elemento XBRL (un 10-K con `Revenues`, che comprende gli altri ricavi, e 10-Q solo con
  `SalesRevenueNet` darebbero un quarto sbagliato); altrimenti niente quarto (quell'esercizio non è completo) e si conta nei risultati.
  **Il limite d'età**: l'ultimo trimestre con le vendite depositate (t−1) deve finire non più di 200 giorni prima di D; altrimenti il
  titolo resta fuori (una fila ferma, per esempio di un'azienda passata a un elemento dei ricavi che non è fra quelli della voce, non
  tiene lo stesso «trimestre che viene» per anni).

## 4. I dati

* **Caricatore nuovo (comune al lotto 2):** i fatti delle aziende della SEC (`companyfacts` o `companyfacts.zip`), ricavi trimestrali e
  annuali con la data di deposito; per ogni periodo il **primo valore depositato**. Voci dei ricavi nell'ordine della prova 31. Serve
  `SEC_CONTATTO`.
* Settore: dagli elenchi della SEC (già usati per la prova 31).
* Decisioni da fine gennaio 2016 a fine novembre 2024.

## 5. La famiglia

**«calendario dell'azienda»** (prove 30, 38 e 55), con la I117.

## 6. La previsione scritta prima (non decide)

Nessuna stima dello scettico. Numeri **solo dal riassunto di terzi** (CXO): 0,70% al mese lordo nel 1970-2016 (lato comprato 0,87%,
venduto 0,17%), 1,19% nel 2007-2016, più forte nelle grandi; il portafoglio cambia del 100% ogni trimestre. La riga del registro: sospetto
della famiglia «calendario dell'azienda» (prove bocciate) e dei costi del giro.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il verso:** la riga del registro dice «comprate le aziende con le vendite più alte nello stesso trimestre»; lo studio e il riassunto
  dicono il **contrario** (si compra il trimestre basso). La scheda segue lo studio; la riga va corretta dalla sessione principale.
* **Il «trimestre che viene»:** il riassunto non dice se è il trimestre in corso o il prossimo da comunicare. Qui è il prossimo trimestre
  da depositare: si calcola senza interpretazioni e non guarda avanti.
* **Ogni mese invece che ogni trimestre:** il segnale cambia solo quando arriva un trimestre nuovo, quindi il giro resta quasi
  trimestrale.
* **Decili, pesi di valore** → il 20% e i pesi uguali della forma A.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: i due punti della sezione 3 (il quarto trimestre
  con lo stesso elemento, il limite di 200 giorni) chiudono due casi che la scheda non diceva; i risultati contano quante volte succedono.
