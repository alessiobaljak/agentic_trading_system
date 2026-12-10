# Scheda I149 — il giorno dello stacco del dividendo

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I149 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Il giorno dello stacco il prezzo scende un po' meno del dividendo: chi compra l'ultimo giorno con il dividendo e vende il giorno dello
stacco incassa il dividendo e perde meno di quanto incassa.

* Graham, Michaely e Roberts, «Do Price Discreteness and Transactions Costs Affect Stock Returns? Comparing Ex-Dividend Pricing before and
  after Decimalization», *Journal of Finance* 58 (2003), copia dell'autore sul sito di Duke (people.duke.edu/~jgraham): tabella III,
  rendimento anomalo del giorno dello stacco sulla NYSE di circa +4, +10 e +24 punti base nelle tre epoche (ottavi, sedicesimi, decimali
  nel 2001), con le chiusure.
* Contro: Isaksson e Islam, *Asian Journal of Finance & Accounting* 5 (2013), copia dell'università Chalmers: S&P 100 2005-2009, il prezzo
  scende quanto il dividendo (rapporto 1,05, t 0,32); Ainsworth, Lee e Walter (bozza dell'università del Queensland): 16-19 punti base
  lordi ma un giro completo costa 44-63 punti base.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 23, e allegato C.

## 2. La forma

**Nessuna delle cinque senza cambiarla.** La più vicina è la **C** (comprato il titolo, venduto lo SPY, 2% del conto) con una modifica:
ingresso e uscita **alle aste di chiusura** invece che all'apertura, **N = 1**. L'effetto sta fra la chiusura del giorno prima dello stacco
e la chiusura del giorno dello stacco (lo studio usa le chiusure); con l'apertura la finestra perderebbe proprio quella notte.

## 3. L'evento esatto

* **Cos'è:** ogni dividendo in contanti **regolare** (campo `special` falso, `foreign` falso, senza `sub_type`) di un membro dell'S&P 500,
  con la data di stacco dal 4 gennaio 2016 al 31 dicembre 2024, dalle azioni societarie di Alpaca.
* **Quando è pubblico:** la data di stacco si sa da quando il dividendo è dichiarato, di solito settimane prima; Alpaca non dà la data
  della dichiarazione e si assume nota il giorno prima dello stacco (punto 7).
* **Ingresso:** all'asta di chiusura dell'**ultimo giorno di borsa prima dello stacco** si compra il titolo per il 2% del conto e si vende
  lo SPY per lo stesso valore (un solo ordine dello SPY per tutti gli eventi del giorno).
* **Uscita:** all'asta di chiusura del **giorno dello stacco**. Il dividendo entra con i prezzi rettificati.
* Al massimo 40 eventi aperti: se in un giorno ci sono più di 40 stacchi, si prendono i primi 40 in ordine alfabetico e gli altri si
  saltano e si contano.

## 4. I dati

* Azioni societarie di Alpaca: le date di stacco ci sono dal 2016 (circa 1'700 dividendi l'anno nell'archivio, `P040b_risultati.md`); i
  campi `special`, `foreign` e `sub_type` vanno aggiunti al caricatore come per la I127 (piccola aggiunta, non un caricatore nuovo).
* Prezzi giornalieri rettificati di Alpaca e membri dell'S&P 500 come le prove 30 e 70. Nessun altro dato.

## 5. La famiglia

**«dividendi»** (prove 40 e 55), con le idee I80 e I127.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 23): guadagno di **1-5 punti base** per stacco contro **4-5 di costo**
per giro; t atteso con i costi **da +1 a −3**.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Le chiusure e non l'apertura** (sezione 2): è la sola modifica alla forma C.
* **La data della dichiarazione:** non c'è in Alpaca. Per le grandi americane la dichiarazione precede lo stacco di settimane; prima del
  calcolo, senza guardare i prezzi, si conta in quanti casi la prima notizia dell'archivio con «dividend» e il simbolo arriva meno di 2
  giorni di borsa prima dello stacco: quei casi si tolgono (lettura prudente).
* **Pesi uguali (2%)**, non secondo il rendimento del dividendo: la variante più semplice, senza scelte.
* **Gli speciali stanno nella I127**, non qui.
* **La misura dell'esercizio anticipato delle opzioni** (Sperling e Schlie, solo su SSRN) non si usa: chiede i dati delle opzioni sui
  titoli (OCC, OptionMetrics), a pagamento con un abbonamento istituzionale (prezzo non verificato).
* **Le chiusure di Alpaca** possono differire da quelle ufficiali (prova 25c): si usano quelle dell'archivio, come tutte le prove sui titoli.
* **Precisazione prima del calcolo (8 dicembre 2026, decisa dalla sessione principale dopo la revisione del banco): le notizie si
  guardano solo fino alle 15:50 di New York del giorno d'ingresso.** Il giorno d'ingresso è l'ultimo giorno di borsa prima dello stacco,
  quello dell'asta di chiusura dove si compra; le 15:50 sono l'ultimo momento per dare l'ordine a quell'asta. **Una notizia uscita alle
  15:50 o dopo non può togliere un evento**: l'ordine è già dato, e usarla sarebbe uno sguardo nel futuro. Quindi si toglie lo stacco
  con la prima notizia sul dividendo, fra quelle uscite **prima delle 15:50 del giorno d'ingresso**, arrivata meno di 2 giorni di borsa
  prima dello stacco (il punto sulla data della dichiarazione, qui sopra). Uno stacco senza nessuna notizia entro le 15:50 del giorno
  d'ingresso **resta** (la data si assume nota), come prima. La finestra comincia come prima: dal giorno dopo lo stacco regolare prima
  dello stesso titolo (una notizia del giorno di quello stacco non conta), o 92 giorni di calendario prima dello stacco se non ce n'è uno.
  Nei risultati si contano a parte gli stacchi tenuti che hanno la prima notizia dopo le 15:50 del giorno d'ingresso.
  **Un limite scritto, le mezze sedute** (`BANCO.md`): quando la borsa chiude alle 13 gli ordini all'asta vanno dati entro le 12:50, e
  le 15:50 non ne tengono conto. Una notizia fra le 12:50 e le 15:50 di un giorno d'ingresso che è una mezza seduta toglierebbe un evento
  con un fatto uscito dopo l'asta: si contano gli eventi tolti da una notizia del giorno d'ingresso in quella fascia (in tutti i giorni:
  un massimo, perché le mezze sedute sono pochi giorni l'anno).
* **Un controllo dei dati accanto ai risultati (8 dicembre 2026, dalla revisione del banco; non cambia nessuna regola):** gli eventi
  vengono dai dividendi di `dividendi_campi`, il dividendo nel conto dalle barre di Alpaca (`p003.prepara_titolo`): si contano gli eventi
  entrati con il dividendo zero nella barra del giorno dello stacco e quelli con un importo diverso di oltre l'1% da quello di
  `dividendi_campi`. Se insieme sono più dell'1% degli eventi entrati, i risultati lo scrivono accanto all'esito per il revisore.
