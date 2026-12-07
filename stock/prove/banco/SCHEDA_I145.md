# Scheda I145 — l'attenzione misurata con le visite a Wikipedia

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I145 di
`REGISTRO.md`, lotto 6 della coda della prova sui dati (dati da procurare). Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Le visite alla pagina Wikipedia di un'azienda misurano quanta attenzione riceve. Le azioni con l'aumento di visite più forte nella
settimana rendono di più la settimana dopo di quelle con l'aumento più debole.

* Pyun, «The Wikipedia Effect», *Economics Letters* 241 (2024), doi 10.1016/j.econlet.2024.111836: testo non aperto; dalla scheda
  RePEc (https://ideas.repec.org/a/eee/ecolet/v241y2024ics0165176524003203.html) e da due riassunti di terzi: ogni settimana i titoli in
  tre gruppi per la **variazione** delle visite, comprato il gruppo con l'aumento più forte, venduto quello con il più debole; il
  ribilanciamento settimanale è «cruciale»; alfa significativo al 5-10%; ottobre 2016 - dicembre 2023.
* Storms, Kapraun e Rudolf, «In Search of Alpha» (2015, copia WHU letta dallo scettico): usa le ricerche su Google, non Wikipedia, e
  compra l'attenzione **bassa**: è un'altra idea, qui non si usa.
* Lo studio sul Russell 1000 citato nella scheda del giro su SSRN non si legge fuori da SSRN: non si usa.

## 2. La forma

**A** (un segnale per titolo, comprati e venduti), passo **settimanale** (ogni venerdì alla chiusura, o il giorno prima se il venerdì la
borsa è chiusa).

## 3. Il segnale esatto

* **La pagina di ogni titolo:** da Wikidata, l'elemento con la proprietà «ticker symbol» (P249) uguale al simbolo, con la borsa (P414)
  NYSE o Nasdaq; la sua pagina della Wikipedia inglese (sitelink «enwiki»). Un simbolo senza pagina, o con più di una, non ha segnale
  (si conta). Le pagine che rimandano a un'altra (redirect) non si sommano.
* **Le visite:** quelle giornaliere della pagina, Wikipedia inglese, tutti gli accessi, solo persone («agent=user»).
* **La settimana della decisione D:** V1 = somma delle visite dei 7 giorni (in tempo universale) che finiscono il giovedì prima di D;
  V0 = somma dei 7 giorni prima.
* **Il segnale:** ln(V1 + 1) − ln(V0 + 1).
* **Il verso:** **+1**: comprato il 20% con l'aumento più forte, venduto allo scoperto il 20% con il più debole, al massimo 50 per lato.
* **Quando è pubblico:** le visite di un giorno sono complete alla mezzanotte in tempo universale (le 19 o le 20 di New York) e l'archivio
  le dà dal giorno dopo: il giovedì è noto alla chiusura del venerdì.

## 4. I dati — la sezione che decide se la prova si fa

* **Le visite, gratis:** l'interfaccia di Wikimedia
  `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/<pagina>/daily/<inizio>/<fine>`, senza
  chiave, dati per pagina **dal 1° luglio 2015**: bastano per tutto il 2016-2024. Le richieste vogliono un User-Agent: si usa un nome
  generico del progetto, senza dati personali (come `stock/dati/quotazioni.py`); se Wikimedia lo rifiuta, si chiede al proprietario.
* **Le pagine:** Wikidata, interrogazione SPARQL gratuita (https://query.wikidata.org/sparql).
* **Caricatore nuovo** (`stock/dati/wikipedia.py`): la tabella simbolo → pagina (una volta, scritta nel repository con la data) e le visite
  giornaliere dei membri dell'S&P 500 passati dal 2016 (circa 650 pagine, una richiesta ciascuna), fuori dal repository come i prezzi.
* Prezzi di Alpaca, DTB3 del banco. Decisioni dal primo venerdì di gennaio 2016.

## 5. La famiglia

**«volume insolito»** (con la I146): l'attenzione, qui misurata con le visite invece che con gli scambi.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 19, e allegato C): t per noi con i costi fra −4 e −1,5; con il giro
settimanale circa due terzi dei titoli di ogni lato cambiano ogni settimana, circa 5% l'anno di costi; nella famiglia gli effetti hanno
segni opposti (Google: rende l'attenzione bassa; Wikipedia: rende l'aumento).

## 7. I punti che la forma lascia aperti, chiusi prima

* **La misura esatta di Pyun non si legge**: la variazione semplice da una settimana alla precedente, in logaritmi (+1 per le pagine
  senza visite), è la lettura più semplice del «cambio delle visite».
* **Il 20% per lato** (forma A) al posto dei terzi dello studio.
* **La tabella delle pagine è di oggi** (Wikidata adesso): un'azienda uscita dall'indice o rinominata può non trovarsi; si conta, non si
  corregge a mano.
* **Il 2016-2023 è dentro il campione di Pyun**: non è una conferma.
* Nessun secondo campione: i dati per pagina partono nel luglio 2015.
