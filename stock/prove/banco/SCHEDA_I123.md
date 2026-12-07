# Scheda I123 — fuori dallo SPY per 15 sedute dopo una sorpresa restrittiva della Fed

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I123 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando la Fed decide un tasso più alto di quello che i future sui fondi federali si aspettavano (sorpresa «restrittiva»), la borsa
continua a scendere per settimane, non solo il giorno del comunicato: il capitale si sposta piano. Chi tiene l'indice tutto l'anno e
sta fuori nelle 15 sedute dopo ogni sorpresa restrittiva evita quella discesa.

* Neuhierl e Weber, «Monetary Momentum», NBER Working Paper 24748 (2018),
  https://www.nber.org/system/files/working_papers/w24748/w24748.pdf (letto il 7 dicembre): sezione 2, equazioni 1 e 2 (la sorpresa dai
  future sui fondi federali in una finestra di 30 minuti, come Kuttner 2001); sezione F e tabella 7, colonna 8: tenere il mercato tutto
  l'anno e venderlo allo scoperto per 15 giorni dopo ogni sorpresa restrittiva, «implementable in real time», Sharpe 0,46 contro 0,31
  (1994-2009, solo le riunioni programmate).
* Versione 2020: https://bfi.uchicago.edu/wp-content/uploads/BFI_WP_202039.pdf.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **giornaliero**. Tenere lo SPY più venderlo per lo stesso valore vuol dire stare a zero: nella
forma B è «fuori».

## 3. Il segnale esatto

* **Gli eventi:** i comunicati delle riunioni **programmate** della Fed di `stock/dati/fomc.py` (71 nel 2016-2024; fuori le riunioni
  straordinarie, come lo studio), ognuno con la riga del foglio «Statements» della banca dati USMPD con la stessa data e «Unscheduled» =
  0.
* **La sorpresa:** la colonna **MP1** di quella riga (punti percentuali): la variazione del tasso atteso per la riunione, dai future sui
  fondi federali, nella finestra da 10 minuti prima a 20 minuti dopo il comunicato. **Restrittiva se MP1 > 0** (stretto).
* **Fuori:** alle chiusure del giorno del comunicato (g0) e delle 14 sedute dopo (g1-g14) il segnale è spento: si vende all'apertura di
  g1 e si ricompra all'apertura di g16 (fuori per le 15 sedute g1-g15). Una nuova sorpresa restrittiva dentro quelle sedute fa ripartire
  il conto da lei.
* **Dentro** (SPY al 98%) in tutti gli altri giorni, anche dopo le sorprese espansive o nulle.
* **Quando è pubblica:** la sorpresa è un movimento di prezzo dei future visibile circa 20 minuti dopo il comunicato (14:00 o 14:15 di New
  York), prima della chiusura dello stesso giorno. La banca dati la raccoglie dopo: nella prova MP1 porta la data del comunicato (visibile
  alla chiusura di quel giorno).
* **MP1 mancante** per una riunione programmata: si conta, e si tratta come non restrittiva (dentro).

## 4. I dati

* **USMPD** (U.S. Monetary Policy Event-Study Database) della Fed di San Francisco: https://www.frbsf.org/wp-content/uploads/USMPD.xlsx,
  gratuito, senza chiave; aggiornato il 30 ottobre 2026; 280 righe di comunicati dal 4 febbraio 1994 al 28 ottobre 2026 (fonte dei dati:
  LSEG Tick History). **Caricatore nuovo, piccolo** (`stock/dati/sorprese_fed.py`): legge dal foglio «Statements» solo Date, Unscheduled
  e MP1, e toglie le righe dal 1° gennaio 2025.
* `stock/dati/fomc.py` (già nostro), SPY di Alpaca, DTB3 del banco.
* Per il demo, più avanti: servirebbero i future sui fondi federali in tempo reale (CME, quotazioni ritardate gratuite); non serve alla
  prova.

## 5. La famiglia

**«banca centrale»** (prove 7, 9, 14 e 54).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN.md`, allegato 8): nello studio la parte dopo le sorprese restrittive non è significativa (−0,76%
dal giorno −15 al +15, t −0,69, tabella 3); il guadagno del titolo viene dalle sorprese espansive; tabella 7: 0,31 contro 0,46. Nella
versione 2020 (dicembre 2015 - marzo 2019) media al giorno 0,05% contro 0,06%. Stima: t atteso 1,8-1,9 con l'effetto intero, circa 1
dopo il calo. Ma e Zhang (2023) trovano il contrario.

## 7. I punti che la forma lascia aperti, chiusi prima

* **MP1 della banca dati della Fed al posto del calcolo dello studio**: è la stessa misura (future del mese, scalata per i giorni che
  restano, con il contratto del mese dopo negli ultimi giorni del mese) fatta da altri; non si ricalcola.
* **La finestra del solo comunicato** (30 minuti), non quella che comprende la conferenza stampa: lo studio misura la sorpresa del
  comunicato.
* **15 sedute** e nessun altro numero: la colonna 8 della tabella 7, l'unica regola che lo studio dice eseguibile in tempo reale.
* **Dall'apertura dopo**: lo studio vende dal giorno dopo il comunicato; la forma B esegue all'apertura del giorno dopo.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: se l'idea passa uno dei due esami, si calcola anche quello prima del
  revisore; il 1994-2009 è il campione dello studio (si legge e basta), il 2010-2015 viene dopo.
