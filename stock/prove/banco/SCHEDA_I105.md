# Scheda I105 — il sentimento di chi scommette con i fondi a leva, contro corrente sulle piccole

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I105 di
`REGISTRO.md`, lotto 4 della coda della prova sui dati. Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Chi compra i fondi a leva (due volte al rialzo o al ribasso) scommette sulla direzione del mercato senza informazioni vere. Quando la
domanda per quelli al rialzo supera quella per quelli al ribasso, nascono nuove quote dei primi (creazioni) e si rimborsano i secondi:
è il «sentimento della speculazione». Spinge i prezzi fuori posto, e il mese dopo tornano indietro, soprattutto nelle azioni piccole.

* Davies, «Speculation Sentiment», *Journal of Financial and Quantitative Analysis* 57(7), 2022, 2485-2515 (accesso libero,
  doi 10.1017/S0022109022000291; letto il 6 dicembre): l'indice SSI (equazioni 1 e 2) con sei dei primi otto fondi a leva di ProShares,
  i tre al rialzo **QLD, SSO, DDM** e i tre al ribasso **QID, SDS, DXD** (MVV e MZZ esclusi dall'autore); una deviazione standard in più
  di SSI, dall'1,14% all'1,67% in meno sugli indici del mercato il mese dopo; con i controlli dall'1,14% all'1,86% in meno sull'indice
  CRSP a pesi uguali (il più forte dei tre indici provati); ottobre 2006 - novembre 2019; l'indice è sul sito dell'autore.

## 2. La forma

**B**, passo **mensile**, con **IWM** (Russell 2000, le piccole) al posto dello SPY: «contro corrente sulle piccole» della riga del
registro; è il fondo più vicino all'indice a pesi uguali dello studio. **Il banco va allargato**: la forma B oggi tiene solo lo SPY
(serve il parametro del fondo, lo stesso che chiedono la I119 e la I48).

## 3. Il segnale esatto

* **Le quote:** SO(i, M) = le quote in circolazione del fondo i all'ultimo giorno di borsa del mese M, dal file storico di ProShares
  (colonna «Shares Outstanding (000)»).
* **La variazione:** Δ(i, M) = SO(i, M) / SO(i, M−1) − 1.
* **L'indice:** SSI(M) = Δ(QLD) + Δ(SSO) + Δ(DDM) − Δ(QID) − Δ(SDS) − Δ(DXD). Se manca un fondo in un mese, quel mese SSI non c'è (si
  conta).
* **Dentro** (IWM al 98%) se SSI(M) ≤ la **mediana di SSI dei 60 mesi prima** (M escluso; con meno di 60 quelli che ci sono, almeno 12;
  con meno di 12, fuori); fuori altrimenti. Il verso è quello dello studio: più domanda per i fondi al rialzo, rendimenti più bassi.
* **Quando è pubblico:** ProShares pubblica il valore netto e le quote di ogni giorno la sera stessa, dopo la chiusura e prima
  dell'apertura dopo, dove la forma B esegue: nella prova le quote portano la data del giorno.

## 4. I dati

* ProShares: https://accounts.profunds.com/etfdata/ByFund/SSO-historical_nav.csv (e gli altri cinque simboli), gratuito, senza chiave,
  dal giugno-luglio 2006; colonne Date, ProShares Name, Ticker, NAV, Prior NAV, NAV Change, Shares Outstanding (000), Assets Under
  Management; quote già rettificate per i frazionamenti (verifica dei dati del 6 dicembre: i sei file rispondono, dal 19 giugno o
  11 luglio 2006). **Caricatore nuovo,
  piccolo** (`stock/dati/proshares.py`): sei file, solo le date fino al 31 dicembre 2024.
* IWM di Alpaca, DTB3 del banco. Decisioni da fine gennaio 2016 (la mediana chiede SSI dal 2011: c'è).

## 5. La famiglia

**«SPY dentro o fuori»** (la forma delle prove 15, 16, 49, 50 e 69), qui con IWM.

## 6. La previsione scritta prima (non decide)

Revisore del 6 dicembre (`REGISTRO.md`, riga I105): dal 2016, e ancora di più nel 2020-2024, l'indice dei sei fondi originali non misura
più quello che lo studio misurava (i fondi a tre volte, come TQQQ e SQQQ, hanno preso la domanda).

## 7. I punti che la forma lascia aperti, chiusi prima

* **I sei fondi originali** e nessun altro (niente TQQQ, UPRO e simili): la regola dell'autore, che li sceglie per non scegliere a
  posteriori.
* **IWM al posto dell'indice CRSP a pesi uguali**; **dentro o fuori con la mediana** (la regola della prova 69) al posto della regressione.
* **Il 2016-2019 è dentro il campione dello studio** (2006-2019): non è una conferma per quegli anni.
* **Il secondo campione**: i dati partono nel 2006 e la mediana chiede 5 anni: se l'idea passa uno dei due esami, si calcola anche il
  2012-2015 prima del revisore; sono anni dello studio: si leggono e basta.
