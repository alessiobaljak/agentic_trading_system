# Scheda I151 — gli 8-K depositati di notte

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I151 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le aziende depositano le notizie difficili quando l'attenzione è bassa (dopo le 17:30, quando la SEC le tiene in coda fino alle 6:00 del
mattino dopo): il prezzo le incorpora più lentamente, e il ritardo si recupera nel primo giorno di borsa.

* Cuñat e Groen-Xu, «Timing Complex News to Target Attention», LSE FMG DP876 (marzo 2023, la versione successiva di «Night Fever»,
  https://www.fmg.ac.uk/sites/default/files/2023-06/DP876.pdf), testo intero: tabella 6. Notizie che salgono: dalla chiusura all'apertura
  +0,425% di notte contro +0,629% del gruppo delle 16:30-17:29, a un giorno +1,01% contro +1,28%; notizie che scendono: −0,101% contro
  −0,314% all'apertura, −0,92% contro −1,24% a un giorno; dal secondo-terzo giorno nessuna differenza. Fuori le voci 2.02, 1.03 e Reg FD.
* La tabella divide le notizie per il segno a 10 giorni (il futuro): **lo studio non dà un segnale usabile**. Il segno qui sotto è una
  regola nostra, scritta prima.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 25, e allegato C.

## 2. La forma

**Nessuna delle cinque senza cambiarla.** La più vicina è la **C** (2% del conto, SPY dall'altra parte), ma **in giornata**: ingresso alle
9:35 e uscita all'asta di chiusura dello stesso giorno, perché il segno si conosce solo dopo l'apertura e il ritardo dello studio finisce
entro il primo giorno.

## 3. L'evento esatto

* **Cos'è:** un modulo 8-K (non 8-K/A) di un membro dell'S&P 500 **accettato da EDGAR fra le 17:30 e le 6:00** (ora di New York, fine
  settimana compreso). Fuori i moduli con le voci 2.02, 1.03 o 7.01 (risultati, fallimenti, Reg FD: come lo studio) e quelli depositati dal
  quarto giorno lavorativo dopo la data dell'evento (`reportDate`) in poi (lo studio toglie i depositi alla scadenza o oltre). Più moduli
  dello stesso titolo nella stessa notte: un evento.
* **Giorno 1:** il primo giorno di borsa che comincia dopo la pubblicazione delle 6:00.
* **Il segno (regola nostra):** il rendimento dalla chiusura del giorno di borsa prima alla chiusura della prima barra da 5 minuti del giorno
  1 (9:30-9:35). Positivo: si compra; negativo: si vende allo scoperto; zero: niente.
* **Ingresso:** alle 9:35, al prezzo di chiusura di quella barra (come la prova 72), 2% del conto; lo SPY dall'altra parte alle 9:35.
* **Uscita:** all'asta di chiusura del giorno 1. Al massimo 40 eventi aperti.

## 4. I dati

* SEC EDGAR, i file `submissions` (già letti da `dati/bilanci.py`): ora di accettazione, voci e `reportDate`. Una funzione in più, non un
  caricatore nuovo.
* Barre da 1 minuto di Alpaca del titolo e dello SPY nei giorni 1 (il caricatore dei minuti per gli eventi, `dati/eventi_minuti.py`,
  esteso a queste date) e chiusure giornaliere. Eventi dal 4 gennaio 2016 al 31 dicembre 2024.

## 5. La famiglia

**«notizie»** (prove 28, 29, 46, 53 e 56): la reazione lenta a una notizia dell'azienda. Quella famiglia ha già aperto il periodo chiuso
(prova 29): se passa, la conferma viene solo dai giorni in avanti.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 25): t atteso con i costi **da −2 a −4**. Quasi tutto il ritardo sta
prima dell'apertura, dove lo scarto è largo (prova 36 e misura 36b: circa 20 punti base per lato fuori seduta); dall'apertura, anche
conoscendo il segno, resta circa 0,08 punti.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il segno dalla prima barra:** è il segno noto in tempo reale che lo scettico chiede; il segno a 10 giorni dello studio è il futuro.
* **La coda delle 17:30-6:00** non è verificata per il 2016-2024: la scelta usa comunque l'ora di accettazione, come lo studio.
* **I costi alle 9:35** dopo una notizia notturna sono più alti della media: i costi della forma (lo scarto misurato) e la versione con i
  costi doppi.
* **Uscita al giorno 1:** le differenze dello studio sono significative a un giorno per tutte e due le parti e si chiudono dopo.
