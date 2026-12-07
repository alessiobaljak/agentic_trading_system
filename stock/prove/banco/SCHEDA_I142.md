# Scheda I142 — i cambi di statuto (8-K voce 5.03)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I142 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le modifiche allo statuto annunciate con l'8-K (voce 5.03) portano un'informazione che il prezzo incorpora lentamente.

* «Reading the Bylaws: Event-Anchored Governance Amendments from 8-K Item 5.03»: **solo su SSRN, non letto**; nessuna regola e nessun
  numero verificato.
* L'unica fonte leggibile: Lerman e Livnat, «The New Form 8-K Disclosures» (università di New York,
  https://pages.stern.nyu.edu/~jlivnat/f8k%20current.pdf, 8-K del 2005-2006): 2'720 depositi con la voce 5.03 (tabella 1); deriva a 30, 60
  e 90 giorni −0,02%, +0,17% e +0,04%, nessuna significativa (tabella 3, pannello D); volume +32-37% e volatilità 1,93 volte (tabelle 4-5).
* La seconda parte della riga (i piani azionari dei dipendenti, Babenko e Sen) **non** si prova qui: vedi il punto 7.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 16, e allegato C.

## 2. La forma

**C**, **comprato**, **N = 60** giorni di borsa (la finestra di mezzo della tabella 3 di Lerman e Livnat).

## 3. L'evento esatto

* **Cos'è:** un modulo 8-K (non 8-K/A) di un membro dell'S&P 500 con la voce **5.03** fra le sue voci. Fuori i moduli che hanno anche la
  voce 2.02 (risultati: è la famiglia del comunicato, non questa).
* **Quando è pubblico:** l'ora di accettazione della SEC, in ora di New York: prima delle 9:30 si entra la stessa mattina; fra le 9:30 e le
  17:30 all'apertura del giorno di borsa dopo; dopo le 17:30 il modulo esce alle 6:00 del giorno lavorativo dopo, quindi all'apertura di
  quel giorno (o del primo giorno di borsa dopo).
* **Il verso:** comprato il titolo per il 2% del conto e venduto lo SPY per lo stesso valore; chiuso all'apertura dopo 60 giorni di borsa.
* Un titolo con una posizione aperta non ne apre un'altra (si salta e si conta). Al massimo 40 eventi aperti.

## 4. I dati

* SEC EDGAR, i file `submissions` di ogni azienda (già letti da `dati/bilanci.py` per le voci 2.02): moduli, voci, data di deposito e ora
  di accettazione. Serve solo una funzione in più che tenga la voce 5.03 e l'ora: non un caricatore nuovo.
* Prezzi di Alpaca, membri dell'S&P 500 come le prove 30 e 70. Eventi dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**Nuova: «eventi dai depositi della SEC»** (con la I132): un modulo della SEC su un'azienda come evento, fuori dai conti e dai dirigenti.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 16): t atteso con i costi **circa 0,5**. L'unico studio letto dice
zero in media dopo il deposito; il piccolo guadagno (+0,29%, solo al 10%) arriva prima che il deposito sia pubblico.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il verso:** lo studio non leggibile non lo dice; si compra perché i soli numeri letti (Lerman e Livnat, tabella 3) sono tutti di poco
  positivi. È una scelta fatta prima e senza dati nostri.
* **Tutti i cambi di statuto insieme:** senza leggere il testo non si distingue un cambio che toglie diritti agli azionisti da uno tecnico
  (o dal cambio dell'esercizio, che sta nella stessa voce). Leggere il testo sarebbe un'altra variante.
* **I piani azionari dei dipendenti (ESPP):** il segnale (azioni emesse con il piano / azioni in circolazione) sta nel testo dei 10-K; un
  campo XBRL adatto non è verificato. Il dato è gratis (EDGAR) ma va estratto dal testo: è lavoro, non spesa. Non entra in questa variante.
* **60 giorni di borsa:** la finestra di mezzo fra le tre dello studio letto (30, 60 e 90).
