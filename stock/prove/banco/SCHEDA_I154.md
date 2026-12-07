# Scheda I154 — il momento geografico delle multinazionali americane

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I154 di
`REGISTRO.md`, lotto 2 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

**In breve per il proprietario: la versione dello studio chiede un dato che non esiste gratis** (i rendimenti dei settori paese per
paese). Sotto c'è la regola pronta, cosa manca, dove si compra, e le versioni gratuite possibili, che però cambiano l'idea.

## 1. L'idea e la fonte

Un'azienda americana che vende molto all'estero risente delle notizie dei paesi dove vende; il suo prezzo le incorpora con un mese di
ritardo. Si misura con i rendimenti, nei paesi dove l'azienda vende, **del suo settore**, pesati per le sue vendite in ogni paese.

* Finke e Weigert, «Does Foreign Information Predict the Returns of Multinational Firms Worldwide?», ottobre 2015 (poi *Review of Finance*
  21, 2017), copia dell'università di San Gallo: https://ux-tauri.unisg.ch/RePEc/usg/sfwpfi/WPF-1519.pdf (paragrafi 2.2 e 3.1, tabelle 2
  e 3). È la replica su 22 paesi dello studio di Huang (*Review of Financial Studies* 2015), di cui si leggono solo riassunti.

## 2. La forma

**A**, passo **mensile**.

## 3. Il segnale esatto (la versione dello studio)

* **Quando:** alla chiusura dell'ultimo giorno di borsa di ogni mese (giorno D).
* **Le vendite per paese:** dal bilancio annuale dell'esercizio più recente **chiuso almeno 6 mesi prima di D** e depositato prima di D
  (nota 13 dello studio),
  la quota delle vendite in ogni paese estero c (vendite in patria escluse; aziende con il 100% delle vendite in patria: nessun segnale).
* **Il segnale** = somma, sui paesi esteri c, di (quota delle vendite in c) × (rendimento del **settore dell'azienda nel paese c** nel mese
  che finisce a D, in dollari).
* **Il verso:** si compra il 20% con il segnale **più alto**, si vende allo scoperto il 20% **più basso**; al massimo 50 per lato.

## 4. I dati: cosa c'è e cosa manca

* **Manca (a pagamento): i rendimenti mensili dei settori paese per paese** (lo studio: 19 supersettori in 59 aree, da Datastream). Si
  comprano come indici di settore per paese da **MSCI** (indici per paese e settore GICS) o da **LSEG Datastream** o **FactSet**; il
  prezzo non è pubblico (solo su richiesta), quindi **non ho un numero verificato**. Con gli ETF di paese gratuiti si ha solo il mercato
  del paese, non il settore.
* **Si fa con lavoro (gratis): le vendite per paese.** Sono nei bilanci annuali con le «dimensioni» geografiche dell'XBRL, che **non**
  stanno nei fatti delle aziende (`companyfacts`) ma nei pacchetti «Financial Statement and Notes» della SEC (trimestrali, dal 2009).
  Serve un caricatore nuovo, e le etichette non sono uguali fra aziende («Europa», «Asia», paesi singoli): gli autori le hanno ripulite a
  mano.
* Prezzi delle azioni americane: Alpaca.

## 5. La famiglia

**«notizie»** (come la prova 56: informazione che passa con ritardo fra mercati legati). Quella famiglia ha già aperto il periodo chiuso
(prova 29).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 28): t **circa 0** con i nostri costi (fra −0,2 e +0,9); una replica
del 2024 (Bae, Da e Zurita) trova che i settori esteri non prevedono più (t 0,84 con i controlli). Nello studio letto, Nord America,
2001-2013: 0,82% al mese (t 2,22).

## 7. I punti aperti, chiusi prima

* **Le versioni gratuite cambiano l'idea:** (a) il **mercato** del paese (ETF di paese) pesato per le vendite: lo studio stesso (tabella 3,
  pannello B) trova che **non prevede** (t 0,26 su tutti i paesi, −1,25 in Nord America); (b) i **settori per regione** (ETF di settore
  europei o asiatici): una versione più grossolana che gli autori non hanno mai provato. Nessuna delle due si calcola senza un sì del
  proprietario, perché sono idee diverse.
* **Se il proprietario compra il dato:** la regola della sezione 3 è pronta; restano da scrivere prima la tabella dei paesi e dei settori
  (dai file del fornitore) e la pulizia delle etichette geografiche, senza guardare i rendimenti.
* **Quinti, pesi per valore** → il 20% e i pesi uguali.
