# Prova 68 — risultati

Calcolato da `python -m stock.prove.p068` il 2026-12-06 08:00 UTC con le regole di `P068_ema9_vwap_3_minuti.md` (committate prima). Il calendario, le barre al minuto e al giorno (come scambiate, feed «sip»), le azioni societarie e le quotazioni per lo scarto di IWM e DIA da Alpaca; DTB3 di FRED dal 1954-01-04 al 2026-12-03 (i contanti al tasso nelle ore senza posizione, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 156 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 8 della prova).

**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):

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

* **Il calendario di Alpaca**: 2264 giorni di borsa dal 2016-01-04 al 2024-12-31, di cui 18 chiusure anticipate (70 candele).
* **Le barre al minuto** (giorni con candele; giorni con meno candele della seduta per blocchi senza minuti; la fonte): SPY 2264, 7, archivio delle prove 1-23 9 anni; QQQ 2264, 6, scaricate 9 anni; IWM 2264, 6, scaricate 9 anni; DIA 2264, 6, scaricate 9 anni; AAPL 2264, 6, scaricate 9 anni; AGN 1095, 7, scaricate 5 anni; AMD 2264, 6, scaricate 9 anni; AMZN 2264, 6, scaricate 9 anni; AVGO 2264, 26, scaricate 9 anni; BA 2264, 9, scaricate 9 anni; BAC 2264, 7, scaricate 9 anni; C 2264, 7, scaricate 9 anni; CRM 2264, 7, scaricate 9 anni; DHR 2264, 27, scaricate 9 anni; GE 2264, 7, scaricate 9 anni; GOOG 2264, 123, scaricate 9 anni; GOOGL 2264, 107, scaricate 9 anni; INTC 2264, 6, scaricate 9 anni; JNJ 2264, 8, scaricate 9 anni; JPM 2264, 7, scaricate 9 anni; LLY 2264, 38, scaricate 9 anni; META 2264, 6, scaricate 9 anni; MRNA 1526, 77, scaricate 7 anni; MSFT 2264, 6, scaricate 9 anni; MU 2264, 6, scaricate 9 anni; NFLX 2264, 7, scaricate 9 anni; NVDA 2264, 6, scaricate 9 anni; PFE 2264, 8, scaricate 9 anni; PG 2264, 8, scaricate 9 anni; PLTR 1070, 4, scaricate 5 anni; PYPL 2264, 6, scaricate 9 anni; QCOM 2264, 6, scaricate 9 anni; SMCI 1915, 1277, scaricate 9 anni; TSLA 2264, 7, scaricate 9 anni; V 2264, 9, scaricate 9 anni; WFC 2264, 9, scaricate 9 anni; XOM 2264, 9, scaricate 9 anni.
* **I frazionamenti** (la EMA riscalata): AAPL 2020-08-31 (4), AMZN 2022-06-06 (20), AVGO 2024-07-15 (10), DHR 2016-07-05 (1.319), GE 2021-08-02 (0.125), GOOG 2022-07-18 (20), GOOGL 2022-07-18 (20), NVDA 2021-07-20 (4), NVDA 2024-06-10 (10), SMCI 2024-10-01 (10), TSLA 2020-08-31 (5), TSLA 2022-08-25 (3).
* **Lo scarto** (metà per lato, punti base): SPY 0.185 e QQQ 0.280 (le prove 1 e 2); IWM 0.332 (mediana dello scarto intero 0.66 su 541 fotografie), DIA 0.303 (mediana dello scarto intero 0.61 su 531 fotografie) (36 primi giorni dei trimestri); le azioni: AAPL 0.41, AGN 2.17, AMD 1.20, AMZN 1.50, AVGO 2.88, BA 1.43, BAC 1.71, C 0.85, CRM 1.41, DHR 1.75, GE 2.37, GOOG 2.22, GOOGL 2.18, INTC 1.07, JNJ 0.69, JPM 0.58, LLY 1.86, META 0.78, MRNA 4.61, MSFT 0.52, MU 1.19, NFLX 2.10, NVDA 1.31, PFE 1.38, PG 0.64, PLTR 3.06, PYPL 1.17, QCOM 0.94, SMCI 10.03, TSLA 1.80, V 0.69, WFC 1.03, XOM 0.65.
* **Le 10 di allora**: 104 mesi dal 2016-05 al 2024-12, 33 titoli diversi.

## In breve

| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / campionamenti | Miscela |
|---|---|---|---|---|---|---|---|---|
| P068_indici_A | -6.72 | 0.78 | 0.00 | -1.72 | 0% | **bocciata** | 0.03 / -20.05 / 0% | **bocciata** |
| P068_indici_B | -6.72 | 0.78 | 0.00 | -1.39 | 0% | **bocciata** | -0.03 / -20.05 / 0% | **bocciata** |
| P068_azioni_A | -2.08 | 0.75 | 0.00 | -1.80 | 38% | **bocciata** | 0.01 / -6.12 / 0% | **bocciata** |
| P068_azioni_B | -0.56 | 0.75 | 0.00 | -2.06 | 12% | **bocciata** | 0.01 / -1.64 / 0% | **bocciata** |

## L'esame da sola e quello della miscela

### P068_indici_A — i fondi dei quattro indici, variante A (all'incrocio)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +12.8% / -99.6% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-6.72** (senza costi -0.14) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 52, di cui 17 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -20.05) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -1.72 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 0 su 32 (0%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -6.53 / 0.35 / -1.68; -6.71 | 0.90 |
| Volatilità annua | 9.4% | 17.5% |
| Perdita massima dal picco | -99.6% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.04 | — |
| Anno per anno | 2016: -18.2% 2017: -20.4% 2018: -18.4% 2019: -22.6% 2020: -21.5% 2021: -26.2% 2022: -37.1% 2023: -50.8% 2024: -94.6% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -63.82% l'anno, t -9.46; beta 0.02.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -6.72 contro 0.78, differenza -7.50, correlazione 0.04, z -15.78 (p a una coda 1.000).
* **Senza il mese migliore** (2019-08, +0.5%): Sharpe -6.77 contro -6.72, t -20.12 contro -20.05; lo SPY senza lo stesso mese 0.80 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -6.88, con i costi doppi -1.73; correlazione con la miscela **0.03** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-1.21** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -20.05, senza marzo 2020 -20.13** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P068_indici_B — i fondi dei quattro indici, variante B (al primo ritorno dopo l'incrocio)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +19.2% / -81.6% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-6.72** (senza costi -0.00) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 52, di cui 17 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -20.05) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -1.39 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 0 su 32 (0%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -6.09 / 0.71 / -1.37; -6.71 | 0.90 |
| Volatilità annua | 3.1% | 17.5% |
| Perdita massima dal picco | -81.8% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | -0.03 | — |
| Anno per anno | 2016: -13.3% 2017: -14.5% 2018: -12.2% 2019: -15.9% 2020: -13.8% 2021: -13.5% 2022: -24.7% 2023: -21.3% 2024: -23.7% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -20.87% l'anno, t -19.25; beta -0.00.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -6.72 contro 0.78, differenza -7.50, correlazione -0.03, z -15.30 (p a una coda 1.000).
* **Senza il mese migliore** (2018-03, +1.3%): Sharpe -6.90 contro -6.72, t -20.49 contro -20.05; lo SPY senza lo stesso mese 0.81 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -6.70, con i costi doppi -1.42; correlazione con la miscela **-0.03** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.19** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -20.05, senza marzo 2020 -20.63** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P068_azioni_A — le 10 azioni più scambiate di allora, variante A (all'incrocio)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2182 (2016-05-02 → 2024-12-31; in contanti alla chiusura del 2016-04-29) | 2182 |
| Guadagno totale senza costi / con i costi / costi doppi | +29.2% / -100.0% / -100.0% | +229.6% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-2.08** (senza costi 0.20) | 0.75 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 52, di cui 17 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -6.12) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -1.80 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 12 su 32 (38%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -2.03 / 0.60 / -1.75; -2.08 | 0.87 |
| Volatilità annua | 43.5% | 17.6% |
| Perdita massima dal picco | -100.0% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.01 | — |
| Anno per anno | 2016: -28.4% 2017: -39.0% 2018: -52.1% 2019: -83.0% 2020: -100.0% 2021: +2.7% 2022: +4.4% 2023: +3.2% 2024: +12.9% | 2016: +10.1% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2182 giorni, Newey-West con 7 ritardi): -90.77% l'anno, t -3.20; beta 0.01.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2182 giorni): -2.08 contro 0.75, differenza -2.84, correlazione 0.01, z -5.90 (p a una coda 1.000).
* **Senza il mese migliore** (2022-03, +4.5%): Sharpe -2.10 contro -2.08, t -6.16 contro -6.12; lo SPY senza lo stesso mese 0.74 (con 0.75).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -2.08, con i costi doppi -1.73; correlazione con la miscela **0.01** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-1.20** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -6.12, senza marzo 2020 -16.38** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P068_azioni_B — le 10 azioni più scambiate di allora, variante B (al primo ritorno dopo l'incrocio)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2182 (2016-05-02 → 2024-12-31; in contanti alla chiusura del 2016-04-29) | 2182 |
| Guadagno totale senza costi / con i costi / costi doppi | +11.9% / -100.0% / -100.0% | +229.6% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-0.56** (senza costi -0.21) | 0.75 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 52, di cui 17 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -1.64) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -2.06 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 4 su 32 (12%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -0.55 / 0.41 / -2.02; -0.56 | 0.87 |
| Volatilità annua | 433.1% | 17.6% |
| Perdita massima dal picco | -100.0% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.00 | — |
| Anno per anno | 2016: -21.9% 2017: -29.6% 2018: -36.2% 2019: -46.7% 2020: -73.0% 2021: -100.3% 2022: -2.5% 2023: +7.2% 2024: +0.9% | 2016: +10.1% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2182 giorni, Newey-West con 7 ritardi): -242.18% l'anno, t -1.44; beta 0.06.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2182 giorni): -0.56 contro 0.75, differenza -1.31, correlazione 0.00, z -2.73 (p a una coda 0.997).
* **Senza il mese migliore** (2022-03, +2.6%): Sharpe -0.56 contro -0.56, t -1.64 contro -1.64; lo SPY senza lo stesso mese 0.74 (con 0.75).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -0.57, con i costi doppi -2.02; correlazione con la miscela **0.01** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-0.51** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -1.64, senza marzo 2020 -1.63** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Da leggere accanto (non cambiano l'esito)

### P068_indici_A — i fondi dei quattro indici, variante A (all'incrocio)

* **Le operazioni**: 26619 in 2245 giorni di borsa (11.9 al giorno nel gruppo, 2.96 per titolo e giorno); durata media 21 minuti.
* **Il guadagno di un'operazione prima dei costi**: **-0.07 punti base (t per operazione -0.50), vincenti 34% su 26619**; t sulla media di ogni giorno **6.88** su 2209 giorni; mediana -3.48 punti base.
* **Comprate contro vendute** (prima dei costi): comprate -0.03 punti base (t per operazione -0.15), vincenti 35% su 13847; t sulla media di ogni giorno **2.50** su 2159 giorni; vendute -0.11 punti base (t per operazione -0.54), vincenti 32% su 12772; t sulla media di ogni giorno **1.66** su 2120 giorni.
* **Ogni titolo a sé** (punti base prima dei costi, operazioni): DIA -0.20 (6639), IWM -0.09 (6548), QQQ +0.10 (6538), SPY -0.08 (6894).
* **Per anno** (punti base prima dei costi, operazioni): 2016 -0.43 (2860), 2017 -0.52 (3023), 2018 -0.01 (3037), 2019 -0.35 (3019), 2020 +0.54 (2934), 2021 +0.37 (2859), 2022 -0.37 (3003), 2023 -0.27 (2990), 2024 +0.45 (2894).
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.03 (7932), metà giornata -0.22 (15856), ultima ora +0.50 (2831).
* **Le uscite**: sulla media 25613, all'incrocio contrario 146, alla chiusura del giorno 860 (delle uscite sulla media o all'incrocio, 135 eseguite all'asta perché nella seduta non c'era il minuto dopo).
* **Gli eventi contati**: ingresso saltato: l'ultima candela del giorno 168, ingresso saltato: senza il minuto dopo nella seduta 0, segnale nella direzione già tenuta 0, uscita all'asta: senza il minuto dopo nella seduta 135, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0.
* **I costi pagati** (con i costi): commissioni 53,361 dollari, scarto e slittamento 40,018, su 516,882,775 dollari scambiati (**1.81 punti base per lato** in media); il conto finisce 94,507 dollari sotto quello senza costi.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 96.3%; guadagno totale con i costi -99.6% contro -99.7% con i contanti a zero.
* **Il 2020**: la strategia -21.5% (Sharpe oltre i contanti -3.87, perdita massima -21.4%), lo SPY +18.5% (0.68).
* **Il 2022**: la strategia -37.1% (Sharpe oltre i contanti -7.02, perdita massima -37.3%), lo SPY -18.2% (-0.79).

### P068_indici_B — i fondi dei quattro indici, variante B (al primo ritorno dopo l'incrocio)

* **Le operazioni**: 21109 in 2245 giorni di borsa (9.4 al giorno nel gruppo, 2.35 per titolo e giorno); durata media 15 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.01 punti base (t per operazione 0.05), vincenti 30% su 21109**; t sulla media di ogni giorno **5.48** su 2206 giorni; mediana -2.82 punti base.
* **Comprate contro vendute** (prima dei costi): comprate -0.04 punti base (t per operazione -0.26), vincenti 30% su 11154; t sulla media di ogni giorno **0.83** su 2118 giorni; vendute +0.06 punti base (t per operazione 0.32), vincenti 29% su 9955; t sulla media di ogni giorno **0.34** su 2068 giorni.
* **Ogni titolo a sé** (punti base prima dei costi, operazioni): DIA -0.03 (5187), IWM +0.19 (5161), QQQ -0.03 (5282), SPY -0.09 (5479).
* **Per anno** (punti base prima dei costi, operazioni): 2016 -0.12 (2319), 2017 -0.30 (2353), 2018 +0.23 (2403), 2019 -0.35 (2379), 2020 +0.57 (2314), 2021 +0.91 (2275), 2022 -1.03 (2436), 2023 -0.16 (2345), 2024 +0.40 (2285).
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora -0.22 (4270), metà giornata -0.03 (14593), ultima ora +0.70 (2246).
* **Le uscite**: sulla media 20622, all'incrocio contrario 0, alla chiusura del giorno 487 (delle uscite sulla media o all'incrocio, 124 eseguite all'asta perché nella seduta non c'era il minuto dopo).
* **Gli eventi contati**: ingresso saltato: l'ultima candela del giorno 133, ingresso saltato: senza il minuto dopo nella seduta 0, segnale nella direzione già tenuta 3, uscita all'asta: senza il minuto dopo nella seduta 124, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0.
* **I costi pagati** (con i costi): commissioni 42,336 dollari, scarto e slittamento 41,267, su 533,203,677 dollari scambiati (**1.57 punti base per lato** in media); il conto finisce 84,476 dollari sotto quello senza costi.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 97.9%; guadagno totale con i costi -81.6% contro -84.5% con i contanti a zero.
* **Il 2020**: la strategia -13.8% (Sharpe oltre i contanti -3.56, perdita massima -13.8%), lo SPY +18.5% (0.68).
* **Il 2022**: la strategia -24.7% (Sharpe oltre i contanti -6.72, perdita massima -24.5%), lo SPY -18.2% (-0.79).

### P068_azioni_A — le 10 azioni più scambiate di allora, variante A (all'incrocio)

* **Le operazioni**: 61301 in 2182 giorni di borsa (28.1 al giorno nel gruppo, 2.81 per titolo e giorno); durata media 21 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.16 punti base (t per operazione 0.87), vincenti 35% su 61301**; t sulla media di ogni giorno **5.66** su 2180 giorni; mediana -6.70 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +0.44 punti base (t per operazione 1.71), vincenti 35% su 31374; t sulla media di ogni giorno **1.15** su 2179 giorni; vendute -0.13 punti base (t per operazione -0.50), vincenti 34% su 29927; t sulla media di ogni giorno **0.75** su 2178 giorni.
* **Ogni titolo a sé** (punti base prima dei costi, operazioni): AAPL -0.58 (6224), AGN +1.63 (177), AMD +1.37 (4392), AMZN -0.45 (6029), AVGO -1.61 (899), BA +1.54 (1995), BAC -0.83 (2424), C +0.35 (553), CRM +5.14 (139), DHR +0.44 (118), GE +0.12 (628), GOOG -1.03 (104), GOOGL -0.54 (6245), INTC -3.79 (70), JNJ +1.23 (166), JPM -0.69 (1712), LLY +2.44 (182), META +0.30 (6112), MRNA +2.67 (364), MSFT -0.31 (6238), MU -0.80 (704), NFLX +0.45 (4343), NVDA +1.15 (5319), PFE -0.16 (198), PG +0.18 (177), PLTR -3.96 (57), PYPL +0.94 (466), QCOM -4.43 (82), SMCI +7.62 (465), TSLA +1.18 (2783), V +0.75 (181), WFC +0.11 (487), XOM -1.37 (1268).
* **Per anno** (punti base prima dei costi, operazioni): 2016 -0.52 (4940), 2017 -0.17 (7113), 2018 -0.45 (7038), 2019 -0.55 (6763), 2020 +1.33 (7006), 2021 +0.40 (6961), 2022 +0.36 (7270), 2023 -0.25 (7128), 2024 +1.06 (7082).
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.78 (19442), metà giornata -0.32 (35533), ultima ora +0.96 (6326).
* **Le uscite**: sulla media 59110, all'incrocio contrario 242, alla chiusura del giorno 1949 (delle uscite sulla media o all'incrocio, 324 eseguite all'asta perché nella seduta non c'era il minuto dopo).
* **Gli eventi contati**: ingresso saltato: l'ultima candela del giorno 404, ingresso saltato: senza il minuto dopo nella seduta 0, segnale nella direzione già tenuta 0, uscita all'asta: senza il minuto dopo nella seduta 324, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0.
* **Titolo-giorni dell'elenco senza candele** (la parte resta in contanti): 0 su 21820.
* **I costi pagati** (con i costi): commissioni 57,270 dollari, scarto e slittamento 38,144, su 220,089,802 dollari scambiati (**4.34 punti base per lato** in media); il conto finisce 108,614 dollari sotto quello senza costi.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 96.5%; guadagno totale con i costi -100.0% contro -100.0% con i contanti a zero.
* **Il 2020**: la strategia -100.0% (Sharpe oltre i contanti -3.67, perdita massima -100.0%), lo SPY +18.5% (0.68).
* **Il 2022**: la strategia +4.4% (Sharpe oltre i contanti 0.33, perdita massima -7.1%), lo SPY -18.2% (-0.79).

### P068_azioni_B — le 10 azioni più scambiate di allora, variante B (al primo ritorno dopo l'incrocio)

* **Le operazioni**: 49214 in 2182 giorni di borsa (22.6 al giorno nel gruppo, 2.26 per titolo e giorno); durata media 15 minuti.
* **Il guadagno di un'operazione prima dei costi**: **-0.12 punti base (t per operazione -0.74), vincenti 31% su 49214**; t sulla media di ogni giorno **3.52** su 2180 giorni; mediana -5.33 punti base.
* **Comprate contro vendute** (prima dei costi): comprate -0.15 punti base (t per operazione -0.69), vincenti 31% su 25298; t sulla media di ogni giorno **-1.50** su 2177 giorni; vendute -0.08 punti base (t per operazione -0.36), vincenti 30% su 23916; t sulla media di ogni giorno **-0.55** su 2174 giorni.
* **Ogni titolo a sé** (punti base prima dei costi, operazioni): AAPL -0.61 (5077), AGN +0.89 (148), AMD -0.81 (3518), AMZN +0.00 (4833), AVGO -0.90 (701), BA +1.58 (1581), BAC -1.09 (1952), C +1.14 (436), CRM +7.66 (106), DHR -0.68 (86), GE +0.39 (501), GOOG +4.14 (83), GOOGL +0.22 (4919), INTC -5.99 (56), JNJ +1.26 (135), JPM -0.55 (1346), LLY -0.26 (142), META +0.19 (4919), MRNA -3.21 (297), MSFT -0.62 (5004), MU -2.83 (583), NFLX +0.51 (3443), NVDA +0.49 (4365), PFE +0.44 (153), PG +0.66 (137), PLTR +0.03 (46), PYPL -0.87 (378), QCOM +1.97 (54), SMCI -8.34 (380), TSLA +1.44 (2268), V -0.89 (143), WFC +0.43 (398), XOM -0.85 (1026).
* **Per anno** (punti base prima dei costi, operazioni): 2016 -0.02 (3985), 2017 +0.09 (5689), 2018 -0.06 (5694), 2019 -0.34 (5436), 2020 +0.66 (5609), 2021 -0.23 (5530), 2022 -0.75 (5875), 2023 +0.36 (5706), 2024 -0.72 (5690).
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora -0.26 (11270), metà giornata -0.22 (32722), ultima ora +0.81 (5222).
* **Le uscite**: sulla media 48060, all'incrocio contrario 0, alla chiusura del giorno 1154 (delle uscite sulla media o all'incrocio, 267 eseguite all'asta perché nella seduta non c'era il minuto dopo).
* **Gli eventi contati**: ingresso saltato: l'ultima candela del giorno 274, ingresso saltato: senza il minuto dopo nella seduta 0, segnale nella direzione già tenuta 8, uscita all'asta: senza il minuto dopo nella seduta 267, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0.
* **Titolo-giorni dell'elenco senza candele** (la parte resta in contanti): 0 su 21820.
* **I costi pagati** (con i costi): commissioni 59,685 dollari, scarto e slittamento 40,200, su 231,799,323 dollari scambiati (**4.31 punti base per lato** in media); il conto finisce 93,931 dollari sotto quello senza costi.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 97.9%; guadagno totale con i costi -100.0% contro -100.0% con i contanti a zero.
* **Il 2020**: la strategia -73.0% (Sharpe oltre i contanti -21.32, perdita massima -72.9%), lo SPY +18.5% (0.68).
* **Il 2022**: la strategia -2.5% (Sharpe oltre i contanti -0.79, perdita massima -7.8%), lo SPY -18.2% (-0.79).

## Esito

* **P068_indici_A** (i fondi dei quattro indici, variante A (all'incrocio)): da sola bocciata; miscela non entra.
* **P068_indici_B** (i fondi dei quattro indici, variante B (al primo ritorno dopo l'incrocio)): da sola bocciata; miscela non entra.
* **P068_azioni_A** (le 10 azioni più scambiate di allora, variante A (all'incrocio)): da sola bocciata; miscela non entra.
* **P068_azioni_B** (le 10 azioni più scambiate di allora, variante B (al primo ritorno dopo l'incrocio)): da sola bocciata; miscela non entra.

Nessuna delle quattro serie passa un esame.

Nel conto: 8 prove (2 gruppi × 2 varianti, ciascuna da sola e per la miscela).
