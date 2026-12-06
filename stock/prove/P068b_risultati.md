# Prova 68b — risultati

Calcolato da `python -m stock.prove.p068b` il 2026-12-06 15:23 UTC con le regole di `P068b_video_su_ms.md` (committate prima) e il calcolo della prova 68 (`p068.py`). Il calendario, le barre al minuto e al giorno (come scambiate, feed «sip»), le azioni societarie e le quotazioni per lo scarto di MS da Alpaca; DTB3 di FRED dal 1954-01-04 al 2026-12-03. **Ogni Sharpe dell'esame, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 164 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 4 della prova). **Il periodo del video è l'apertura del periodo chiuso solo per MS, decisa dal proprietario il 6 dicembre 2026: si legge e non decide niente.**

**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):

* **Valgono tutte le scelte della prova 68** (`p068.AMBIGUITA`, ristampate più sotto), con un titolo solo: MS è **una parte sola** (`p068.conto` con una parte), ogni ingresso compra o vende allo scoperto il **98% del conto del momento**, in azioni frazionarie; 100'000 dollari nel 2016-2024, **10'000 dollari** nel periodo del video e nei giorni nuovi. Per il conto da 10'000 dollari (le commissioni minime di 1 dollaro pesano di più) il conto si rifà operazione per operazione con gli stessi passi e gli stessi costi di `p068.conto` (`conto_operazioni`, uguale a `p068.conto` con 100'000 dollari: lo controllano i test).
* **Lo scarto di MS**: le misure della prova 23 non lo hanno (`ESITO_CONTROLLI_UNIVERSO.md`; se lo avessero, si userebbe quello); si misura come IWM e DIA nella prova 68 (`p068.scarti_veri`: il primo giorno di borsa di ogni trimestre dal 2016 al 2024, finestre di 5 minuti alle 10:00, 12:30 e 15:30, la mediana, metà per lato; sotto 20 fotografie 1 punto base). Lo stesso scarto vale nel periodo del video e nei giorni nuovi (non si misura di nuovo: le quotazioni del 2025-2026 non si chiedono).
* **Dove parte la EMA**: nel 2016-2024 dalla prima candela del 2016, decisioni dal 1° febbraio 2016 (come la prova 68). Nel periodo del video la EMA continua dalle candele di **dicembre 2024** (dati del 2016-2024, che si possono guardare), come su un grafico con la storia; le decisioni dal 2 gennaio 2025. Nei giorni nuovi i giorni prima del 1° ottobre 2026 sono nel periodo chiuso che non si guarda: la EMA parte dalla **prima candela del 1° ottobre** e le decisioni dal 1° ottobre (la regola dice «dal 1° ottobre»); il peso della prima chiusura scende sotto l'1% dopo 21 candele, circa un'ora del primo giorno.
* **I tagli** (controllati nel codice, `taglia_*` e `controlla_date`): il 2016-2024 usa solo dati dal 1° gennaio 2016 al 31 dicembre 2024 e si calcola prima di chiedere qualsiasi dato del 2025-2026; il periodo del video solo dati dal 1° dicembre 2024 al 27 febbraio 2026 (il calendario, le barre al giorno e al minuto e le azioni societarie si chiedono solo per il 2 gennaio 2025 - 27 febbraio 2026; dicembre 2024 viene dall'archivio della ricerca); i giorni nuovi solo dati dal 1° ottobre 2026. Ogni pezzo letto si taglia appena arriva; poi si controllano i giorni delle candele, delle operazioni e dei rendimenti di ogni periodo, e che **nessun giorno dal 28 febbraio al 30 settembre 2026** (né il 1° gennaio 2025) entri: se uno entrasse, ci si ferma senza scrivere niente. **Le azioni societarie del periodo del video si chiedono solo fino al 27 febbraio 2026**, senza i 120 giorni dopo la fine che `alpaca.azioni_societarie_di_piu` aggiunge di serie (arriverebbero al 28 giugno 2026, nel periodo chiuso: la richiesta stessa non si fa). Alpaca le filtra sulla data di pagamento; i dividendi staccati nel periodo del video si pagano entro metà febbraio 2026 (lo SPY stacca a dicembre 2025 e paga a fine gennaio, MS stacca a fine gennaio 2026 e paga a metà febbraio): il programma controlla che ci siano almeno **5 stacchi di MS** (fine gennaio, aprile, luglio e ottobre 2025, fine gennaio 2026) e **4 dello SPY** (marzo, giugno, settembre e dicembre 2025); se ne manca uno ci si ferma senza scrivere niente. Nei giorni nuovi si chiedono come di serie (fino a 120 giorni dopo la fine, non oltre il giorno del calcolo: niente del periodo chiuso). La funzione tiene solo le date di stacco fino alla fine e il programma lo ricontrolla.
* **I numeri del video, alla maniera di TradingView** (il conto da 10'000 dollari, **senza i contanti al tasso**: TradingView non li paga): guadagno e netto dal conto finale; un'operazione è **vincente se chiude sopra zero dopo tutti i costi**; guadagni diviso perdite è la somma dei netti positivi diviso quella dei negativi; vincita e perdita media in dollari sulle vincenti e sulle perdenti; le **commissioni** sono quelle di Interactive Brokers «fisso» (il video non dice le sue); scarto e slittamento si scrivono a parte. Accanto, la versione con i contanti al tasso, come la prova 68.
* **Lo Sharpe del video** (il video non dice come lo conta): due letture. **Annuo sui rendimenti di ogni giorno** (come le prove, `p035.sr`) e **alla TradingView**: (media dei rendimenti mensili − 2%/12) / deviazione standard dei rendimenti mensili (campione), non annualizzato; i mesi dal conto alla fine di ogni mese di calendario, il primo dal capitale iniziale. La formula viene dalla descrizione dell'aiuto di TradingView (MR, RFR del 2% l'anno, SD dei mesi), non da un controllo sul suo codice.
* **La perdita massima**: sul conto alla chiusura di **ogni candela da 3 minuti con la posizione aperta** (il guadagno non ancora incassato, l'ingresso già pagato) e dopo ogni operazione, dal capitale iniziale: la lettura meno favorevole, vicina a quella di TradingView sulle candele del grafico. Accanto, solo sulle operazioni chiuse.
* **Il tratto dal 28 maggio al 15 ottobre 2025**: un conto nuovo da 10'000 dollari in contanti alla chiusura del giorno di borsa prima, con le stesse operazioni del periodo del video in quei giorni (la EMA continua).
* **Tenere MS e lo SPY**: le chiusure della barra al giorno con i dividendi (MS: `controlli.rettifica` con le azioni societarie di Alpaca; lo SPY: `p068.spy_rettificato`) su 10'000 dollari, dalla chiusura del giorno di borsa prima (nel periodo del video il 31 dicembre 2024). **Nei giorni nuovi dall'apertura del 1° ottobre** (il primo giorno chiusura diviso apertura della barra al giorno): la chiusura del 30 settembre è nel periodo chiuso. La perdita massima del tenere è sulle chiusure dei giorni.
* **I contanti al tasso** nel periodo del video come la prova 68 (il DTB3 del giorno prima; si usano solo i valori fino al 27 febbraio 2026). **Nei giorni nuovi** si usa solo il DTB3 dal 1° ottobre 2026: il primo giorno non rende i contanti (il DTB3 del 30 settembre è nel periodo chiuso: la lettura meno favorevole); il conto parte il 30 settembre solo come data, per contare i giorni. Nell'esame del 2016-2024, come la prova 68, tutto il DTB3 di FRED (le serie `_chiuso` di altre prove già salvate nel conto dell'asticella usano i loro giorni).
* **L'ultima seduta chiusa** dei giorni nuovi: l'ultima del calendario di Alpaca con la chiusura almeno un'ora prima del calcolo (la barra al giorno con l'asta e i 16 minuti di ritardo del piano gratuito).
* **La leva che servirebbe** (solo un conto): con le operazioni del periodo del video (senza i contanti), il rendimento di ogni operazione sul conto moltiplicato per una leva L (anche i costi: in realtà il minimo di 1 dollaro delle commissioni non cresce); la L più piccola con il prodotto di (1 + L × rendimento) − 1 ≥ +200,1%. Se nessuna L ci arriva, la L che dà il massimo e quel massimo (oltre, le perdite mangiano il conto). La leva è in volte la posizione senza leva (che è il 98% del conto); accanto il conto semplice 200,1% diviso il guadagno senza leva.
* **Il VWAP su (massimo + minimo + chiusura)/3**: le stesse candele e la stessa EMA, cambia solo il VWAP (`p068.vwap_della_seduta` con l'apertura sostituita da (H+L+C)/3: (H+L+C)/3 + H + L + C, diviso 4, è (H+L+C)/3). Si legge nei tre periodi; non entra nell'esame, nell'asticella e nelle serie salvate.
* **L'esame del 2016-2024** è quello della prova 68 (`p068.esami`): le serie `P068b_MS_A` e `P068b_MS_B` (con i costi e i contanti al tasso) e le loro miscele (3/4 la miscela della prova 25, 1/4 la parte); l'asticella usa le serie salvate prima del lancio (senza le `P068b_` di un lancio di prima) più le 4 della prova. Le serie del periodo del video e dei giorni nuovi non si salvano.
* **Il conto che arriva a zero o sotto** (con i costi, soprattutto doppi: le commissioni sulle azioni arrotondate per eccesso e lo scarto su un conto che scende) **si chiude**: quel giorno rendimento −100% (anche con i contanti al tasso), poi 0 ogni giorno, senza operazioni né contanti; il valore resta zero. Senza la chiusura (`p068.conto` com'è, e la prova 68, i cui risultati non cambiano) il conto negativo andava avanti: le azioni diventavano negative, `p068.costo` dava zero e il verso si girava due volte, così **dal giorno dopo i rendimenti erano esattamente quelli senza costi**, e il giorno dell'azzeramento sotto il −100%. La chiusura vale per le serie salvate, l'esame, l'asticella, le letture e il conto da 10'000 dollari (lì l'operazione che azzera il conto perde tutto il conto e non di più, la curva della perdita massima non scende sotto zero e le operazioni dopo non si fanno; lo Sharpe alla TradingView conta 0 i mesi dopo). **Con i costi doppi a zero la condizione 3 dell'esame da sola e quella dei costi doppi della miscela non passano** (il conto con i costi doppi non è sopra zero) e i risultati lo dicono.
* **I dati completi** (prima di salvare le serie e di scrivere i risultati, in tutti e tre i periodi): ci si ferma senza scrivere niente se la barra al giorno di MS, quella dello SPY o le candele di MS mancano in **più di 2 giorni** del calendario del periodo (ciascuna). Fino a 2 valgono le regole della prova 68 (senza la barra al giorno l'asta è la chiusura dell'ultimo minuto, e si conta; un giorno senza candele resta in contanti): sono i buchi di un giorno che una fonte può avere; di più è un errore della fonte (per esempio una risposta senza errori ma vuota). Nella prova 68 i titoli grandi avevano le candele in tutti i 2264 giorni. Il calendario del periodo del video deve andare dal 2 gennaio 2025 al 27 febbraio 2026 e quello dei giorni nuovi cominciare il 1° ottobre 2026. Un archivio di minuti appena scaricato senza barre, o con più di 2 giorni del calendario senza barre, non si salva: ci si ferma e il lavoro dopo lo richiede.

Quelle della prova 68, che valgono anche qui (per un titolo solo):

* **Il conto** (le regole dicono le parti, non come si tiene il conto): il simulatore delle prove 1 e 2 chiama la strategia a ogni barra e non ha l'asta di chiusura, quindi un **conto semplice in dollari** per gruppo. Alla chiusura di ogni giorno di borsa il valore del gruppo si divide in parti uguali (un quarto per gli indici, un decimo per le azioni; un titolo dell'elenco senza candele quel giorno tiene la sua parte in contanti); ogni parte è un conto a sé: a ogni ingresso compra (o vende allo scoperto) per il **98% del suo valore in quel momento** (i soldi della parte dopo le operazioni già chiuse nel giorno), in azioni frazionarie (dollari diviso il prezzo come scambiato), ed esce con tutte le azioni; alla chiusura le parti si sommano.
* **I costi di ogni ordine**: metà dello scarto del titolo e lo slittamento di 0,5 punti base sul valore dell'ordine, più le commissioni di Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni **arrotondate per eccesso**; l'uscita le paga sulle stesse azioni dell'ingresso, al prezzo d'uscita. **Un'uscita e un ingresso nello stesso minuto** (la variante A all'incrocio contrario, la B al ritorno che chiude oltre la media) sono **due ordini**, ognuno con i suoi costi (la lettura più prudente: le regole dicono «prima si esce»). I costi doppi raddoppiano tutto (`Costi.raddoppiati`).
* **Lo scarto di IWM e DIA** è misurato «allo stesso modo» di SPY e QQQ (`stock/dati/scarica.py`, `misura_scarto`, le misure di `ESITO_CONTROLLI.md`): il primo giorno di borsa di ogni trimestre dal 2016 al 2024, tre finestre di 5 minuti alle 10:00, alle 12:30 e alle 15:30, una fotografia per minuto (l'ultima quotazione valida del minuto, `stock/dati/scarto.py`), la **mediana** di tutte le fotografie e **metà per lato**; con meno di 20 fotografie 1 punto base di metà scarto (le regole). Le azioni: le misure della prova 23 (META, se mancasse, quella di FB; un titolo senza misura avrebbe la più alta delle misure, e si direbbe).
* **Le candele da 3 minuti**: i minuti della seduta del calendario di Alpaca (apertura ≤ t < chiusura) a blocchi fissi dalle 9:30 (9:30-9:32, 9:33-9:35, …; 130 candele nei giorni interi, 70 nelle chiusure alle 13:00); un blocco senza minuti non c'è; nessun giorno si toglie per i minuti mancanti (la regola dice solo che il blocco vuoto non c'è). I minuti doppi tengono l'ultimo; quelli con un prezzo mancante o non positivo non contano.
* **La EMA a 9 e i frazionamenti**: la EMA è sulle chiusure delle candele, continua da un giorno all'altro; un frazionamento (dalle azioni societarie di Alpaca) **riscala la EMA** del rapporto il giorno dello stacco: è lo stesso che calcolarla sui prezzi corretti per i frazionamenti, come fa un grafico. I dividendi e le scissioni non si correggono (i grafici di solito non lo fanno). Parte dalla prima candela del 2016 del titolo (per un titolo quotato dopo, dalla sua prima candela); i giorni senza candele si saltano (la EMA riprende dall'ultima candela vista, come un grafico della sola seduta).
* **Il VWAP**: quello delle candele da 3 minuti del giorno fino a quella compresa, con (apertura + massimo + minimo + chiusura)/4; se il volume del giorno fino lì è zero il VWAP non c'è e quella candela non fa incroci. **L'incrocio** è stretto (EMA > VWAP per «sopra», EMA < VWAP per «sotto») e si confronta con la candela prima **dello stesso giorno** (dalla seconda candela del giorno).
* **Il minuto dopo**: ogni decisione alla chiusura di una candela si esegue all'apertura del primo minuto della seduta dopo la fine del suo blocco (se il minuto subito dopo manca, il primo che c'è). Se nella seduta non c'è più un minuto: un ingresso non si fa (si conta); un'uscita va all'asta di chiusura (si conta).
* **L'asta di chiusura**: la chiusura della barra al giorno di Alpaca (come scambiata), con i costi di ogni ordine; se la barra al giorno manca, la chiusura dell'ultimo minuto della seduta (si conta). L'ora dell'asta è la chiusura del calendario.
* **L'uscita sulla media**: la chiusura è **strettamente** dall'altra parte della EMA della stessa candela (la EMA che comprende quella chiusura, come sul grafico), dalla candela dopo quella del segnale d'ingresso. Nella variante A, se alla candela dell'incrocio contrario la chiusura non ha già passato la media, l'uscita si conta come «all'incrocio contrario»; un nuovo incrocio nella stessa direzione della posizione (possibile solo con EMA e VWAP uguali) non fa niente, salvo che la posizione esca nella stessa candela: allora si rientra.
* **La variante B**: il ritorno si cerca dalla candela **dopo** quella dell'incrocio, nello **stesso giorno** (il regime è quello del VWAP della seduta: l'attesa finisce con la giornata); il minimo (o il massimo) si confronta con la EMA della stessa candela; un incrocio in una candela (contrario o no) chiude l'attesa di prima e ne apre una nuova da quell'incrocio, e quella candela non è un ritorno. Se al ritorno si è già nella stessa direzione la posizione resta com'è e l'ingresso dell'incrocio è consumato; un ritorno all'ultima candela o senza il minuto dopo consuma l'ingresso senza farlo.
* **Da quando**: gli indici decidono dal 1° febbraio 2016; **le azioni dal 2 maggio 2016**, il primo giorno di borsa del primo mese dell'elenco delle 10 di allora (`dieci_di_allora.csv` comincia dal maggio 2016). Ogni conto è in contanti (100'000 dollari) alla chiusura del giorno di borsa prima. Le chiusure anticipate entrano (70 candele).
* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-67): ogni giorno il DTB3 del giorno prima /360 per i giorni di calendario dalla chiusura prima, sulla **parte del periodo senza posizione**: per ogni parte 1 − (minuti con una posizione aperta, dall'esecuzione dell'ingresso a quella dell'uscita) / (1440 × giorni di calendario), la media delle parti; una parte con una posizione aperta non rende niente in quei minuti (anche il 2% che resta e i soldi della vendita allo scoperto: la lettura più prudente). Si somma ai rendimenti come `p058.con_i_contanti`.
* **Oltre i contanti** (come le prove 59-67, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. **L'asticella** usa le serie salvate prima del lancio (senza le `P068_` di un lancio di prima) più le 8 della prova. **Tenere lo SPY**: le chiusure della barra al giorno di Alpaca con i dividendi (`integrazioni.azioni_complete`, come la prova 1), sugli stessi giorni. **I trimestri**: le finestre di `METODO.md` dal 2016 (`p054.trimestri`). La soglia dello Sharpe corretto è 0,80.
* **Le barre al minuto**: per ogni titolo e anno l'archivio delle prove 1, 2, 17 e 23 (`1Min_raw`, feed «sip», come scambiate) se ha i minuti di almeno il 90% dei giorni con la barra al giorno del titolo in quell'anno; altrimenti l'anno si scarica da Alpaca (feed «sip», come scambiato, si tiene solo la seduta) in un archivio a parte. Si chiedono fino al 31 dicembre 2024: il periodo chiuso non si scarica.
* **Le letture**: il guadagno di un'operazione prima dei costi è verso × (prezzo d'uscita / prezzo d'ingresso − 1); il t è sulla media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti); la fascia oraria è quella dell'esecuzione dell'ingresso (prima ora: entro 60 minuti dall'apertura; ultima ora: negli ultimi 60 minuti prima della chiusura del calendario, anche nelle chiusure alle 13:00; metà giornata: il resto); le operazioni di un titolo contano nel gruppo solo nei giorni in cui il titolo è nel gruppo.

## I dati

* **Il 2016-2024**: 2264 giorni di borsa dal 2016-01-04 al 2024-12-31 (18 chiusure anticipate); MS con candele in 2264 giorni (9 con blocchi senza minuti), 293060 candele; i minuti: scaricate 9 anni; frazionamenti nessuno.
* **Il periodo del video**: 289 giorni di borsa dal 2025-01-02 al 2026-02-27 (in contanti alla chiusura del 2024-12-31); MS con candele in 289 giorni (0 con blocchi senza minuti); la EMA continua dalle candele dal 2024-12-01; frazionamenti nessuno. Il tratto: 98 giorni dal 2025-05-28 al 2025-10-15 (in contanti alla chiusura del 2025-05-27).
* **I giorni nuovi**: 46 giorni di borsa dal 2026-10-01 al 2026-12-04 (l'ultima seduta chiusa prima del calcolo, 2026-12-06 15:21 UTC); MS con candele in 46 giorni (0 con blocchi senza minuti); frazionamenti nessuno.
* **Lo scarto di MS** (metà per lato): **1.148 punti base**, misurato come IWM e DIA nella prova 68: mediana dello scarto intero 2.30 punti base su 530 fotografie (36 primi giorni dei trimestri del 2016-2024); lo stesso nei periodi da leggere.
* **Il conto arriva a zero o sotto e si chiude** (le commissioni sulle azioni arrotondate per eccesso e lo scarto su un conto che scende): quel giorno −100%, poi 0; senza la chiusura, come nella prova 68, dal giorno dopo i rendimenti di quella versione sarebbero stati esattamente quelli senza costi; con i costi doppi a zero la condizione 3 dell'esame non passa: P068b_MS_A costi doppi il 2020-12-01 (la condizione 3 non passa); P068b_MS_B costi doppi il 2022-05-04 (la condizione 3 non passa); P068b_MS_A con il VWAP (H+L+C)/3 costi doppi il 2020-10-22; P068b_MS_B con il VWAP (H+L+C)/3 costi doppi il 2022-05-17.
* **I tagli controllati**: il 2016-2024 dal 1° gennaio 2016 al 31 dicembre 2024; il periodo del video dal 1° dicembre 2024 (solo la EMA) al 27 febbraio 2026; i giorni nuovi dal 1° ottobre 2026; nessun giorno dal 28 febbraio al 30 settembre 2026.

## In breve (il 2016-2024, decide)

| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / campionamenti | Miscela |
|---|---|---|---|---|---|---|---|---|
| P068b_MS_A | -3.36 | 0.78 | 0.00 | -2.38 | 3% | **bocciata** | 0.04 / -10.02 / 0% | **bocciata** |
| P068b_MS_B | -4.02 | 0.78 | 0.00 | -2.31 | 6% | **bocciata** | 0.08 / -12.00 / 0% | **bocciata** |

## L'esame da sola e quello della miscela (il 2016-2024)

### P068b_MS_A — MS, variante A (all'incrocio)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +77.0% / -95.5% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-3.36** (senza costi 0.49) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 54, di cui 18 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -10.02) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -2.38 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 1 su 32 (3%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -3.17 / 0.70 / -2.33; -3.35 | 0.90 |
| Volatilità annua | 10.8% | 17.5% |
| Perdita massima dal picco | -95.6% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.08 | — |
| Anno per anno | 2016: -44.2% 2017: -21.6% 2018: -29.7% 2019: -39.3% 2020: -5.5% 2021: -19.4% 2022: -20.9% 2023: -33.4% 2024: -39.4% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -36.77% l'anno, t -9.98; beta 0.05.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -3.36 contro 0.78, differenza -4.14, correlazione 0.08, z -9.04 (p a una coda 1.000).
* **Senza il mese migliore** (2020-03, +17.1%): Sharpe -3.78 contro -3.36, t -11.23 contro -10.02; lo SPY senza lo stesso mese 0.97 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -3.10, con i costi doppi -2.27; correlazione con la miscela **0.04** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-0.18** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -10.02, senza marzo 2020 -11.23** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P068b_MS_B — MS, variante B (al primo ritorno dopo l'incrocio)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +15.3% / -92.4% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-4.02** (senza costi -0.02) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 54, di cui 18 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -12.00) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -2.31 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 2 su 32 (6%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -3.76 / 0.26 / -2.27; -4.02 | 0.90 |
| Volatilità annua | 7.6% | 17.5% |
| Perdita massima dal picco | -92.4% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.14 | — |
| Anno per anno | 2016: -29.8% 2017: -25.8% 2018: -27.2% 2019: -27.6% 2020: -15.7% 2021: -20.1% 2022: -27.2% 2023: -24.4% 2024: -25.5% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -31.51% l'anno, t -13.46; beta 0.06.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -4.02 contro 0.78, differenza -4.80, correlazione 0.14, z -10.85 (p a una coda 1.000).
* **Senza il mese migliore** (2020-03, +9.3%): Sharpe -4.79 contro -4.02, t -14.22 contro -12.00; lo SPY senza lo stesso mese 0.97 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -3.93, con i costi doppi -2.28; correlazione con la miscela **0.08** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-0.08** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -12.00, senza marzo 2020 -14.22** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Il periodo del video, da leggere (non decide)

Dal 2025-01-02 al 2026-02-27, un conto da **10'000 dollari senza leva** (ogni posizione il 98% del conto), i costi della prova; i numeri del video dalla sua seconda immagine. Il tenere MS e lo SPY sugli stessi giorni, con i dividendi.

| | Il video | A | B | A, VWAP (H+L+C)/3 | B, VWAP (H+L+C)/3 | Tenere MS | Tenere lo SPY |
|---|---|---|---|---|---|---|---|
| Guadagno (senza i contanti al tasso) | +200.1% | -41.4% | -31.2% | -40.7% | -28.3% | +36.9% | +18.4% |
| Netto (dollari, conto di 10'000) | +20,010 | -4,136 | -3,116 | -4,072 | -2,828 | +3,690 | +1,842 |
| Operazioni | 174 | 819 | 659 | 831 | 652 | — | — |
| Vincenti (netto sopra zero) | 55.8% | 26.5% | 21.5% | 26.7% | 21.0% | — | — |
| Sharpe annuo sui rendimenti di ogni giorno (come le prove) | 1.80 (non dice come) | -3.39 | -4.15 | -3.02 | -3.02 | 1.02 | 0.88 |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | 1.80 (non dice come) | -1.04 | -1.64 | -0.93 | -1.22 | 0.34 | 0.37 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -22.2% | -43.2% | -31.8% | -44.0% | -31.1% | -29.2% | -18.8% |
| Perdita massima sulle operazioni chiuse | — | -43.1% | -31.7% | -44.0% | -31.0% | — | — |
| Guadagni / perdite | 2.17 | 0.60 | 0.54 | 0.60 | 0.59 | — | — |
| Vincita media / perdita media (dollari) | 382 / 221 | 28 / 17 | 26 / 13 | 27 / 17 | 29 / 13 | — | — |
| Commissioni (dollari) | 522 | 1,638 | 1,318 | 1,662 | 1,304 | — | — |
| Scarto e slittamento (dollari) | — | 2,004 | 1,802 | 1,996 | 1,770 | — | — |
| Guadagno senza costi / con i costi doppi | — | -4.6% / -69.6% | -0.3% / -56.1% | -2.3% / -70.2% | +3.6% / -54.1% | — | — |
| Con i contanti al tasso: guadagno; Sharpe annuo oltre i contanti | — | -38.6%; -3.40 | -27.9%; -4.16 | -37.9%; -3.03 | -24.9%; -3.03 | — | — |
| Operazioni al giorno; comprate; prima dei costi (punti base per operazione) | — | 2.8; 51.9%; -0.50 | 2.3; 54.5%; +0.00 | 2.9; 51.7%; -0.19 | 2.3; 54.0%; +0.62 | — | — |
| Uscite: sulla media / all'incrocio contrario / alla chiusura del giorno | — | 790 / 3 / 26 | 644 / 0 / 15 | 799 / 6 / 26 | 637 / 0 / 15 | — | — |

### Il tratto dal 2025-05-28 al 2025-10-15 (le due date leggibili del video)

Un conto nuovo da 10'000 dollari (i numeri del video sono di tutto il suo periodo: qui non si mettono accanto).

| | A | B | A, VWAP (H+L+C)/3 | B, VWAP (H+L+C)/3 | Tenere MS | Tenere lo SPY |
|---|---|---|---|---|---|---|
| Guadagno (senza i contanti al tasso) | -14.7% | -11.2% | -19.4% | -11.9% | +26.8% | +13.2% |
| Netto (dollari, conto di 10'000) | -1,473 | -1,116 | -1,940 | -1,189 | +2,675 | +1,317 |
| Operazioni | 279 | 223 | 286 | 222 | — | — |
| Vincenti (netto sopra zero) | 27.6% | 21.5% | 25.2% | 19.4% | — | — |
| Sharpe annuo sui rendimenti di ogni giorno (come le prove) | -5.14 | -4.79 | -7.00 | -4.81 | 3.34 | 3.24 |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | -1.05 | -1.13 | -1.23 | -1.67 | 1.03 | 0.92 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -15.9% | -12.2% | -20.6% | -12.5% | -5.8% | -3.0% |
| Perdita massima sulle operazioni chiuse | -15.6% | -12.1% | -20.5% | -12.3% | — | — |
| Guadagni / perdite | 0.55 | 0.50 | 0.42 | 0.48 | — | — |
| Vincita media / perdita media (dollari) | 23 / 16 | 23 / 13 | 20 / 16 | 26 / 13 | — | — |
| Commissioni (dollari) | 558 | 446 | 572 | 444 | — | — |
| Scarto e slittamento (dollari) | 842 | 685 | 835 | 677 | — | — |
| Guadagno senza costi / con i costi doppi | -0.9% / -27.4% | +0.1% / -21.6% | -5.8% / -31.8% | -0.8% / -22.2% | — | — |
| Con i contanti al tasso: guadagno; Sharpe annuo oltre i contanti | -13.4%; -5.15 | -9.7%; -4.79 | -18.1%; -7.01 | -10.5%; -4.82 | — | — |
| Operazioni al giorno; comprate; prima dei costi (punti base per operazione) | 2.8; 54.5%; -0.30 | 2.3; 55.6%; +0.05 | 2.9; 53.8%; -2.10 | 2.3; 55.0%; -0.33 | — | — |
| Uscite: sulla media / all'incrocio contrario / alla chiusura del giorno | 269 / 2 / 8 | 218 / 0 / 5 | 277 / 1 / 8 | 217 / 0 / 5 | — | — |

### La leva che servirebbe per il +200,1% del video (solo un conto)

* **Variante A** (senza leva -41.4% sulle operazioni del periodo del video, senza i contanti): nessuna leva arriva al +200,1%: senza leva non si guadagna, e la leva fa perdere di più.
* **Variante B** (senza leva -31.2% sulle operazioni del periodo del video, senza i contanti): nessuna leva arriva al +200,1%: senza leva non si guadagna, e la leva fa perdere di più.

## I giorni nuovi, da leggere (non decidono)

Dal 2026-10-01 al 2026-12-04, un conto da 10'000 dollari senza leva; la EMA dalla prima candela del 1° ottobre. Gli stessi numeri del periodo del video.

| | A | B | A, VWAP (H+L+C)/3 | B, VWAP (H+L+C)/3 | Tenere MS | Tenere lo SPY |
|---|---|---|---|---|---|---|
| Guadagno (senza i contanti al tasso) | -12.6% | -9.3% | -11.1% | -9.2% | -8.1% | -4.7% |
| Netto (dollari, conto di 10'000) | -1,258 | -934 | -1,107 | -918 | -813 | -475 |
| Operazioni | 148 | 115 | 140 | 114 | — | — |
| Vincenti (netto sopra zero) | 23.0% | 19.1% | 23.6% | 19.3% | — | — |
| Sharpe annuo sui rendimenti di ogni giorno (come le prove) | -7.24 | -8.38 | -6.87 | -8.23 | -1.18 | -1.07 |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | -1.49 | -1.83 | -1.67 | -1.53 | -0.86 | -1.42 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -13.6% | -9.8% | -12.1% | -9.6% | -14.6% | -11.5% |
| Perdita massima sulle operazioni chiuse | -13.4% | -9.5% | -11.9% | -9.3% | — | — |
| Guadagni / perdite | 0.42 | 0.32 | 0.46 | 0.34 | — | — |
| Vincita media / perdita media (dollari) | 27 / 19 | 20 / 15 | 28 / 19 | 22 / 15 | — | — |
| Commissioni (dollari) | 296 | 230 | 280 | 228 | — | — |
| Scarto e slittamento (dollari) | 448 | 353 | 428 | 352 | — | — |
| Guadagno senza costi / con i costi doppi | -5.4% / -19.5% | -3.6% / -14.9% | -4.2% / -17.7% | -3.5% / -14.7% | — | — |
| Con i contanti al tasso: guadagno; Sharpe annuo oltre i contanti | -12.0%; -7.25 | -8.7%; -8.39 | -10.4%; -6.89 | -8.5%; -8.24 | — | — |
| Operazioni al giorno; comprate; prima dei costi (punti base per operazione) | 3.2; 49.3%; -3.75 | 2.5; 48.7%; -3.24 | 3.0; 49.3%; -3.05 | 2.5; 48.2%; -3.17 | — | — |
| Uscite: sulla media / all'incrocio contrario / alla chiusura del giorno | 144 / 0 / 4 | 114 / 0 / 1 | 136 / 0 / 4 | 113 / 0 / 1 | — | — |

## Da leggere accanto (il 2016-2024, non cambiano l'esito)

### P068b_MS_A — MS, variante A (all'incrocio)

* **Le operazioni**: 6540 in 2245 giorni di borsa (2.9 al giorno nel gruppo, 2.91 per titolo e giorno); durata media 21 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.69 punti base (t per operazione 1.46), vincenti 34% su 6540**; t sulla media di ogni giorno **8.23** su 2022 giorni; mediana -6.35 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +1.59 punti base (t per operazione 2.18), vincenti 35% su 3311; t sulla media di ogni giorno **5.70** su 1824 giorni; vendute -0.23 punti base (t per operazione -0.39), vincenti 34% su 3229; t sulla media di ogni giorno **3.83** su 1769 giorni.
* **Ogni titolo a sé** (punti base prima dei costi, operazioni): MS +0.69 (6540).
* **Per anno** (punti base prima dei costi, operazioni): 2016 -1.45 (730), 2017 +1.67 (671), 2018 +0.45 (770), 2019 -1.51 (745), 2020 +4.74 (688), 2021 +1.55 (683), 2022 +1.64 (753), 2023 -0.45 (740), 2024 +0.01 (760).
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.74 (2069), metà giornata +1.00 (3757), ultima ora -1.08 (714).
* **Le uscite**: sulla media 6276, all'incrocio contrario 44, alla chiusura del giorno 220 (delle uscite sulla media o all'incrocio, 30 eseguite all'asta perché nella seduta non c'era il minuto dopo).
* **Gli eventi contati**: ingresso saltato: l'ultima candela del giorno 45, ingresso saltato: senza il minuto dopo nella seduta 0, segnale nella direzione già tenuta 0, uscita all'asta: senza il minuto dopo nella seduta 30, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0.
* **I costi pagati** (con i costi): commissioni 43,333 dollari, scarto e slittamento 56,294, su 341,690,796 dollari scambiati (**2.92 punti base per lato** in media); il conto finisce 144,967 dollari sotto quello senza costi.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 96.3%; guadagno totale con i costi -95.5% contro -96.2% con i contanti a zero.
* **Il 2020**: la strategia -5.5% (Sharpe oltre i contanti -0.29, perdita massima -19.0%), lo SPY +18.5% (0.68).
* **Il 2022**: la strategia -20.9% (Sharpe oltre i contanti -2.21, perdita massima -25.6%), lo SPY -18.2% (-0.79).

### P068b_MS_B — MS, variante B (al primo ritorno dopo l'incrocio)

* **Le operazioni**: 5112 in 2245 giorni di borsa (2.3 al giorno nel gruppo, 2.28 per titolo e giorno); durata media 16 minuti.
* **Il guadagno di un'operazione prima dei costi**: **-0.02 punti base (t per operazione -0.05), vincenti 30% su 5112**; t sulla media di ogni giorno **4.36** su 2006 giorni; mediana -5.08 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +0.78 punti base (t per operazione 1.14), vincenti 30% su 2633; t sulla media di ogni giorno **3.17** su 1732 giorni; vendute -0.87 punti base (t per operazione -1.69), vincenti 30% su 2479; t sulla media di ogni giorno **0.80** su 1654 giorni.
* **Ogni titolo a sé** (punti base prima dei costi, operazioni): MS -0.02 (5112).
* **Per anno** (punti base prima dei costi, operazioni): 2016 +0.35 (571), 2017 -0.41 (531), 2018 -0.34 (605), 2019 -0.42 (583), 2020 +2.41 (566), 2021 +0.25 (534), 2022 -1.24 (578), 2023 -0.79 (555), 2024 +0.01 (589).
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.05 (1040), metà giornata +0.11 (3501), ultima ora -0.95 (571).
* **Le uscite**: sulla media 5001, all'incrocio contrario 0, alla chiusura del giorno 111 (delle uscite sulla media o all'incrocio, 23 eseguite all'asta perché nella seduta non c'era il minuto dopo).
* **Gli eventi contati**: ingresso saltato: l'ultima candela del giorno 45, ingresso saltato: senza il minuto dopo nella seduta 0, segnale nella direzione già tenuta 0, uscita all'asta: senza il minuto dopo nella seduta 23, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0.
* **I costi pagati** (con i costi): commissioni 39,801 dollari, scarto e slittamento 54,233, su 329,178,930 dollari scambiati (**2.86 punti base per lato** in media); il conto finisce 90,276 dollari sotto quello senza costi.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 97.9%; guadagno totale con i costi -92.4% contro -93.6% con i contanti a zero.
* **Il 2020**: la strategia -15.7% (Sharpe oltre i contanti -1.25, perdita massima -19.0%), lo SPY +18.5% (0.68).
* **Il 2022**: la strategia -27.2% (Sharpe oltre i contanti -4.13, perdita massima -29.4%), lo SPY -18.2% (-0.79).

### Il VWAP su (massimo + minimo + chiusura)/3

* **Variante A, VWAP (H+L+C)/3**: Sharpe oltre i contanti con i costi **-3.67** (con (O+H+L+C)/4 -3.36), senza costi 0.38, costi doppi -2.44; guadagno totale con i costi -96.3%; 6472 operazioni (con (O+H+L+C)/4 6540, con lo stesso ingresso 4744); prima dei costi +0.53 punti base (t per operazione 1.10), vincenti 34% su 6472; t sulla media di ogni giorno **8.88** su 2019 giorni.
* **Variante B, VWAP (H+L+C)/3**: Sharpe oltre i contanti con i costi **-3.94** (con (O+H+L+C)/4 -4.02), senza costi 0.09, costi doppi -2.22; guadagno totale con i costi -91.5%; 5087 operazioni (con (O+H+L+C)/4 5112, con lo stesso ingresso 4567); prima dei costi +0.12 punti base (t per operazione 0.28), vincenti 30% su 5087; t sulla media di ogni giorno **5.05** su 2004 giorni.

## Esito

* **P068b_MS_A** (MS, variante A (all'incrocio)): da sola bocciata; miscela non entra.
* **P068b_MS_B** (MS, variante B (al primo ritorno dopo l'incrocio)): da sola bocciata; miscela non entra.

Nessuna delle due serie passa un esame.
Il periodo del video e i giorni nuovi si leggono e non decidono.

Nel conto: 5 prove (2 varianti, ciascuna da sola e per la miscela, più l'apertura del periodo chiuso solo per MS); il VWAP su (H+L+C)/3 è una lettura e non conta.
