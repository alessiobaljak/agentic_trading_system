# Scheda I89 — le aziende che scendono dal Russell 1000 al Russell 2000

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I89 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Ogni giugno il Russell rifà i suoi indici. Un'azienda che scende dal Russell 1000 (le grandi) al Russell 2000 (le piccole) diventa una
delle più grandi del Russell 2000, dove i fondi indice la pesano molto di più: alla ricostituzione la comprano in tanti, e il prezzo sale
fra l'uscita delle liste e il giorno del cambio.

* Chang, Hong e Liskovich, «Regression Discontinuity and the Price Effects of Stock Market Indexing», *Review of Financial Studies* 28
  (2015); versione di lavoro NBER w19290 (https://www.nber.org/papers/w19290). **Non riletto in questa scheda**: la regola viene dalla
  riga del registro e dal revisore del 4 dicembre.

## 2. La forma

**C**, **comprato**, con due cambi scritti qui: i titoli non sono dell'S&P 500 (sono quelli delle liste del Russell) e l'uscita è
all'**asta di chiusura del giorno della ricostituzione** (quando i fondi indice comprano), non dopo un numero fisso di giorni.

## 3. L'evento esatto

* **Cos'è:** un'azienda che nelle **liste preliminari** della ricostituzione di FTSE Russell di un anno sta fra le uscite dal Russell 1000
  **e** fra le entrate nel Russell 2000 (scende di indice). Un evento per azienda e per anno, nove giugni dal 2016 al 2024.
* **Quando è pubblico:** le liste preliminari escono dopo la chiusura del venerdì indicato nel calendario di FTSE Russell di quell'anno
  (fra fine maggio e inizio giugno). Le date di ogni anno (classifica, prima lista, ricostituzione) si copiano dal calendario pubblicato da
  FTSE Russell in un file, prima del calcolo.
* **Ingresso:** all'apertura del primo giorno di borsa dopo la prima lista si compra il titolo per il 2% del conto e si vende lo SPY per lo
  stesso valore, se la chiusura del giorno prima è almeno 5 dollari e il titolo ha le barre di Alpaca.
* **Uscita:** all'asta di chiusura del giorno della ricostituzione (l'ultimo venerdì di giugno, o quello del calendario).
* Al massimo 40 eventi aperti: se in un anno sono di più, i primi 40 in ordine alfabetico; gli altri si saltano e si contano.

## 4. I dati

* **Le liste preliminari** di FTSE Russell (file PDF delle entrate e delle uscite, pubblici quando escono): per gli anni passati le copie
  archiviate del sito di FTSE Russell (per esempio sul Wayback Machine). **Caricatore nuovo** (dai PDF a un file di simboli, fuori dal
  repository). Un anno senza la lista preliminare si salta e si scrive (non si sostituisce con la lista finale, che si sa dopo).
* **Se le copie non bastano:** lo storico dei membri del Russell 1000 e 2000 si compra da FTSE Russell (licenza dei dati degli indici,
  prezzo su richiesta: stima di migliaia di dollari l'anno, non verificata). Si chiede al proprietario prima di qualsiasi spesa. Le
  posizioni dei fondi iShares IWB e IWM (gratis, per data) servono solo come controllo delle liste, non per il segnale.
* Prezzi giornalieri di Alpaca, aziende sparite comprese (nel lavoro di GitHub).

## 5. La famiglia

**«entrate e uscite dagli indici»** (prova 8), con la I90.

## 6. La previsione scritta prima (non decide)

Nessun t stimato. Il revisore del 4 dicembre l'aveva scartata così: solo 9 giugni nel 2016-2024; la classifica rifatta da noi sbaglia
proprio vicino al posto 1000 (qui si usano le liste vere, non la classifica); gli studi recenti dicono che l'effetto si sta spegnendo.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Le liste preliminari, non le finali:** si sa solo quello che è pubblico al momento dell'ingresso. Le correzioni dei venerdì dopo non
  cambiano niente (un'azienda tolta dopo resta comprata fino all'uscita).
* **I costi** dei titoli fuori dall'S&P 500: come la prova 62 (metà scarto 15 punti base e slittamento 5 per lato) dove non c'è lo scarto
  misurato; la versione con i costi doppi.
* **La copertura con lo SPY** (la forma), non con l'IWM: il risultato contiene anche le piccole contro le grandi.
* **Solo chi scende**: chi sale dal 2000 al 1000 (il verso opposto) sarebbe un'altra variante.
