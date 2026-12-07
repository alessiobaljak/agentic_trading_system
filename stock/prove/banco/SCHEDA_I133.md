# Scheda I133 — chi compra un'altra azienda pagando con le proprie azioni

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I133 di
`REGISTRO.md`, lotto 3 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi compra un'altra azienda pagando con le proprie azioni rende meno del mercato nell'anno dopo: le azioni usate per pagare erano care.

* Savor e Lu, «Do Stock Mergers Create Value for Acquirers?», *Journal of Finance* 64 (2009), letto in parte: tabella VII, chi paga in
  azioni e chiude l'affare −6,3% l'anno a 1 anno (t −3,26), annunci 1978-2003; per i contanti niente.
* Moeller, Schlingemann e Stulz, NBER w9523 (https://www.nber.org/papers/w9523, letto per intero): con il portafoglio mensile (il solo
  metodo negoziabile) nessuna perdita per chi compra (tabella 6: −0,041% al mese, p 0,664; pagate in azioni +0,087%).
* Mortal e Schill, *JFQA* 50 (2015), solo il riassunto: la perdita va con la crescita degli attivi.
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 7, e allegato C.

## 2. La forma

**C**, **venduto allo scoperto** il titolo di chi compra e comprato lo SPY, **N = 252** giorni di borsa (un anno, la tenuta della tabella VII).

## 3. L'evento esatto

* **Cos'è:** il **primo modulo 425** della SEC (le comunicazioni su un'acquisizione pagata con titoli registrati: si deposita solo quando
  chi compra offre le sue azioni, in tutto o in parte) **depositato da** un membro dell'S&P 500 con una **società oggetto** diversa da sé.
  Per ogni coppia (chi deposita, società oggetto) conta il primo modulo; i seguenti sono ripetizioni.
* **Fuori:** se nei 5 giorni di borsa prima o dopo anche la società oggetto, membro dell'S&P 500, deposita un 425 con oggetto il primo
  (fusione alla pari, chi compra non è chiaro): si salta e si conta.
* **Quando è pubblico:** l'ora di accettazione della SEC del modulo, in ora di New York: prima delle 9:30 si entra la stessa mattina,
  altrimenti all'apertura del giorno di borsa dopo.
* **Il verso:** venduto allo scoperto il titolo per il 2% del conto, comprato lo SPY per lo stesso valore; chiuso all'apertura dopo 252
  giorni di borsa (prima, se il titolo sparisce, come la prova 70).
* Un titolo con una posizione aperta non ne apre un'altra (un secondo affare si salta e si conta). Al massimo 40 eventi aperti.

## 4. I dati

* **Caricatore nuovo (piccolo):** gli indici trimestrali di EDGAR (`full-index/AAAA/QTRn/form.idx`) dal 2015 al 2024, i moduli 425, e per
  quelli che toccano un membro dell'S&P 500 l'intestazione del deposito (le sezioni «FILED BY» e «SUBJECT COMPANY» e l'ora di
  accettazione). Gratis, con le regole della SEC dei caricatori già nel repository (`dati/bilanci.py`: intestazione con il nome del
  programma, al massimo 10 richieste al secondo). I codici CIK dei membri: `universo/codici_sec.csv`.
* Prezzi di Alpaca, membri dell'S&P 500 come le prove 30 e 70. Eventi dal 2016 al 31 dicembre 2024 (gli ultimi chiusi a quella data).

## 5. La famiglia

**«conti delle aziende»** (prove 31, 39 e 41): lo scettico scrive che questa idea è una variante dell'emissione netta (prova 39) e della
crescita degli attivi, da giudicare nella stessa famiglia.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 7): t atteso con i costi **circa 0,3-0,6**; nel caso più favorevole
(Savor e Lu, metà dell'effetto, costi della prova 39) Sharpe 0,22 e t 0,65; solo nelle grandi t circa 0,27.

## 7. I punti che la forma lascia aperti, chiusi prima

* **«In azioni»** vuol dire qui «in tutto o in parte in azioni»: il modulo 425 non dice la parte in contanti. È la lettura che non sceglie
  con informazioni che al momento dell'ingresso non ci sono.
* **All'annuncio, non alla chiusura dell'affare:** Savor e Lu misurano chi chiude; al momento dell'ingresso non si sa chi chiuderà, quindi
  si prendono tutti gli affari annunciati.
* **Prestito dei titoli venduti 0,5% l'anno** (la forma): grandi aziende, facili da prendere in prestito.
* **Il modulo 425 può arrivare qualche ora dopo il comunicato:** si entra dopo, mai prima.
* **Il periodo dello studio finisce nel 2003**: il 2016-2024 è fuori dal suo campione.
