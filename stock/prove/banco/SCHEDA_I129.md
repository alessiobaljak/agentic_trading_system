# Scheda I129 — la volatilità dei conti (utili instabili)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I129 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le aziende con utili e conti instabili sono pagate troppo e poi rendono meno; quelle con conti stabili rendono di più.

* Tien, Yao e Zhang, «Fundamental Volatility», 2026: **solo su SSRN, non letto** (nessuna copia libera trovata con il titolo, il numero e i
  nomi; due ricerche del 7 dicembre). Del suo segnale si sa solo l'idea e il numero del riassunto (+0,93% al mese per valore).
* **La regola qui sotto è la versione più vicina a quello che si legge**, presa da una misura pubblicata e scritta per intero: la
  **volatilità del rendimento dei beni su 16 trimestri** (Francis, LaFond, Olsson e Schipper 2004; nell'elenco delle caratteristiche di
  Green, Hand e Zhang, *Review of Financial Studies* 2017, come «roavol»: deviazione standard di 16 trimestri dell'utile prima delle voci
  straordinarie diviso il totale dei beni medio, verso negativo).

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Il rendimento dei beni di un trimestre** = utile netto del trimestre / media del totale dei beni a inizio e fine trimestre (il quarto
  trimestre = l'utile dell'anno meno i primi tre).
* **La volatilità** = deviazione standard degli ultimi **16 trimestri** depositati alla SEC prima di D; ne servono almeno **8** (con meno,
  il titolo resta fuori).
* **Il verso:** si compra il 20% con la volatilità **più bassa** (conti stabili), si vende allo scoperto il 20% **più alta**; al massimo
  50 per lato.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: **il quarto trimestre** si calcola solo se l'anno
  e i primi tre vengono dallo stesso elemento XBRL; altrimenti niente quarto (quel trimestre non ha il rendimento) e si conta nei
  risultati. **Il limite d'età**: il trimestre più recente con il rendimento deve finire non più di 200 giorni prima di D; altrimenti il
  titolo resta fuori.

## 4. I dati

* **Caricatore nuovo (comune al lotto 2):** i fatti delle aziende della SEC (`companyfacts` o `companyfacts.zip`), utile netto trimestrale
  e annuale e totale dei beni, con la data di deposito; per ogni periodo il **primo valore depositato**. Serve `SEC_CONTATTO`.
* I conti leggibili della SEC partono dal 2009-2011: 8 trimestri ci sono già nel 2016. Decisioni da fine gennaio 2016 a fine novembre
  2024.

## 5. La famiglia

**«conti delle aziende»** (prove 31, 39 e 41).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 3): t **circa 0,7** con i costi (da 0,3 a 1,8); la famiglia dei
conti è già bocciata tre volte; un segnale parente della raccolta (EarningsConsistency) non tiene fra le grandi.

## 7. I punti che la forma lascia aperti, chiusi prima

* **La misura non è quella dello studio**, che non si legge: è la più vicina all'idea «utili instabili» fra quelle scritte per intero.
  Se esce il testo, la sua regola è un'idea nuova, non un ritocco di questa.
* **Utile netto** al posto dell'utile prima delle voci straordinarie: dopo il 2015 nei conti americani le voci straordinarie non esistono
  più.
* **Le finanziarie restano dentro** (né lo studio letto né la misura le escludono).
* **Pesi uguali e il 20%** della forma A.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: i due punti della sezione 3 chiudono due casi che
  la scheda non diceva (un quarto trimestre da elementi diversi, una fila ferma da anni); i risultati contano quante volte succedono.
