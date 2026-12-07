# Scheda I128 — i numeri tondi (la cifra dopo la virgola)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I128 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Gli ordini limite si ammucchiano sui numeri tondi: un'azione che chiude appena **sopra** un dollaro tondo (per esempio 52,13) ha un
sostegno sotto e sale il giorno dopo; una che chiude appena **sotto** (51,94) ha un tetto sopra e scende.

* Xiao Zhang, «Limit Order Clustering and Stock Price Movements», versione del 1° giugno 2024, copia sul sito dell'American Finance
  Association: https://afajof.org/management/viewp.php?n=131712 (sezione 2.2 e tabella 1).
* Johnson, Johnson e Shanthikumar, «Round Numbers and Security Returns», bozza 2008, copia di terzi:
  https://chesler.us/resources/academia/RoundNumbersandReturns.pdf
* Nota: il nome «cifra di sinistra» della riga del registro è sbagliato; il segnale è la **prima cifra dopo la virgola**.

## 2. La forma

**A**, passo **giornaliero**.

## 3. Il segnale esatto

* **Quando:** alla chiusura di ogni giorno di borsa t.
* **Il prezzo:** la chiusura **non rettificata** di t (quella quotata davvero; Alpaca con `adjustment=raw`), arrotondata al centesimo.
* **La cifra:** c = la prima cifra dopo la virgola (52,13 → 1; 51,94 → 9).
* **Il verso:** si comprano i membri con **c = 1** (da X,10 a X,19), si vendono allo scoperto quelli con **c = 9** (da X,90 a X,99); al
  massimo 50 per lato, in ordine alfabetico se sono di più. Gli altri titoli non entrano. Se un lato è vuoto, quel giorno in contanti.
* **Posizioni:** 50% del conto nei comprati e 50% nei venduti, pesi uguali; ordini a mercato all'apertura di t+1, tenuti fino
  all'apertura di t+2, quando entra la scelta nuova. I rendimenti si contano con i prezzi rettificati.
* Il segnale non è un ordinamento: la regola del 20% della forma A si legge come «i due gruppi dello studio», che sono circa il 10% dei
  titoli ciascuno; la soglia dei 100 titoli con il segnale vale sui titoli con la cifra calcolabile (tutti i membri con la barra).

## 4. I dati

* Barre giornaliere di Alpaca, non rettificate (per la cifra) e rettificate (per i rendimenti), nel lavoro di GitHub. Nessun caricatore
  nuovo.
* Decisioni dalla chiusura del 4 gennaio 2016 a quella del 30 dicembre 2024; nessuna storia richiesta.

## 5. La famiglia

**Nuova: «il prezzo nominale»** (con la I148): segnali che leggono il prezzo quotato, non il rendimento.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 2): prima dei costi t da +1 a +1,9; **con i costi da −7 a −13**;
con i costi doppi da −5 a −10. Nello studio, fra le grandi a pesi per capitalizzazione, 2001-2021: 3,0 punti base al giorno, e il rimbalzo
fra denaro e lettera ne spiega più di metà.

## 7. I punti che la forma lascia aperti, chiusi prima

* **L'ingresso:** all'apertura dopo, non alla chiusura di t come nello studio. È la lettura prudente: toglie il rimbalzo fra denaro e
  lettera (che fra le grandi vale più di metà dell'effetto) ma toglie anche la prima mezz'ora, dove lo studio trova la parte più forte.
* **I mezzi dollari** (X,6 contro X,4) e la seconda cifra (i centesimi) non si usano: una sola variante, i dollari tondi.
* **Nessun filtro** di prezzo o di volume (come Zhang); nessun giorno escluso per stacchi o frazionamenti: la cifra si legge sul prezzo
  quotato, il rendimento sui prezzi rettificati.
* **Pesi uguali** (Zhang dà anche i pesi per capitalizzazione, più deboli).
* **I costi:** il portafoglio cambia quasi tutto ogni giorno; con i costi della forma A il risultato dipende quasi solo da loro.
