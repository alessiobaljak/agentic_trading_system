# Scheda I70 — le idee migliori dei gestori (moduli 13F)

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I70 di
`REGISTRO.md`, lotto 6 della coda della prova sui dati (dati da procurare). Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Ogni gestore tiene decine o centinaia di titoli, ma ci crede davvero solo in pochi: quello che pesa molto più di quanto peserebbe
nell'indice, tenendo conto del suo rischio, è la sua «idea migliore». Le idee migliori battono il mercato e gli altri titoli dello stesso
gestore; il resto del portafoglio no.

* Cohen, Polk e Silli, «Best Ideas», copia della LSE https://personal.lse.ac.uk/polk/research/BestIdeas.pdf (letta il 7 dicembre,
  sezioni III-V): il «market alpha» del gestore f sul titolo i è proporzionale a σ²(i) × (λ(f, i) − λ(M, i)), con λ i pesi del gestore e
  del mercato e σ² la varianza propria del titolo (modello di mercato); il rapporto d'informazione è σ(i) × (λ(f, i) − λ(M, i)); l'idea
  migliore è il titolo con il rapporto più alto; si tengono i gestori più attivi (il 25% con il rapporto massimo più alto); portafoglio a
  pesi uguali delle idee migliori, rifatto a ogni trimestre. Tabella II: alfa a sei fattori 37 punti base al mese (t 3,34), 1983-2018;
  anche con le posizioni prese alla data in cui diventano pubbliche (figura 4); vale anche per gli hedge fund dai moduli 13F (sezione E).

## 2. La forma

**A** (un segnale per titolo, comprati e venduti), passo **mensile**; il segnale cambia una volta per trimestre, quando arrivano i
moduli 13F.

## 3. Il segnale esatto

* **I moduli:** i 13F-HR originali (non le correzioni, non i 13F-NT) dei dati della SEC; per ogni gestore e trimestre Q: le righe di
  INFOTABLE in azioni («SSHPRNAMTTYPE» = «SH»), senza opzioni («PUTCALL» vuoto), con il valore («VALUE»). Il CUSIP si porta al simbolo
  di allora (sotto); restano le righe dei membri dell'S&P 500 alla fine di Q.
* **Quando è pubblico:** alla data di deposito («FILING_DATE»), al massimo 45 giorni dopo la fine del trimestre.
* **I giorni del cambio:** l'ultimo giorno di borsa di **febbraio, maggio, agosto e novembre** (dopo le scadenze del 14-15 di quei mesi);
  si usano i moduli del trimestre finito prima (dicembre, marzo, giugno, settembre) depositati entro quel giorno. Negli altri mesi il
  segnale è quello dell'ultimo cambio (cambiano solo i membri dell'indice).
* **Il conto di ogni gestore** (con almeno 5 titoli dell'S&P 500 e almeno 5 milioni di dollari in essi, il filtro dello studio):
  * λ(f, i) = valore del titolo i / valore di tutti i suoi titoli dell'S&P 500;
  * λ(M, i) = capitalizzazione di i / somma delle capitalizzazioni dei membri dell'S&P 500, alla fine di Q (azioni in circolazione della
    SEC × chiusura non rettificata);
  * σ(i) = deviazione standard dei residui della regressione dei rendimenti giornalieri di i su quelli dello SPY (con la costante), sulle
    252 sedute fino alla fine di Q;
  * IR(f, i) = σ(i) × (λ(f, i) − λ(M, i)); **idea migliore** del gestore = il titolo con IR più alto (a pari merito, il primo in ordine
    alfabetico).
* **I gestori attivi:** quelli il cui IR massimo sta nel 25% più alto fra tutti i gestori del trimestre.
* **Il segnale del titolo** (membro dell'S&P 500 il giorno della decisione, con la chiusura di almeno 5 dollari): il **numero di gestori
  attivi** di cui è l'idea migliore (0 se nessuno). Verso **+1**: comprato il 20% con il numero più alto, venduto il 20% con il più basso
  (a pari valore in ordine alfabetico, come `p070.scelta`), al massimo 50 per lato.

## 4. I dati — la sezione che decide se la prova si fa

* **Le posizioni dei gestori, gratis:** SEC, «Form 13F Data Sets», https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets:
  file zip trimestrali dal **secondo trimestre 2013** (tabelle SUBMISSION, COVERPAGE, INFOTABLE), con `SEC_CONTATTO`. Il motivo del «per
  ora no» del 27 novembre (il segreto della SEC) non c'è più: il segreto c'è dal 25 ottobre. **Caricatore nuovo**
  (`stock/dati/tredici_f.py`).
* **Dal CUSIP al simbolo:** OpenFIGI (https://www.openfigi.com/api, gratuito, con limiti di richieste; chiave facoltativa), poi il simbolo
  di allora con `stock/universo/cambi_di_nome.csv`; i CUSIP senza simbolo si tolgono e si contano. Lo stesso passaggio serve alla I135.
* **Capitalizzazioni e prezzi:** `prove/dati/P039_azioni.csv.gz` (SEC, già nostro) e Alpaca.
* **I dati dello studio** (posizioni dei fondi comuni di Thomson/LSEG S12 o di CRSP, via WRDS) sono a pagamento, **prezzo su richiesta**:
  non servono, perché i 13F gratuiti coprono tutto il periodo e lo studio stesso usa i 13F per gli hedge fund.
* **Da quando:** σ chiede 252 sedute prima della fine del trimestre e Alpaca parte nel novembre 2015: il primo trimestre utile è il quarto
  del 2016; prima decisione a **fine febbraio 2017**, prima in contanti (fuori dall'esame).

## 5. La famiglia

**Nuova: «posizioni dei gestori»** (13F): nessuna prova del registro ha usato le posizioni dichiarate dei gestori.

## 6. La previsione scritta prima (non decide)

Riga del registro (27 novembre): probabilità «3» nella colonna delle prove; il dubbio era il ritardo di 45 giorni dei moduli. Lo studio:
2,8-4,5% l'anno sopra il mercato secondo il confronto, anche con le posizioni pubbliche.

## 7. I punti che la forma lascia aperti, chiusi prima

* **I 13F di tutti i gestori** al posto dei soli fondi comuni attivi: il filtro del 25% più attivo toglie i gestori che copiano l'indice.
* **L'S&P 500 come «mercato»** per i pesi λ(M) e per i portafogli: sono i titoli con prezzi puliti; lo studio usa tutto il mercato.
  È vicino al suo «portfolio alpha» (il confronto con l'universo del gestore).
* **Comprati e venduti** (forma A) al posto del solo portafoglio comprato delle idee migliori: si vendono i titoli che non sono l'idea
  migliore di nessuno, come il «best minus rest» dello studio, ma fra gestori diversi.
* **Il valore del modulo** (dollari alla fine del trimestre) per i pesi del gestore: il dato dichiarato, senza ricalcolarlo.
* **Il 2016-2018 è dentro il campione dello studio** (1983-2018): non è una conferma per quegli anni.
