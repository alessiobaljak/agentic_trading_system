# Scheda I148 — il prezzo nominale (il prezzo «stimato» dai conti)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I148 di
`REGISTRO.md`, lotto 1 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi investe pensa per fasce di prezzo e paga troppo le azioni a prezzo basso (sembrano poter salire di più): le azioni a prezzo
nominale basso rendono meno, quelle a prezzo alto di più. Il prezzo grezzo non basta (un prezzo basso è anche un segno di rischio), quindi
lo studio usa il prezzo «stimato» dai conti dell'azienda.

* Birru e Wang, «The Nominal Price Premium», marzo 2016, PDF dell'autore: https://ivey.uwo.ca/media/3775564/birru.pdf (sezione 2,
  equazione 1, nota 5, tabelle 4 e 6).
* La parte «azioni a prezzo simile» della riga (Liu, Wang, Wang e Yu, «Categorical Thinking and the Experience Effect», 2026) **non si
  prova qui**: il testo non è leggibile fuori da SSRN e la regola non si conosce.

## 2. La forma

**A**, passo **mensile** (il segnale cambia una volta l'anno, come nello studio).

## 3. Il segnale esatto

* **Le variabili per azione**, all'ultimo giorno dell'esercizio, dal bilancio annuale (10-K): BPS = patrimonio netto / azioni; EPS =
  (ricavi − costo del venduto − spese generali, amministrative e di vendita) / azioni (le spese di ricerca restano fuori, come la nota 5
  dello studio); APS = totale dei beni / azioni; DPS = dividendi in contanti per azione con data di stacco dentro l'esercizio
  (archivio delle azioni societarie di Alpaca; zero se non ne paga). Azioni: in circolazione a fine esercizio (SEC).
* **Il prezzo:** la chiusura **non rettificata** dell'ultimo giorno di borsa non dopo la fine dell'esercizio.
* **La regressione:** ogni anno, alla fine di **giugno** dell'anno Y+1, una regressione (con costante) del prezzo su BPS, EPS, APS e DPS,
  fra i membri dell'S&P 500 di quel giorno con l'esercizio chiuso nell'anno Y e depositato prima; esclusi BPS non positivo, voci
  mancanti, prezzo sotto 1 o sopra 1.000 dollari; variabili tagliate all'1% e al 99% (regole dello studio). **Price\*** = log del valore
  stimato (stimati non positivi: fuori).
* **Il segnale** di ogni titolo resta quello da luglio Y+1 a giugno Y+2; ogni fine mese si rifà la scelta fra i membri di allora.
* **Il verso:** si compra il 20% con il Price\* **più alto**, si vende allo scoperto il 20% **più basso**; al massimo 50 per lato.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: l'archivio dei dividendi di Alpaca comincia il
  **1° novembre 2015**: un esercizio che comincia prima (nella regressione di giugno 2017, quelli finiti fra gennaio e ottobre 2016)
  perderebbe gli stacchi dei primi mesi e il DPS uscirebbe più basso senza avviso. **Quel titolo resta fuori dalla regressione.**

## 4. I dati

* **Caricatore nuovo:** i fatti delle aziende della SEC (`companyfacts`, con la data di deposito di ogni valore) per patrimonio netto,
  ricavi, costo del venduto, spese generali, totale dei beni e azioni in circolazione; è lo stesso caricatore che serve alle idee del
  lotto 2. Prezzi non rettificati e dividendi da Alpaca (già nel lavoro di GitHub).
* I prezzi di fine esercizio servono dal 2016 (Alpaca): la prima regressione è a fine **giugno 2017** (esercizi chiusi nel 2016);
  decisioni da fine giugno 2017 a fine novembre 2024, prima in contanti.

## 5. La famiglia

**Nuova: «il prezzo nominale»** (con la I128).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 22): fra le grandi, con i costi, t **da −1,1 a −1,5** (prima dei
costi da +0,1 a +0,5); fra le grandi a pesi di valore lo studio gemello dà +0,05% al mese (t 0,36). Quasi tutto l'effetto dello studio
viene dalla gamba venduta (azioni piccole a prezzo basso, che nell'S&P 500 non ci sono).

## 7. I punti che la forma lascia aperti, chiusi prima

* **La regressione solo sull'S&P 500** (lo studio usa tutte le azioni): non abbiamo i conti e i prezzi delle altre in modo pulito.
* **Ribilanciamento:** lo studio rifà i decili una volta l'anno a fine giugno; qui il segnale cambia a giugno e la scelta si rifà ogni
  mese solo per i membri che cambiano (forma A).
* **Decili, pesi di valore o uguali** → il 20% e i pesi uguali.
* **I valori depositati per primi:** per ogni esercizio si usa il primo valore depositato alla SEC, non quello corretto dopo.
* È nel lotto dei «prezzi e volumi», ma chiede i conti della SEC: si calcola dopo il caricatore del lotto 2.
* **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo**: la regola sui dividendi della sezione 3 tocca solo
  la prima regressione (giugno 2017, i portafogli da luglio 2017 a giugno 2018): ci entrano solo le aziende con l'esercizio cominciato dal
  1° novembre 2015 (quelle che lo chiudono fra fine ottobre e dicembre 2016).
