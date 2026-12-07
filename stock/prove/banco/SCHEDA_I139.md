# Scheda I139 — la classifica di lungo periodo fra fondi (il momento a tre anni)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I139 di
`REGISTRO.md`, lotto 5 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Fra i fondi azionari americani, quelli saliti di più negli ultimi tre anni continuano a salire di più nel mese dopo (una reazione
eccessiva che arriva in ritardo).

* «ETF Momentum» (Li, Teo e Yang, 2019): solo il riassunto di terzi di CXO Advisory
  (https://www.cxoadvisory.com/momentum-investing/multi-year-etf-momentum/): ogni mese i fondi azionari americani in decimi per il
  rendimento a 2, 3 o 4 anni (il centro: 3 anni); comprato il decimo più alto, tenuto un mese; a pesi per patrimonio +1,25% al mese lordo
  (alfa a 4 fattori 1,20%); a pesi uguali molto peggio. Agosto 2004 - giugno 2018, da 50 a 396 fondi.
* «Dogs of the World» (la seconda parte della riga) **non** si prova: lo scettico l'ha chiusa (Sharpe 0,31 contro 0,32 del riferimento).
* Dettagli: `IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 13, e allegato C.

## 2. La forma

**D** (rotazione fra fondi), **k = 4** (il decimo più alto di 37 fondi, arrotondato in su).

## 3. Il segnale esatto

* **I fondi** (azionari americani, non a leva, esistenti nel 2016):
  * indice e stile: SPY, QQQ, DIA, MDY, IJR, IWM, IWF, IWD, IWO, IWN;
  * settori SPDR: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE;
  * industrie SPDR: XAR, XBI, XES, XHB, XHE, XHS, XME, XOP, XPH, XRT, XSD, XSW, XTL, XTN, KBE, KRE, KIE.
* **Il segnale:** alla chiusura dell'ultimo giorno di borsa del mese, il rendimento totale dei **36 mesi** prima (chiusure rettificate). Un
  fondo senza 36 mesi di prezzi non ha segnale.
* Si comprano i **4 con il rendimento più alto**, pesi uguali, 98% del conto; si tiene un mese.

## 4. I dati

* Chiusure rettificate di Alpaca dei 37 fondi; DTB3 di FRED. Nessun caricatore nuovo.
* Il segnale chiede 36 mesi: si comincia dal primo mese con 36 mesi di prezzi nell'archivio delle prove (con i prezzi dal 2015, fine
  2017), come la prova 13; prima in contanti.
* **Dato che manca** (non serve a questa variante): il patrimonio storico dei fondi per i pesi dello studio (lo vendono ETF Global,
  Bloomberg o Morningstar, prezzo non verificato) e l'elenco storico di tutti i fondi americani chiusi compresi.

## 5. La famiglia

**«il momento»** (prove 5, 13, 26 e 33), come scrive la riga del registro.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 13): t atteso con i costi **circa 1,0** (da 0,7 a 1,4); con finestre
così lunghe le scommesse indipendenti sono poche; la famiglia del momento è già bocciata.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Un elenco fisso di 37 fondi** invece di tutti i fondi americani dello studio: quelli grandi e liquidi, scelti per tipo (indice, stile,
  settore, industria) e non per il risultato. I fondi dei paesi stanno nella I130, non qui.
* **Pesi uguali** (la versione peggiore nello studio): il patrimonio storico non è gratis.
* **Tre anni:** l'orizzonte centrale dello studio; nessun mese saltato fra segnale e acquisto (l'ordine all'apertura dopo è già un
  piccolo distacco).
* **Solo il lato comprato** (la forma D), contro il decimo più basso dello studio.
