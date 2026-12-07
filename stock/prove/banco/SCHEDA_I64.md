# Scheda I64 — comprare l'incertezza prima dei conti: una straddle tre giorni prima del comunicato

Scritta il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, con le regole comuni di `prove/BANCO.md`. Idea I64 di
`REGISTRO.md`, lotto 6 della coda della prova sui dati (dati da procurare). Conta come **2 prove** (da sola e nella miscela).

## 1. L'idea e la fonte

Prima del comunicato sui risultati l'incertezza sale, ma le opzioni la prezzano meno di quanto sale davvero: una call e una put allo
stesso prezzo d'esercizio (una straddle), comprate tre giorni prima e vendute il giorno del comunicato, guadagnano senza indovinare la
direzione.

* Gao, Xing e Zhang, «Anticipating Uncertainty: Straddles around Earnings Announcements», *Journal of Financial and Quantitative
  Analysis* 53(6), 2018, 2587-2617; versione di novembre 2017 della Tsinghua PBCSF:
  https://www.pbcsf.tsinghua.edu.cn/__local/B/7B/EF/9C90E5DE82928B64858EFBA685C_E7B3C45C_4183B.pdf (letta il 7 dicembre): straddle a
  delta zero, a soldi, da tre giorni prima del comunicato al giorno del comunicato ([−3, 0]): +3,34% in media, molto significativo;
  filtri: opzioni da almeno 0,125 dollari, azione da almeno 5 dollari, interesse aperto positivo, scadenza fra 10 e 60 giorni, |delta|
  fra 0,375 e 0,625, prezzo d'esercizio fra 0,9 e 1,1 volte la chiusura del giorno prima; prezzi a metà fra domanda e offerta; più
  forte dove scambiare costa di più.

## 2. La forma

**Nessuna delle cinque**: è la forma C (un evento seguito per pochi giorni) con le opzioni al posto dell'azione e senza la copertura con
lo SPY (la straddle a delta zero non ha la direzione). **Programma nuovo** per le opzioni; il resto (taglia, massimo, contanti, esame)
come la forma C.

## 3. Il segnale esatto

* **Gli eventi:** i membri dell'S&P 500; la **data prevista** del comunicato = data di deposito di un 8-K con la voce 2.02 dell'anno prima
  **più 364 giorni** (come la prova 30 e la I121), spostata al giorno di borsa dopo se non lo è. Giorno 0 = la data prevista; giorno −3
  = tre giorni di borsa prima.
* **La straddle**, scelta con i dati della chiusura del giorno −4: la scadenza più vicina con **10-60 giorni** di calendario al giorno −3;
  il prezzo d'esercizio con call e put tutte e due quotate più vicino alla chiusura dell'azione del giorno −4 (fra 0,9 e 1,1 volte);
  le due opzioni con prezzo medio (fra domanda e offerta) di almeno 0,125 dollari, interesse aperto positivo, |delta| fra 0,375 e 0,625;
  azione da almeno 5 dollari. Se manca qualcosa, l'evento si salta e si conta.
* **I delta** dal modello di Black e Scholes con la volatilità implicita del prezzo medio del giorno −4, il tasso DTB3 e i dividendi
  dell'anno prima come rendimento continuo; i pesi a delta zero dello studio: call = −Δput / (Δcall − Δput), put = 1 − call.
* **L'ingresso:** alla chiusura del giorno −3 si comprano i contratti (interi, da 100 azioni) per il **2% del conto** di premio pagato,
  **al prezzo di offerta** (ask) di chiusura.
* **L'uscita:** alla chiusura del giorno 0 si vende **al prezzo di domanda** (bid) di chiusura. Se il titolo esce dall'indice o manca la
  quotazione, si vende alla prima chiusura con la quotazione e si conta.
* **Al massimo 40 eventi aperti**; oltre, saltati e contati.
* **Commissioni:** listino «fisso» di Interactive Brokers per le opzioni americane (0,65 dollari a contratto, minimo 1 dollaro a ordine;
  da ricontrollare sul listino prima del calcolo); costi doppi: commissioni doppie e lo scarto pagato due volte (prezzo d'offerta più metà
  dello scarto all'ingresso, domanda meno metà all'uscita).

## 4. I dati — la sezione che decide se la prova si fa

* **Gratis:** le date dei comunicati (`prove/dati/P030_comunicati.csv.gz`, SEC, già nostro), i prezzi delle azioni (Alpaca), il DTB3.
* **Le opzioni dei singoli titoli, giorno per giorno, 2016-2024, con domanda, offerta e interesse aperto: non sono gratis.** Alpaca ha le
  opzioni solo dal febbraio 2024 (flusso gratuito «indicativo»): un anno, non basta. A pagamento:
  * **HistoricalOptionData.com** (DeltaNeutral LLC; prezzi letti sul sito il 7 dicembre 2026): tutte le opzioni americane a fine giornata,
    pacchetto «20+ Years» (dal 2002) **1.075 dollari** («Bare Bones»), 1.375 («Level 2»), 1.905 («Level 3», con più greche); «Five
    Years» 575-1.245 (non copre 9 anni); «One Year» 215-295 l'anno. Prima di comprare va verificato che il livello scelto abbia domanda,
    offerta e interesse aperto (il sito li elenca nei dati di base, la tabella dei prezzi non lo dice).
  * **ORATS**: istantanea 14 minuti prima della chiusura, **99 dollari al mese** (la storia via S3: costo non verificato).
  * Cboe DataShop (quotazioni di fine giornata, prezzo per pacchetto sul sito, non verificato) e OptionMetrics via WRDS (**su richiesta**,
    per istituzioni).
* **Costo minimo per fare la prova: circa 1.075 dollari** (una volta). **La scelta passa al proprietario** (`METODO.md`, sezione 6).
  Caricatore nuovo solo dopo l'acquisto (`stock/dati/opzioni.py`, i file fuori dal repository come i prezzi).

## 5. La famiglia

**Nuova: «opzioni sui titoli»** (la riga del registro: può usare il periodo chiuso una volta).

## 6. La previsione scritta prima (non decide)

Riga del registro (27 novembre): sospetto principale, da misurare prima, lo scarto delle opzioni dei singoli titoli; probabilità «2» nella
colonna delle prove. Lo studio usa i prezzi medi: comprando all'offerta e vendendo alla domanda si paga circa uno scarto intero a giro; con
uno scarto fra domanda e offerta del 5-10% del premio, sono 5-10 punti percentuali contro +3,34% medio (stima della sessione, non misura).

## 7. I punti che la forma lascia aperti, chiusi prima

* **La data prevista** (l'anno prima più 364 giorni, giusta nel 68% dei casi nella prova 30) al posto della data vera di IBES dello
  studio: la data vera si sa solo dopo; lo studio stesso fa una prova con le date previste.
* **Offerta e domanda** al posto del prezzo medio dello studio: i costi veri.
* **L'S&P 500** al posto di tutti i titoli con opzioni: lo studio trova l'effetto più forte nelle piccole.
* **Nessun aggiustamento per l'ora** del comunicato: come lo studio (chi comunica dopo la chiusura del giorno 0 lo fa dopo l'uscita).
* **Nessun secondo campione**: i dati partirebbero dal 2002 solo comprando il pacchetto lungo; se l'idea passa, se ne riparla.
