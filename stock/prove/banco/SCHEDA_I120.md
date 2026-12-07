# Scheda I120 — i mesi «con notizie» e i mesi «ripetitivi» dello SPY

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I120 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Nel primo mese di ogni trimestre (gennaio, aprile, luglio, ottobre: mesi «con notizie») le aziende pubblicano i conti e il mercato
impara qualcosa di nuovo sull'economia. Nel secondo mese (febbraio, maggio, agosto, novembre: mesi «ripetitivi») arrivano i conti delle
aziende in ritardo, che ripetono la stessa notizia: chi investe non si accorge che è la stessa e reagisce di nuovo, troppo. Risultato:
il mese «ripetitivo» segue il mese «con notizie» prima (continuazione), e il mese «con notizie» dopo corregge il mese «ripetitivo»
(rimbalzo). Il terzo mese del trimestre non prevede niente.

* Guo e Wachter, «Correlation Neglect in Asset Prices», NBER Working Paper 35753 (settembre 2026),
  https://www.nber.org/system/files/working_papers/w35753/w35753.pdf (sezione 3.2, equazione 1, tabelle 2 e 4; testo letto il 7
  dicembre). Tabella 2: rimbalzo −0,277 (t −3,04), continuazione 0,271 (t 3,03), differenza −0,548 (t −4,29), 1926-2024.
* Guo, *Review of Financial Studies* 38(6), 2025 (solo la scheda RePEc): il predittore di partenza.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**.

## 3. Il segnale esatto

* **Quando:** alla chiusura dell'ultimo giorno di borsa del mese t−1 si decide per il mese t (ordine all'apertura dopo, come la forma B).
* **Il rendimento oltre i contanti di un mese m**, R(m): chiusura rettificata dello SPY dell'ultimo giorno di borsa di m divisa per
  quella dell'ultimo giorno di borsa di m−1, meno 1, meno il rendimento dei contanti degli stessi giorni (il DTB3 del banco, composto
  giorno per giorno).
* **Il mese «solito»**, M: la media dei rendimenti mensili del mercato oltre i contanti di French (colonna «Mkt-RF» del file
  F-F_Research_Data_Factors) da luglio 1926 a dicembre 2014, in frazione. È un numero solo, calcolato dal programma prima di guardare il
  2016; lo studio usa la media di tutti i mesi passati, che cambia pochissimo dopo 90 anni.
* **Il verso, dallo studio (tabella 4, colonna 3: un coefficiente positivo sulla variabile z):**
  * mese t «con notizie» (gennaio, aprile, luglio, ottobre): il mese da guardare è il «ripetitivo» di due mesi prima (novembre,
    febbraio, maggio, agosto); z = −(R(quel mese) − M). **Dentro se R(quel mese) ≤ M**, fuori altrimenti;
  * mese t «ripetitivo» (febbraio, maggio, agosto, novembre): il mese da guardare è t−1 («con notizie»); z = R(t−1) − M. **Dentro se
    R(t−1) ≥ M**, fuori altrimenti;
  * mese t terzo del trimestre (marzo, giugno, settembre, dicembre): lo studio non prevede niente, la previsione è quella solita:
    **dentro**.
* In parole: dentro quando lo studio prevede un mese almeno come il solito (z ≥ 0); conta solo il segno, non si stima la grandezza del
  coefficiente.

## 4. I dati

* SPY di Alpaca (la vista del banco) e DTB3 di FRED (già nel banco).
* French: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_CSV.zip, gratuito, mensile dal luglio
  1926; si leggono solo i mesi fino a dicembre 2014. **Caricatore nuovo, piccolo** (nella funzione `carica` della scheda o in
  `stock/dati/`): scarica lo zip e legge le righe mensili.
* Decisioni da fine gennaio 2016 (per febbraio) a fine novembre 2024: tutte le serie bastano dal primo mese.

## 5. La famiglia

**«SPY dentro o fuori»** (la forma delle prove 15, 16, 49, 50 e 69; il registro la chiama così per le I147 e I152): un numero dice
se tenere l'indice il mese dopo. Il registro la chiamava «settima prova dello SPY a tempo».

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN.md`, allegato 5): nello studio uno Sharpe «intorno a 0,4» (1926-2024, posizione proporzionale al
segnale, a zero in media), R² fuori campione 2,75% con il solo rimbalzo; con i dati di French fino al 2015 la regola con il segno fa
Sharpe 0,18 (1947-2015) e 0,36 (1994-2015, t 1,70); sulle finestre di 9 anni il t arriva a 1,3 solo nel 16% dei casi (mediana 0,61).

## 7. I punti che la forma lascia aperti, chiusi prima

* **Mercato CRSP → SPY**; **posizione proporzionale, comprata o venduta → dentro (98%) o contanti**: la forma B non vende l'indice
  allo scoperto. Si perde la parte «sotto il solito ma ancora positiva»: è la lettura della forma, uguale per tutte le schede B.
* **La media solita ferma a dicembre 2014**: i dati di French escono con un ritardo di settimane; fissarla prima evita di usare un mese
  non ancora pubblicato.
* **I terzi mesi dentro**: senza previsione si tiene quello che terrebbe chi compra e tiene (la previsione è la media, positiva).
* **Il 2016-2024 è dentro il campione dello studio** (1926-2024): un esito buono qui non è una conferma; decide il periodo chiuso.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, prima del revisore si calcola anche
  quello, con lo stesso esame; sono anni dello studio: si leggono e basta.
