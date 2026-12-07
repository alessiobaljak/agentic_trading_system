# Scheda I48 — i titoli di Stato a due anni dopo ogni asta del Tesoro

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I48 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Prima di ogni asta del Tesoro americano i dealer devono prepararsi a comprare molti titoli nuovi: i prezzi dei titoli di Stato scendono
nei giorni prima e risalgono nei giorni dopo, anche se la data e la quantità sono note in anticipo.

* Lou, Yan e Zhang, «Anticipated and Repeated Shocks in Liquid Markets», *Review of Financial Studies* 26 (2013), copia della LSE:
  https://researchonline.lse.ac.uk/id/eprint/43120/ (letta il 7 dicembre, sezione A.2 e tabella V): la strategia sul titolo a 2 anni,
  venduto nei t giorni prima di ogni asta e comprato nei t giorni dopo (con la copertura dei tassi con il buono a 6 mesi e il titolo a 10
  anni), con t = 10 rende 8,62 punti base a asta (t 3,65), Sharpe 1,08 (1,44 nel 1998-2008); tabella III: sul titolo a 5 anni i 5 giorni
  dopo l'asta rendono 22,54 punti base più dei 5 giorni prima (t 3,67).
* Fleming, Liu e Nguyen, Federal Reserve Bank of New York Staff Report 1188 (rivisto ottobre 2026, letto il 20 novembre): dopo il 2014
  l'effetto «si indebolisce molto».

## 2. La forma

**B**, passo **giornaliero**, con **SHY** (titoli di Stato americani da 1 a 3 anni, il fondo più vicino al titolo a 2 anni) al posto
dello SPY. **Il banco va allargato** con il parametro del fondo (lo stesso che chiedono la I105 e la I119).

## 3. Il segnale esatto

* **Le aste:** tutte le aste del Tesoro con «security_type» = «Note» e «security_term» = «2-Year» (fuori i titoli a tasso variabile, che
  hanno «FRN»), dalla banca dati Fiscal Data del Tesoro, con la data dell'asta («auction_date»). La data e la quantità sono pubbliche
  prima (annuncio circa una settimana prima, calendario trimestrale); il risultato esce verso le 13:00 di New York, prima della chiusura.
* **Dentro** (SHY al 98%) alle chiusure del giorno dell'asta (g0) e delle 9 sedute dopo (g1-g9): si compra all'apertura di g1 e si vende
  all'apertura di g11 (dentro per le 10 sedute g1-g10). Se un'altra asta a 2 anni cade dentro, il conto riparte da lei.
* **Fuori** (contanti) in tutti gli altri giorni.

## 4. I dati

* Fiscal Data del Tesoro americano:
  https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query (gratuito, senza chiave, aste dal 31
  ottobre 1979; campi auction_date, announcemt_date, security_type, security_term, ...). **Caricatore nuovo, piccolo**
  (`stock/dati/aste_tesoro.py`): le aste a 2 anni dal 2015 al 2024.
* SHY di Alpaca, DTB3 del banco. Decisioni dal 4 gennaio 2016.

## 5. La famiglia

**«obbligazioni del Tesoro a fine mese»** (prova 66): le aste a 2 anni cadono nell'ultima settimana del mese e i 10 giorni dopo
coprono la fine del mese, cioè quasi gli stessi giorni della prova 66 sugli stessi titoli. Messa nella stessa famiglia (la lettura più
prudente: una sola apertura del periodo chiuso per le due).

## 6. La previsione scritta prima (non decide)

Dalla riga del registro (20 novembre): lo studio più recente (Fleming, Liu e Nguyen) dice che dopo il 2014 l'effetto si indebolisce molto
anche sui 10 giorni intorno all'asta; dentro le ore dell'asta restano 0,3-0,9 punti base, sotto i costi di un fondo; il nostro periodo è
tutto dopo il 2014. Un fondo a 2 anni oscilla poco: anche con l'effetto intero lo Sharpe oltre i contanti fatica a stare sopra quello
dello SPY.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il lato venduto prima dell'asta e la copertura dei tassi non ci sono**: la forma tiene il fondo o i contanti. Resta la metà «dopo
  l'asta». È la semplificazione più grossa.
* **SHY al posto del titolo a 2 anni appena emesso**: lo studio scrive che i titoli vecchi sono quasi uguali ai nuovi.
* **Il titolo a 2 anni e 10 giorni**: la strategia dello studio, non il titolo a 5 anni con 5 giorni (che ha solo il confronto prima e
  dopo, non una strategia).
* **Dall'apertura dopo l'asta**: lo studio misura da chiusura a chiusura; si perde la notte dopo l'asta.
* **Il secondo campione (1994-2015, `METODO.md` sezione 4)**: SHY parte nel 2002; se l'idea passa uno dei due esami, si calcola anche il
  2002-2015 prima del revisore; il 2002-2008 è il campione dello studio: si legge e basta.
