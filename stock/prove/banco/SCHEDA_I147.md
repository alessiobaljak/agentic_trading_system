# Scheda I147 — gli acquisti di tutti i dirigenti dell'S&P 500 come segnale sull'indice

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I147 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Quando, sommati insieme, i dirigenti delle aziende dell'S&P 500 comprano più del solito le azioni delle loro aziende, vedono arrivare
flussi di cassa migliori: l'indice tende a salire nei mesi dopo. Quando vendono più del solito, il contrario.

* Huang, Lin e Zheng, «Aggregate Opportunistic Insider Trading and Market Return Predictability» (bozza mai pubblicata): **non
  leggibile** fuori da SSRN (la copia della conferenza FMA dà 404, l'archivio di Hong Kong è chiuso); i numeri (+0,52% al mese per
  deviazione standard) vengono solo da riassunti di terzi.
* **La regola si prende dalla replica pubblicata e letta:** Guettler, Hable, Launhardt e Miebs, *Finance Research Letters* 54 (2023),
  doi 10.1016/j.frl.2023.103725, copia della conferenza AFFI 2023 letta dallo scettico il 7 dicembre: dirigenti dell'S&P 500, indice =
  (acquisti − vendite) / (acquisti + vendite) sui 12 mesi passati, alla Lakonishok e Lee; tabella 2: sul mese dopo coefficiente 0,68 per
  deviazione standard, t 2,80, R² 2,83% (2005-2018); tabella 4: R² fuori campione 1,91% (2010-2018).
* Lakonishok e Lee, *Review of Financial Studies* 14 (2001), copia https://lsvasset.com/pdf/research-papers/Insider-Trades-Informative.pdf
  (l'antenato: il rapporto netto degli acquisti).

## 2. La forma

**B** (lo SPY dentro o fuori), passo **mensile**.

## 3. Il segnale esatto

* **Le operazioni:** i moduli 4 della SEC (dati trimestrali `insider-transactions-data-sets`, tabelle SUBMISSION, REPORTINGOWNER e
  NONDERIV_TRANS), solo i moduli «4» (non le correzioni «4/A»), con almeno una riga di NONDERIV_TRANS con il codice **«P»** (acquisto sul
  mercato) o **«S»** (vendita sul mercato), di un dichiarante che è **amministratore o dirigente** (relazione «Director» o «Officer» in
  REPORTINGOWNER; fuori chi è solo socio sopra il 10%), di un'azienda **nell'S&P 500 il giorno del deposito** (il simbolo dichiarato,
  portato al simbolo di allora come in `stock/universo/`).
* **Come si contano:** ogni modulo conta **un acquisto** se ha righe «P» e **una vendita** se ha righe «S» (anche tutti e due): così
  un'operazione spezzata in tante righe di prezzo non pesa di più.
* **Quando è pubblica:** alla data di deposito del modulo (FILING_DATE).
* **L'indice** all'ultimo giorno di borsa D di ogni mese: NPR(D) = (A − V) / (A + V), con A e V i moduli depositati nei 365 giorni
  di calendario fino a D compreso.
* **Dentro** (SPY al 98%) se NPR(D) ≥ la **mediana dei valori di NPR alle 60 fine mese prima** (D escluso); fuori altrimenti. Con meno
  di 60 fine mese prima si usano quelle che ci sono, almeno 12; con meno di 12, fuori (la regola della prova 69). Il verso è quello dello
  studio: più acquisti netti, rendimenti più alti.

## 4. I dati

* Moduli 4: `stock/dati/dirigenti.py` (già nostro, dati della SEC gratuiti dal 2006, con `SEC_CONTATTO`): vanno scaricati anche i
  trimestri dal **2010** al 2015 (la finestra di 12 mesi più le 60 fine mese prima del gennaio 2016).
* La composizione dell'S&P 500 dal 2010: lo stesso file pubblico di `stock/universo/costruisci.py` (github.com/fja05680/sp500, dal 1996),
  oggi letto solo dal settembre 2015: **un piccolo allargamento**, non un caricatore nuovo.
* SPY di Alpaca, DTB3 del banco. Decisioni da fine gennaio 2016.

## 5. La famiglia

**«SPY dentro o fuori»** (la forma delle prove 15, 16, 49, 50 e 69), con i dati dei dirigenti (prove 18, 19, 27 e 36, tutte bocciate).

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 21, e allegato C): t atteso per noi con i costi circa 0,9 (fra 0,6 e
1,1); nella forma dentro o fuori Sharpe oltre i contanti circa 0,81 contro 0,78 dello SPY, Sharpe corretto 0,1-0,2; una probabilità su
tre di arrivare a 1,3 nella miscela. Lakonishok e Lee: sulle grandi aziende differenza del 5% non significativa, a tre mesi «little
explanatory power».

## 7. I punti che la forma lascia aperti, chiusi prima

* **Il filtro «di iniziativa»** di Huang, Lin e Zheng (Cohen, Malloy e Pomorski: fuori chi compra negli stessi mesi ogni anno) **non si
  usa**: la loro regola non si legge. Si usa la replica pubblicata, con tutte le operazioni sul mercato.
* **12 mesi** (la replica), non 6 (Lakonishok e Lee).
* **Un modulo, un conto** per lato: la lettura più prudente contro i moduli con molte righe.
* **Dentro o fuori con la mediana** (la regola della prova 69) al posto della regressione dello studio: conta il verso, non il numero.
* **Il 2016-2018 è dentro il campione della replica** (2005-2018): non è una conferma.
* Niente secondo campione prima del 2016: servirebbero la composizione dell'indice e i moduli dal 1994 (la SEC li dà dal 2006).
