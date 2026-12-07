# Scheda I134 — i voti del Senato sulle leggi che toccano i settori

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I134 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

I senatori degli stati dove un settore è importante conoscono meglio una legge che lo tocca. Se votano sì più degli altri, la legge è
buona per il settore; se votano no più degli altri, è cattiva. Il mercato se ne accorge nei mesi dopo.

* Cohen, Diether e Malloy, «Legislating Stock Prices», *Journal of Financial Economics* 110 (2013); versione di lavoro NBER w18291
  (https://www.nber.org/papers/w18291), testo intero letto dallo scettico: voti finali del Senato su leggi che passano (1989-2008); legge
  assegnata a una o più delle 49 industrie di Fama e French con parole chiave (appendice); senatore «interessato» se l'industria è fra le
  prime 3 del suo stato; segno = quota di sì degli interessati − quota di sì degli altri; il mese dopo il voto comprate le industrie delle
  leggi buone e vendute quelle delle cattive (tavola III: 0,76% al mese, alfa a 4 fattori 0,92%, t 3,01; quasi tutto dal lato venduto).
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 8, e allegato C.

## 2. La forma

**D** con il lato venduto, come la prova 33: i settori delle leggi buone comprati, quelli delle cattive venduti, 49% del conto per lato.

## 3. Il segnale esatto

* **I fondi** (esistenti nel 2016): XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE. Ogni industria di Fama e French va in un settore con
  una tabella fissa, scritta in un file prima del calcolo.
* **Le leggi:** i voti del Senato «On Passage of the Bill», «On the Conference Report» e «On the Joint Resolution» con più sì che no.
  Una legge va a un'industria se nel suo testo (la versione votata) il numero di volte di una parola chiave di quell'industria supera
  l'85° percentile del numero di volte di quella parola in tutte le leggi (la regola dello studio, appendice A.1); le parole chiave sono
  quelle dello studio (punto 4: non sono pubbliche intere).
* **I senatori interessati:** per ogni stato, le 3 industrie con la capitalizzazione più alta delle aziende dell'S&P 500 con sede nello
  stato (indirizzo della SEC, codice SIC della SEC, alla fine dell'anno prima del voto); interessato chi ha l'industria della legge fra le 3.
* **Il segno:** quota di sì degli interessati − quota di sì degli altri; sopra zero buona, sotto zero cattiva; zero o nessun interessato:
  niente.
* Alla chiusura dell'ultimo giorno di borsa del mese, per ogni settore: la somma dei segni (+1 buona, −1 cattiva) delle leggi votate nel
  mese. **Comprati i settori con la somma positiva, venduti allo scoperto quelli con la somma negativa**, pesi uguali dentro ogni lato;
  i mesi senza tutti e due i lati in contanti (come lo studio). Si tiene un mese.

## 4. I dati

* **Caricatori nuovi**, tutti gratis: i voti del Senato (Voteview, file dei voti e dei senatori con lo stato); il testo delle leggi (GovInfo,
  file in blocco); per le aziende, sede e codice SIC dall'elenco della SEC (la funzione `sede` del caricatore `dati/fatti_sec.py` del
  lotto 2, in lavorazione il 7 dicembre: dà la sede di oggi, non quella dell'epoca); la tabella dai
  codici SIC alle 49 industrie dal sito di French. Capitalizzazione con le azioni della prova 39 e le chiusure di Alpaca.
* Chiusure rettificate di Alpaca dei 10 fondi; DTB3 di FRED. Voti dal dicembre 2015 al novembre 2024.
* **Dato che manca:** l'elenco intero delle parole chiave delle 49 industrie. L'appendice dello studio (A.1, tabella A1, letta qui nel testo
  NBER) ne mostra solo 3 industrie e scrive che gli autori danno l'elenco intero a richiesta. Costa niente, ma è una richiesta a persone
  esterne: la decide il proprietario.

## 5. La famiglia

**«settori»** (prova 33), con la I126.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 8): t atteso con i costi **circa 0,25-0,45**; già nello studio lo
Sharpe è circa 0,56; oggi le leggi votate così sono meno; pochi mesi utili.

## 7. I punti che la forma lascia aperti, chiusi prima

* **10 settori e non 49 industrie:** più grossolani; il lettore lo dice «una prova diversa, non una replica». È la sola via con i fondi.
* **Le aziende dell'S&P 500 e non tutte** per le prime 3 industrie di ogni stato: gli stati senza nessuna azienda dell'S&P 500 hanno
  senatori non interessati a niente.
* **Un mese di tenuta** (la tavola III non lo dice chiaro; «probabilmente un mese» secondo il lettore).
* **Le parole chiave** sono quelle dello studio, non riscritte: senza l'elenco intero degli autori la prova non parte. Un elenco scritto da
  noi (prima del calcolo) sarebbe un'altra regola, da far decidere al proprietario.
