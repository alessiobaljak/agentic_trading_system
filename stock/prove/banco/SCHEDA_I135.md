# Scheda I135 — le azioni tenute dai fondi attivi prevedono l'indice del giorno dopo

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I135 di
`REGISTRO.md`, lotto 6 della coda della prova sui dati (dati da procurare). Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

I gestori dei fondi comuni attivi sanno qualcosa del mercato prima degli altri: in un giorno in cui le azioni che tengono di più salgono
più di quelle che tengono di meno, l'indice tende a salire il giorno dopo. Non sono i flussi né la pressione sui prezzi (lo studio lo
esclude): è informazione che passa piano nei prezzi.

* Shuaiyu Chen, Yixin Chen e Randolph Cohen, «Tomorrow Is Another Day: Stocks Overweighted by Active Mutual Funds Predict the Next-Day
  Market», copia degli autori (versione 12 febbraio 2022): https://www.shuaiyuchen.com/files/Active_Fund_and_Market_Predictability.pdf (letti dallo scettico il 7
  dicembre: sezioni 3, 4.1-4.2.4, tabelle 1-4, 7, B3, B4). Ogni trimestre le azioni americane non piccolissime in 5 gruppi per quota
  posseduta dai fondi attivi; il segnale del giorno t = rendimento medio del gruppo più posseduto meno quello del meno posseduto; prevede
  il future sull'S&P 500 del giorno t+1 (tabella 1: 0,119, t 3,77; con il rendimento di oggi come controllo 0,210, t 4,83); strategia
  fuori campione Sharpe 0,95 (1990-2021, lorda), 0,89 con le posizioni dei fondi ritardate di 2 mesi (tabella B4); nessun effetto dal
  secondo al quinto giorno; soprattutto nella seduta, non nella notte.
* Seguito degli autori: «Between the Bells» (Chen e Yin, 2026), solo l'abstract.

## 2. La forma

**B** (lo SPY dentro o fuori), passo **giornaliero**.

## 3. Il segnale esatto

* **La quota dei fondi attivi** (AO) di ogni azione dell'S&P 500, una volta a trimestre: AO(i, q) = azioni di i tenute alla fine del
  trimestre q da tutti i fondi comuni azionari attivi americani, sommate, divise per le azioni in circolazione di i (SEC, l'ultimo
  valore depositato prima della fine di q).
  * **I fondi:** le serie che depositano il modulo N-PORT con un patrimonio netto di almeno 5 milioni di dollari, tranne quelle con nel
    nome una delle parole dello studio per i fondi indice (nota 4, da Appel e altri 2016), senza badare alle maiuscole: come pezzo di
    parola «index», «idx», «indx», «ind » (con lo spazio), «russell», «s & p», «s and p», «s&p», «sandp», «dow», «msci», «bloomberg»,
    «kbw», «nasdaq», «nyse», «stoxx», «ftse», «wilshire», «morningstar»; come parola intera «sp», «dj», «100», «400», «500», «600»,
    «900», «1000», «1500», «2000», «5000»; e tranne i fondi quotati (la parola «etf» nel nome), che lo studio tiene a parte.
  * **Le posizioni:** le righe di azioni ordinarie (categoria «EC»), portate al simbolo con il CUSIP (vedi i dati); senza simbolo, fuori
    e contate.
* **Quando è pubblica:** alla data di deposito del modulo N-PORT di fine trimestre (la scadenza di 60 giorni non è verificata sul
  regolamento: conta la data di deposito vera di ogni modulo, e quelli depositati dopo il giorno dei gruppi aspettano il trimestre
  dopo). I gruppi si rifanno
  alla chiusura del **primo giorno di borsa dopo il 61° giorno** dalla fine del trimestre, con i soli moduli depositati entro quel giorno
  (il ritardo di 2 mesi della tabella B4).
* **I gruppi:** i membri dell'S&P 500 del giorno con AO, in 5 parti uguali per AO (quinti); restano fino ai gruppi nuovi (un membro
  nuovo entra ai gruppi dopo).
* **Il segnale del giorno t:** S(t) = media semplice dei rendimenti del giorno (chiusure rettificate) del quinto con AO più alta meno
  quella del quinto con AO più bassa.
* **Dentro** (SPY al 98%) dall'apertura di t+1 se **S(t) > 0**; fuori se S(t) ≤ 0. Il verso è quello dello studio (coefficiente
  positivo).

## 4. I dati — la sezione che decide se la prova si fa

* **Le posizioni dei fondi, gratis, dal quarto trimestre 2019:** SEC, «Form N-PORT Data Sets»,
  https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets: file zip trimestrali da ottobre 2019 a settembre 2026 (il
  primo 229 MB), con le posizioni dei fondi a fine mese (nel nostro periodo, per quanto letto finora, erano pubbliche solo quelle del
  terzo mese di ogni trimestre: da verificare sul primo file; la regola usa comunque solo la fine del trimestre). Con `SEC_CONTATTO`. **Caricatore nuovo** (`stock/dati/nport.py`): legge per ogni trimestre il nome della serie, le
  posizioni in azioni, il CUSIP e la data di deposito.
* **Dal CUSIP al simbolo:** OpenFIGI (https://www.openfigi.com/api, gratuito, con limiti di richieste; chiave facoltativa), poi il
  simbolo «di allora» con `stock/universo/cambi_di_nome.csv`; lo stesso passaggio serve alla I70.
* **Le azioni in circolazione:** `prove/dati/P039_azioni.csv.gz` (SEC, già nostro). **Prezzi:** Alpaca. **Contanti:** DTB3.
* **Il 2016-2019 non c'è gratis:** le posizioni dei fondi comuni prima del N-PORT stanno in CRSP Survivor-Bias-Free US Mutual Fund
  Database (posizioni dal 2003; si compra con l'abbonamento a CRSP o a WRDS, **prezzo su richiesta**, per istituzioni: modulo «Request
  Subscription Information» su crsp.org; CRSP è di Morningstar dal febbraio 2026) o in Thomson/LSEG S12 (anche questo **su richiesta**,
  via WRDS). I moduli 13F gratuiti della SEC (dal 2013) mescolano tutti i gestori: la tabella 7 dello studio mostra che è un altro segnale
  (consulenti 0,141 contro fondi attivi 0,216): non si usano.
* **Quindi la prova si fa con i dati gratuiti dal marzo 2020** (primi gruppi con le posizioni del 31 dicembre 2019) al 31 dicembre 2024:
  circa 4 anni e 10 mesi; prima, contanti fuori dall'esame (la regola dei segnali che chiedono più storia, `BANCO.md`). Il 2016-2019 si
  aggiunge solo se il proprietario compra i dati.

## 5. La famiglia

**«SPY dentro o fuori»** (la forma delle prove 15, 16, 49, 50 e 69), qui con un segnale giornaliero.

## 6. La previsione scritta prima (non decide)

Scettico del 7 dicembre (`IDEE_DA_SSRN_CATALOGO.md`, sezione 4, riga 9, e allegato C): t atteso per noi con i costi circa 1,0; il peso
cambia ogni giorno e i costi valgono circa il 5% l'anno; con l'effetto intero lo Sharpe atteso è circa 0,72, sotto lo 0,78 dello SPY; con
la metà circa 0,35. Il campione degli autori arriva a settembre 2021: il 2020-2021 è dentro.

## 7. I punti che la forma lascia aperti, chiusi prima

* **Le azioni dell'S&P 500** al posto di tutte le azioni americane non piccolissime: sono quelle di cui abbiamo i prezzi puliti.
* **Dentro o fuori con il segno di S(t)** al posto del peso fra −0,5 e 1,5 dalla regressione fuori campione dal 1982, che con 5 anni di
  dati non si può stimare.
* **Lo SPY all'apertura** al posto del future: lo studio trova l'effetto soprattutto nella seduta, che l'apertura prende.
* **Il filtro dei nomi senza i codici degli obiettivi** (Lipper e gli altri, nota 3 dello studio, che stanno solo nei dati a
  pagamento): entrano anche i fondi attivi di settore o esteri che lo studio toglieva; le parole corte e i numeri contano solo come
  parole intere, perché come pezzi di parola toglierebbero fondi qualunque («sp» in «special»).
* **Nessun secondo campione** prima del 2016: i dati gratuiti partono nel 2019.
