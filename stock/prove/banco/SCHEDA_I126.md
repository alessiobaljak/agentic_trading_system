# Scheda I126 — i mesi «con notizie» sui settori al netto del mercato

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I126 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Il primo mese di ogni trimestre (gennaio, aprile, luglio, ottobre) è il mese «con notizie»: escono i conti. Gli investitori contano due
volte la stessa notizia: il mese dopo (il secondo del trimestre, «ripetitivo») continua nello stesso verso, e il mese «con notizie» del
trimestre dopo torna indietro rispetto al mese ripetitivo. Vale anche per i settori al netto del mercato.

* Guo e Wachter, «Correlation Neglect in Asset Prices», NBER w35753 (settembre 2026, https://www.nber.org/papers/w35753), testo letto:
  equazione 8 e tabella 9 (settori al netto del mercato, pesi per capitalizzazione, 1926-2024): ritorno indietro −0,079 (t −2,37),
  continuazione +0,086 (t 2,82), differenza −0,165 (t −3,65); nel 1974-2024 −0,085, +0,086 e −0,172. Tabella 10: più forte nei settori
  grandi. Guo, *Review of Financial Studies* 38 (2025), la versione sul mercato (idea I120).
* Dettagli: `IDEE_DA_SSRN.md`, pista 5 e allegato 5.

## 2. La forma

**D** (rotazione fra fondi), **k = 3**, con la regola che cambia secondo il mese del trimestre (sezione 3).

## 3. Il segnale esatto

* **I fondi** (esistenti nel 2016): XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE. Lo SPY per il mercato.
* **Il rendimento oltre il mercato** di un fondo in un mese: rendimento totale del fondo (chiusure rettificate) meno quello dello SPY.
* Alla chiusura dell'ultimo giorno di borsa del mese, per il mese che viene (t):
  * **t ripetitivo** (febbraio, maggio, agosto, novembre): il mese appena finito è quello con notizie; si comprano i **3 con il rendimento
    oltre il mercato più alto** in quel mese (continuazione).
  * **t con notizie** (gennaio, aprile, luglio, ottobre): si guarda l'ultimo mese ripetitivo (novembre, febbraio, maggio, agosto: due
    mesi prima di t); si comprano i **3 con il rendimento oltre il mercato più basso** in quel mese (ritorno indietro).
  * **t terzo mese** (marzo, giugno, settembre, dicembre): lo studio non prevede niente; tutti i 10 fondi a pesi uguali.
* 98% del conto, pesi uguali, ordini all'apertura del primo giorno di borsa del mese; si tiene un mese.

## 4. I dati

* Chiusure rettificate di Alpaca dei 10 fondi e dello SPY; DTB3 di FRED. Nessun caricatore nuovo.
* Decisioni dal primo mese con i rendimenti che servono (l'archivio delle prove parte dal 2015) al novembre 2024.

## 5. La famiglia

**«settori»** (prova 33), con la I134.

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Riga del registro (priorità 3): più scommesse al mese della versione sullo SPY, quindi più forza; sospetti: la famiglia
dei settori (prova 33 bocciata, t 0,07) e il campione dello studio che contiene il 2016-2024.

## 7. I punti che la forma lascia aperti, chiusi prima

* **I fondi di settore (11 settori GICS) e non le industrie per codice SIC** dello studio: più grossolani. XLC (nato nel giugno 2018) resta
  fuori per la regola dei fondi esistenti nel 2016.
* **I terzi mesi a pesi uguali:** nessuna scommessa sui settori, come lo studio che non li usa; non in contanti, per non mescolare la
  scommessa sui settori con l'indice dentro o fuori.
* **Una classifica e non la regressione** dello studio: k = 3 come la prova 33; solo il lato comprato (la forma D).
* **Il mese di riferimento** è quello della definizione dello studio (nr(t), tabella 9): per i mesi con notizie è due mesi prima.
