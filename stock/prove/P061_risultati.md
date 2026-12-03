# Prova 61 — risultati

Calcolato da `python -m stock.prove.p061` il 2026-12-03 11:02 UTC con le regole di `P061_indicatori_dei_trader.md` (committate prima). Lo SPY di Yahoo (barre al giorno e chiusura rettificata), le 10 azioni di allora con i prezzi di Alpaca, DTB3 di FRED dal 1954-01-04 al 2026-12-01 (i contanti del conto al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 134 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 12 della prova).

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **I giorni di borsa**: per lo SPY quelli delle barre al giorno di Yahoo (dal 29 gennaio 1993); per le 10 azioni l'unione dei giorni delle barre di Alpaca dei titoli (il simulatore delle prove 31-60). Le regole si calcolano sui giorni di ogni titolo, con le chiusure rettificate (Yahoo per lo SPY; per le azioni le chiusure di Alpaca rettificate con dividendi e frazionamenti, `p003.prepara_titolo`).
* **S**: «le 50 sedute prima» sono le 50 chiusure prima del giorno, senza quella del giorno; «supera» è strettamente sopra il massimo, «scende sotto» strettamente sotto il minimo. Prima della prima rottura si è fuori; con meno di 51 chiusure fuori.
* **M**: la media semplice delle ultime 200 chiusure compresa quella del giorno (somma di ogni finestra fatta da capo, non a scorrimento); uguale alla media è fuori; con meno di 200 chiusure fuori.
* **L'RSI di Wilder a 2 sedute**: le variazioni da chiusura a chiusura divise in guadagni e perdite; le medie di Wilder con α = 1/2 (media nuova = (media di ieri + variazione di oggi) / 2). **Il valore iniziale**: alla terza chiusura (le prime due variazioni) le due medie sono la media semplice delle prime 2 variazioni, come nel libro di Wilder (1978); il peso del valore iniziale si dimezza a ogni seduta e la regola R chiede 200 sedute, quindi non conta. RSI = 100 − 100 / (1 + guadagni / perdite); con la media delle perdite a zero l'RSI è 100 (50 se anche i guadagni sono a zero).
* **R**: da fuori si guarda solo l'entrata (RSI sotto 10 e chiusura sopra la media di 200), da dentro solo l'uscita (chiusura sopra la media semplice delle ultime 5 chiusure, compresa quella del giorno, come la media di 200); un giorno con le due cose da fuori entra. L'uscita non guarda la media di 200. Con meno di 200 chiusure fuori.
* **L'esecuzione**: la decisione con la chiusura del giorno, l'ordine a mercato all'apertura del giorno di borsa dopo, con il simulatore delle prove 31-60 (prima le vendite, poi gli acquisti; i dividendi al giorno di stacco); i rendimenti di ogni giorno sono dal valore del conto alla chiusura. Per lo SPY si usa il simulatore con le barre di Yahoo (apertura e chiusura come scambiate e i dividendi), non il conto semplice della prova 54 (che scambiava alla chiusura).
* **Lo SPY al 98%**: all'entrata si comprano le azioni intere per il 98% del valore del conto alla chiusura della decisione (diviso la chiusura); poi si tiene senza riportare la quota al 98% ogni giorno, come il posto delle azioni («non ogni giorno»).
* **L'inizio e la fine dei campioni dello SPY**: il conto parte prima (dal 1° giugno 2015 per il 2016-2024, dal primo giorno di Yahoo per il 1994-2015) e si taglia al primo giorno del campione, come la prova 54: il primo giorno la posizione è già quella della regola, senza il costo d'entrata; l'ultimo giorno nessuna vendita forzata. Le regole si calcolano su tutta la storia dal 1993.
* **Le 10 azioni**: alla chiusura di ogni giorno un titolo è voluto se è nell'elenco del mese del giorno di borsa dopo e la sua regola è dentro a quella chiusura; si vende chi non è voluto (l'ultimo giorno del mese anche chi esce dall'elenco, qualunque sia la regola), si compra chi è voluto e non è in mano. Lo stato della regola si calcola su tutta la storia di Alpaca del titolo (chiesta dal 2010: Alpaca dà la sua prima data), anche da prima che entri nell'elenco. Un titolo senza la barra del giorno non cambia per la regola quel giorno (chi esce dall'elenco si vende lo stesso: il simulatore riprova alla prima barra; un titolo in mano che resta 5 giorni di borsa senza barra si chiude all'ultima chiusura, come nelle prove 31-60). Il conto è in contanti alla chiusura dell'ultimo giorno di borsa di aprile 2016; i primi ordini all'apertura del primo giorno di maggio.
* **Il posto da un decimo**: a ogni entrata le azioni intere per un decimo del 98% del valore del conto alla chiusura della decisione (diviso la chiusura del titolo); poi il titolo si tiene senza riportarlo a un decimo. **Niente leva — AMBIGUITÀ DA CHIUDERE NELLE REGOLE**: se i contanti (quelli del conto più le vendite dello stesso giorno, alla chiusura) non bastano per un decimo, perché i titoli tenuti sono saliti, si comprano le azioni intere che bastano (al prezzo della chiusura più l'1% per l'apertura e i costi), nell'ordine dell'elenco del mese; le entrate ridotte e quelle senza azioni si contano sotto. Un titolo voluto e non comprato si riprova ogni giorno; uno comprato ridotto non si completa.
* **I costi**: lo SPY come la prova 58 (metà dello scarto misurato, 0,185 punti base; slittamento di mezzo punto base; commissioni di Interactive Brokers «fisso», che la prova 58 pagava anche sullo SPY); le azioni come le prove 31-60 (`p011.costi_per`: metà dello scarto misurato di ogni titolo, mezzo punto base di slittamento, Interactive Brokers «fisso»). I costi doppi raddoppiano tutto (`Costi.raddoppiati`).
* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-60): ogni giorno la parte del conto in contanti alla chiusura prima (dal simulatore) per il DTB3 del giorno prima /360 per i giorni di calendario. Senza FRED il programma si ferma, prima di Yahoo e di Alpaca; senza lo SPY di Yahoo si ferma prima di Alpaca.
* **Oltre i contanti** (come le prove 59 e 60, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate sono i rendimenti con i costi e con i contanti al tasso, sul periodo che decide.
* **L'asticella e l'ordine delle serie**: le 12 serie della prova (le sei parti e le sei miscele) si calcolano tutte prima dell'esame; ogni asticella usa lo stesso conto, cioè le serie salvate prima del lancio (senza le `P061_` di un lancio di prima) più tutte e 12 le serie della prova, compresa la candidata, come le prove 59 e 60 contavano la parte e la sua miscela. Così l'ordine in cui si salvano non cambia nessuna asticella. Il 1994-2015 dello SPY usa lo stesso conto.
* **Tenere lo SPY** è la chiusura rettificata di Yahoo sui giorni della serie (ogni rendimento sullo stesso intervallo di quello della strategia), anche per le 10 azioni (i giorni di Alpaca); un giorno senza il prezzo di Yahoo esce dal confronto.
* **Le stesse 10 tenute sempre** (da leggere): lo stesso simulatore e gli stessi cambi d'elenco con la regola sempre dentro (ogni titolo che entra ha un decimo, chi esce si vende, nessun riporto a un decimo), con i costi e con i contanti al tasso.
* **I trimestri**: quelli delle finestre di `METODO.md` dal 2016 (dal 1994 per il 1994-2015) che cominciano dal primo giorno della serie in poi (`p054.trimestri`, come le prove 59 e 60). **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza; accanto il valore con tutti i gruppi.
* **Le letture**: «la parte dei giorni dentro» è la parte dei giorni con la regola dentro alla chiusura prima (per le 10 azioni la parte dei posti: titoli dell'elenco dentro diviso 10), accanto l'esposizione media (uno meno la parte in contanti alla chiusura prima); «le entrate l'anno» sono gli acquisti eseguiti nel periodo diviso gli anni (giorni / 252); i costi pagati sono le commissioni e lo scarto con lo slittamento del simulatore nel periodo (in dollari, con il capitale di 100'000 all'inizio del conto) e la differenza all'anno fra il rendimento medio senza costi e con i costi; marzo 2020 e il 2022 sono il mese e l'anno di calendario.

## I dati

* **Lo SPY**: 8038 giorni di Yahoo dal 1993-01-29 al 2024-12-31; le regole dal primo giorno, i due conti dal 2015-06-01 e dal primo giorno di Yahoo.
* **Le 10 azioni**: 33 titoli in 104 mesi (dal 2016-05 al 2024-12); senza prezzi 0. La storia di Alpaca parte dal 2016-01-04 per 31 titoli; più tardi: MRNA 2018-12-07, PLTR 2020-09-30. Il conto parte in contanti alla chiusura del 2016-04-29, i primi ordini il 2016-05-02.
* **Titolo-mesi dell'elenco senza la storia che serve** al primo giorno del mese (fuori per la regola): S 0 su 1040; M 60 su 1040; R 60 su 1040.
* **Le stesse 10 tenute sempre** (un decimo a ogni entrata nell'elenco, con i costi e i contanti al tasso): guadagno +978.7%, Sharpe oltre i contanti 0.99 (grezzo 1.06), volatilità 30.1%, perdita massima -50.5%; marzo 2020 -6.5%, il 2022 -45.9%; entrate ridotte per i contanti 40.

## In breve

| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / campionamenti | Miscela |
|---|---|---|---|---|---|---|---|---|
| P061_S_SPY | 0.72 | 0.73 | 0.17 | 0.72 | 66% | **bocciata** | 0.77 / 2.16 / 69% | **bocciata** |
| P061_S_dieci | 0.90 | 0.74 | 0.33 | 0.89 | 66% | **bocciata** | 0.81 / 2.64 / 75% | **bocciata** |
| P061_M_SPY | 0.78 | 0.73 | 0.21 | 0.77 | 75% | **bocciata** | 0.82 / 2.33 / 58% | **bocciata** |
| P061_M_dieci | 0.99 | 0.74 | 0.43 | 0.98 | 72% | **bocciata** | 0.82 / 2.92 / 90% | **bocciata** |
| P061_R_SPY | 0.53 | 0.73 | 0.06 | 0.51 | 59% | **bocciata** | 0.45 / 1.59 / 57% | **bocciata** |
| P061_R_dieci | 0.86 | 0.74 | 0.30 | 0.80 | 81% | **bocciata** | 0.54 / 2.53 / 93% | **bocciata** |
| P061_S_SPY (1994-2015, si legge) | 0.37 | 0.41 | 0.00 | 0.36 | 50% | **bocciata** | — | — |
| P061_M_SPY (1994-2015, si legge) | 0.46 | 0.41 | 0.00 | 0.45 | 55% | **bocciata** | — | — |
| P061_R_SPY (1994-2015, si legge) | 0.74 | 0.41 | 0.07 | 0.72 | 60% | **bocciata** | — | — |

## L'esame da sola e quello della miscela (2016-2024; le 10 azioni da maggio 2016)

### P061_S_SPY

| S — supporti e resistenze (50 sedute), lo SPY, 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +128.9% / +128.6% / +128.1% | +235.3% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.72** (senza costi 0.72) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.17 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.16) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.72 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 21 su 32 (66%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.90 / 0.91 / 0.90; 0.86 | 0.84 |
| Volatilità annua | 10.8% | 17.8% |
| Perdita massima dal picco | -20.9% | -33.7% |
| La parte dei giorni dentro; l'esposizione media | 74.6%; 72.6% | 100% |
| Entrate l'anno (acquisti eseguiti) | 1.3 (12 in 9.0 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 47 $; 210 $; 0.02% | — |
| Anno per anno | 2016: -1.4% 2017: +21.0% 2018: +0.7% 2019: +11.7% 2020: +24.0% 2021: +22.1% 2022: -19.3% 2023: +22.0% 2024: +14.3% | 2016: +12.0% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| Marzo 2020; il 2022 | +0.0%; -19.3% | -12.5%; -18.2% |
| Ordini rifiutati (l'apertura troppo sopra la chiusura) | 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): +2.84% l'anno, t 0.98; beta 0.38.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.72 contro 0.73, differenza -0.01, correlazione 0.62, z -0.04 (p a una coda 0.518).
* **Senza il mese migliore** (2020-11, +10.6%): Sharpe 0.62 contro 0.72, t 1.86 contro 2.16; lo SPY senza lo stesso mese 0.67 (con 0.73).

**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31, 2054; tutto oltre i contanti): Sharpe della parte 0.82, con i costi doppi 0.82; correlazione con la miscela **0.77** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.90** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.16, senza marzo 2020 2.16** (soglia 1,3 tutti e due); **miscela nuova più alta nel 69% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P061_S_dieci

| S — supporti e resistenze (50 sedute), le 10 azioni, 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2182 (2016-05-02 → 2024-12-31) | 2182 |
| Guadagno totale senza costi / con i costi / costi doppi | +336.4% / +332.5% / +331.3% | +229.6% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.90** (senza costi 0.90) | 0.74 |
| **2.** Sharpe corretto (soglia 0.80) | 0.33 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.64) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.89 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 21 su 32 (66%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 1.01 / 1.01 / 1.00; 0.97 | 0.86 |
| Volatilità annua | 18.5% | 17.9% |
| Perdita massima dal picco | -28.9% | -33.7% |
| La parte dei posti dentro; l'esposizione media | 65.1%; 69.0% | 100% |
| Entrate l'anno (acquisti eseguiti) | 18.5 (160 in 8.7 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 364 $; 1,185 $; 0.10% | — |
| Anno per anno | 2016: +10.6% 2017: +27.4% 2018: +8.3% 2019: +14.8% 2020: +22.4% 2021: +26.7% 2022: -24.3% 2023: +61.4% 2024: +30.4% | 2016: +10.1% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| Marzo 2020; il 2022 | -4.1%; -24.3% | -12.5%; -18.2% |
| Entrate ridotte per i contanti; voluti e non comprati (giorni); ordini rifiutati; senza barra; uscite rimandate; liquidati | 11; 0; 2; 0; 0; 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2182 giorni, Newey-West con 7 ritardi): +8.05% l'anno, t 1.66; beta 0.64.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2182 giorni): 0.90 contro 0.74, differenza +0.15, correlazione 0.62, z 0.51 (p a una coda 0.305).
* **Senza il mese migliore** (2023-05, +14.9%): Sharpe 0.82 contro 0.90, t 2.40 contro 2.64; lo SPY senza lo stesso mese 0.75 (con 0.74).
* **Contro le stesse 10 tenute sempre** (oltre i contanti, 2182 giorni): Sharpe 0.90 contro 0.99, differenza -0.10, correlazione 0.78, z -0.44 (p a una coda 0.669).

**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31, 2054; tutto oltre i contanti): Sharpe della parte 0.89, con i costi doppi 0.89; correlazione con la miscela **0.81** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.92** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.64, senza marzo 2020 2.74** (soglia 1,3 tutti e due); **miscela nuova più alta nel 75% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P061_M_SPY

| M — la media di 200 sedute, lo SPY, 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +155.6% / +154.6% / +153.5% | +235.3% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.78** (senza costi 0.78) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.21 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.33) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.77 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 24 su 32 (75%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.95 / 0.95 / 0.94; 0.92 | 0.84 |
| Volatilità annua | 11.7% | 17.8% |
| Perdita massima dal picco | -18.8% | -33.7% |
| La parte dei giorni dentro; l'esposizione media | 82.5%; 80.6% | 100% |
| Entrate l'anno (acquisti eseguiti) | 2.7 (24 in 9.0 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 95 $; 441 $; 0.04% | — |
| Anno per anno | 2016: +9.2% 2017: +21.1% 2018: -2.4% 2019: +14.7% 2020: +7.0% 2021: +28.0% 2022: -11.0% 2023: +13.3% 2024: +24.5% | 2016: +12.0% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| Marzo 2020; il 2022 | -4.7%; -11.0% | -12.5%; -18.2% |
| Ordini rifiutati (l'apertura troppo sopra la chiusura) | 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): +3.40% l'anno, t 1.10; beta 0.44.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.78 contro 0.73, differenza +0.04, correlazione 0.66, z 0.16 (p a una coda 0.436).
* **Senza il mese migliore** (2020-11, +10.7%): Sharpe 0.69 contro 0.78, t 2.06 contro 2.33; lo SPY senza lo stesso mese 0.67 (con 0.73).

**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31, 2054; tutto oltre i contanti): Sharpe della parte 0.81, con i costi doppi 0.80; correlazione con la miscela **0.82** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.89** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.33, senza marzo 2020 2.49** (soglia 1,3 tutti e due); **miscela nuova più alta nel 58% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P061_M_dieci

| M — la media di 200 sedute, le 10 azioni, 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2182 (2016-05-02 → 2024-12-31) | 2182 |
| Guadagno totale senza costi / con i costi / costi doppi | +549.0% / +538.4% / +530.2% | +229.6% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.99** (senza costi 1.00) | 0.74 |
| **2.** Sharpe corretto (soglia 0.80) | 0.43 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.92) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.98 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 23 su 32 (72%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 1.09 / 1.09 / 1.08; 1.07 | 0.86 |
| Volatilità annua | 22.0% | 17.9% |
| Perdita massima dal picco | -28.7% | -33.7% |
| La parte dei posti dentro; l'esposizione media | 71.1%; 75.1% | 100% |
| Entrate l'anno (acquisti eseguiti) | 36.1 (313 in 8.7 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 715 $; 2,210 $; 0.19% | — |
| Anno per anno | 2016: +2.9% 2017: +37.0% 2018: +3.9% 2019: +16.2% 2020: +49.6% 2021: +20.2% 2022: -21.4% 2023: +60.6% 2024: +65.4% | 2016: +10.1% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| Marzo 2020; il 2022 | -7.4%; -21.4% | -12.5%; -18.2% |
| Entrate ridotte per i contanti; voluti e non comprati (giorni); ordini rifiutati; senza barra; uscite rimandate; liquidati | 67; 0; 7; 0; 0; 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2182 giorni, Newey-West con 7 ritardi): +10.80% l'anno, t 2.09; beta 0.82.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2182 giorni): 0.99 contro 0.74, differenza +0.25, correlazione 0.67, z 0.90 (p a una coda 0.185).
* **Senza il mese migliore** (2020-07, +15.4%): Sharpe 0.93 contro 0.99, t 2.72 contro 2.92; lo SPY senza lo stesso mese 0.71 (con 0.74).
* **Contro le stesse 10 tenute sempre** (oltre i contanti, 2182 giorni): Sharpe 0.99 contro 0.99, differenza -0.00, correlazione 0.84, z -0.02 (p a una coda 0.507).

**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31, 2054; tutto oltre i contanti): Sharpe della parte 1.03, con i costi doppi 1.02; correlazione con la miscela **0.82** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.98** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.92, senza marzo 2020 3.15** (soglia 1,3 tutti e due); **miscela nuova più alta nel 90% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P061_R_SPY

| R — l'RSI a 2 sedute (Connors), lo SPY, 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +59.6% / +57.7% / +55.8% | +235.3% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.53** (senza costi 0.55) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.06 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 1.59) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.51 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 19 su 32 (59%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.85 / 0.88 / 0.83; 0.57 | 0.84 |
| Volatilità annua | 6.2% | 17.8% |
| Perdita massima dal picco | -8.5% | -33.7% |
| La parte dei giorni dentro; l'esposizione media | 11.0%; 10.8% | 100% |
| Entrate l'anno (acquisti eseguiti) | 8.1 (73 in 9.0 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 234 $; 1,108 $; 0.14% | — |
| Anno per anno | 2016: +3.4% 2017: +4.9% 2018: -4.7% 2019: +4.6% 2020: +10.5% 2021: +10.2% 2022: -0.9% 2023: +3.9% 2024: +16.4% | 2016: +12.0% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| Marzo 2020; il 2022 | +4.4%; -0.9% | -12.5%; -18.2% |
| Ordini rifiutati (l'apertura troppo sopra la chiusura) | 1 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): +1.70% l'anno, t 0.94; beta 0.12.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.53 contro 0.73, differenza -0.20, correlazione 0.35, z -0.53 (p a una coda 0.702).
* **Senza il mese migliore** (2020-06, +5.2%): Sharpe 0.45 contro 0.53, t 1.34 contro 1.59; lo SPY senza lo stesso mese 0.73 (con 0.73).

**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31, 2054; tutto oltre i contanti): Sharpe della parte 0.51, con i costi doppi 0.49; correlazione con la miscela **0.45** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.88** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 1.59, senza marzo 2020 1.39** (soglia 1,3 tutti e due); **miscela nuova più alta nel 57% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P061_R_dieci

| R — l'RSI a 2 sedute (Connors), le 10 azioni, 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2182 (2016-05-02 → 2024-12-31) | 2182 |
| Guadagno totale senza costi / con i costi / costi doppi | +108.8% / +101.7% / +94.3% | +229.6% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.86** (senza costi 0.91) | 0.74 |
| **2.** Sharpe corretto (soglia 0.80) | 0.30 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.53) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.80 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 26 su 32 (81%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 1.14 / 1.19 / 1.08; 0.89 | 0.86 |
| Volatilità annua | 7.3% | 17.9% |
| Perdita massima dal picco | -8.0% | -33.7% |
| La parte dei posti dentro; l'esposizione media | 11.7%; 11.1% | 100% |
| Entrate l'anno (acquisti eseguiti) | 78.3 (678 in 8.7 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 1,453 $; 3,225 $; 0.40% | — |
| Anno per anno | 2016: +1.3% 2017: +12.4% 2018: +5.0% 2019: +4.4% 2020: +6.0% 2021: +11.5% 2022: +1.9% 2023: +12.5% 2024: +19.4% | 2016: +10.1% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| Marzo 2020; il 2022 | -0.9%; +1.9% | -12.5%; -18.2% |
| Entrate ridotte per i contanti; voluti e non comprati (giorni); ordini rifiutati; senza barra; uscite rimandate; liquidati | 0; 0; 0; 0; 0; 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2182 giorni, Newey-West con 7 ritardi): +3.65% l'anno, t 1.93; beta 0.20.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2182 giorni): 0.86 contro 0.74, differenza +0.12, correlazione 0.49, z 0.33 (p a una coda 0.369).
* **Senza il mese migliore** (2024-02, +4.8%): Sharpe 0.80 contro 0.86, t 2.34 contro 2.53; lo SPY senza lo stesso mese 0.72 (con 0.74).
* **Contro le stesse 10 tenute sempre** (oltre i contanti, 2182 giorni): Sharpe 0.86 contro 0.99, differenza -0.13, correlazione 0.52, z -0.40 (p a una coda 0.657).

**Per entrare nella miscela** (giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31, 2054; tutto oltre i contanti): Sharpe della parte 0.88, con i costi doppi 0.82; correlazione con la miscela **0.54** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.95** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.53, senza marzo 2020 2.87** (soglia 1,3 tutti e due); **miscela nuova più alta nel 93% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Lo SPY nel 1994-2015 con lo stesso esame (da leggere: sono gli anni degli studi)

### P061_S_SPY, 1994-2015

| S — supporti e resistenze (50 sedute), lo SPY, 1994-2015 (gli anni degli studi: si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 5540 (1994-01-03 → 2015-12-31) | 5540 |
| Guadagno totale senza costi / con i costi / costi doppi | +292.0% / +289.2% / +286.3% | +555.7% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.37** (senza costi 0.37) | 0.41 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 1.72) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.36 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 42 su 84 (50%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.59 / 0.60 / 0.59; 0.52 | 0.54 |
| Volatilità annua | 11.5% | 19.2% |
| Perdita massima dal picco | -27.2% | -55.2% |
| La parte dei giorni dentro; l'esposizione media | 67.3%; 65.7% | 100% |
| Entrate l'anno (acquisti eseguiti) | 1.5 (33 in 22.0 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 554 $; 916 $; 0.03% | — |
| Anno per anno | 1994: -1.2% 1995: +34.2% 1996: +13.5% 1997: +6.0% 1998: +19.6% 1999: +14.7% 2000: -8.4% 2001: -3.2% 2002: -13.8% 2003: +21.6% 2004: +2.2% 2005: -2.3% 2006: +14.8% 2007: -3.7% 2008: -2.8% 2009: +29.8% 2010: +1.3% 2011: +1.1% 2012: +9.7% 2013: +28.2% 2014: +0.2% 2015: -4.9% | 1994: +0.4% 1995: +38.0% 1996: +22.5% 1997: +33.5% 1998: +28.7% 1999: +20.4% 2000: -9.7% 2001: -11.8% 2002: -21.6% 2003: +28.2% 2004: +10.7% 2005: +4.8% 2006: +15.8% 2007: +5.1% 2008: -36.8% 2009: +26.4% 2010: +15.1% 2011: +1.9% 2012: +16.0% 2013: +32.3% 2014: +13.5% 2015: +1.2% |
| Ordini rifiutati (l'apertura troppo sopra la chiusura) | 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 5540 giorni, Newey-West con 9 ritardi): +1.39% l'anno, t 0.77; beta 0.37.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 5540 giorni): 0.37 contro 0.41, differenza -0.04, correlazione 0.61, z -0.20 (p a una coda 0.581).
* **Senza il mese migliore** (2010-09, +8.7%): Sharpe 0.34 contro 0.37, t 1.57 contro 1.72; lo SPY senza lo stesso mese 0.39 (con 0.41).

### P061_M_SPY, 1994-2015

| M — la media di 200 sedute, lo SPY, 1994-2015 (gli anni degli studi: si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 5540 (1994-01-03 → 2015-12-31) | 5540 |
| Guadagno totale senza costi / con i costi / costi doppi | +415.9% / +406.7% / +397.8% | +555.7% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.46** (senza costi 0.47) | 0.41 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.15) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.45 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 46 su 84 (55%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.68 / 0.68 / 0.67; 0.62 | 0.54 |
| Volatilità annua | 12.0% | 19.2% |
| Perdita massima dal picco | -23.6% | -55.2% |
| La parte dei giorni dentro; l'esposizione media | 74.3%; 72.4% | 100% |
| Entrate l'anno (acquisti eseguiti) | 3.6 (79 in 22.0 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 1,653 $; 2,694 $; 0.08% | — |
| Anno per anno | 1994: -4.5% 1995: +37.0% 1996: +16.9% 1997: +32.6% 1998: +19.3% 1999: +11.6% 2000: -13.1% 2001: +3.5% 2002: -4.4% 2003: +23.0% 2004: +5.2% 2005: -0.9% 2006: +11.5% 2007: -4.7% 2008: -2.5% 2009: +20.6% 2010: -5.7% 2011: -6.1% 2012: +13.3% 2013: +31.1% 2014: +11.3% 2015: -7.0% | 1994: +0.4% 1995: +38.0% 1996: +22.5% 1997: +33.5% 1998: +28.7% 1999: +20.4% 2000: -9.7% 2001: -11.8% 2002: -21.6% 2003: +28.2% 2004: +10.7% 2005: +4.8% 2006: +15.8% 2007: +5.1% 2008: -36.8% 2009: +26.4% 2010: +15.1% 2011: +1.9% 2012: +16.0% 2013: +32.3% 2014: +13.5% 2015: +1.2% |
| Ordini rifiutati (l'apertura troppo sopra la chiusura) | 1 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 5540 giorni, Newey-West con 9 ritardi): +2.39% l'anno, t 1.31; beta 0.40.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 5540 giorni): 0.46 contro 0.41, differenza +0.05, correlazione 0.64, z 0.29 (p a una coda 0.385).
* **Senza il mese migliore** (2000-03, +9.0%): Sharpe 0.43 contro 0.46, t 2.01 contro 2.15; lo SPY senza lo stesso mese 0.39 (con 0.41).

### P061_R_SPY, 1994-2015

| R — l'RSI a 2 sedute (Connors), lo SPY, 1994-2015 (gli anni degli studi: si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 5540 (1994-01-03 → 2015-12-31) | 5540 |
| Guadagno totale senza costi / con i costi / costi doppi | +417.9% / +398.1% / +379.2% | +555.7% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.74** (senza costi 0.77) | 0.41 |
| **2.** Sharpe corretto (soglia 0.80) | 0.07 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.05; gruppi 43, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 3.49) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.72 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 50 su 84 (60%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 1.14 / 1.16 / 1.11; 0.79 | 0.54 |
| Volatilità annua | 6.6% | 19.2% |
| Perdita massima dal picco | -14.6% | -55.2% |
| La parte dei giorni dentro; l'esposizione media | 10.6%; 10.4% | 100% |
| Entrate l'anno (acquisti eseguiti) | 7.8 (172 in 22.0 anni) | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 2,869 $; 4,691 $; 0.18% | — |
| Anno per anno | 1994: +3.7% 1995: +12.9% 1996: +8.1% 1997: +35.5% 1998: +18.9% 1999: +16.5% 2000: +14.1% 2001: +3.5% 2002: +1.6% 2003: +7.2% 2004: +3.0% 2005: +2.0% 2006: +11.0% 2007: +1.3% 2008: +1.4% 2009: +10.4% 2010: +2.0% 2011: -6.8% 2012: +14.0% 2013: +6.8% 2014: +1.8% 2015: +4.6% | 1994: +0.4% 1995: +38.0% 1996: +22.5% 1997: +33.5% 1998: +28.7% 1999: +20.4% 2000: -9.7% 2001: -11.8% 2002: -21.6% 2003: +28.2% 2004: +10.7% 2005: +4.8% 2006: +15.8% 2007: +5.1% 2008: -36.8% 2009: +26.4% 2010: +15.1% 2011: +1.9% 2012: +16.0% 2013: +32.3% 2014: +13.5% 2015: +1.2% |
| Ordini rifiutati (l'apertura troppo sopra la chiusura) | 0 | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 5540 giorni, Newey-West con 9 ritardi): +4.00% l'anno, t 3.41; beta 0.12.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 5540 giorni): 0.74 contro 0.41, differenza +0.34, correlazione 0.34, z 1.38 (p a una coda 0.084).
* **Senza il mese migliore** (1997-10, +11.1%): Sharpe 0.70 contro 0.74, t 3.30 contro 3.49; lo SPY senza lo stesso mese 0.42 (con 0.41).

## Esito

* **P061_S_SPY**: da sola bocciata; miscela non entra.
* **P061_S_dieci**: da sola bocciata; miscela non entra.
* **P061_M_SPY**: da sola bocciata; miscela non entra.
* **P061_M_dieci**: da sola bocciata; miscela non entra.
* **P061_R_SPY**: da sola bocciata; miscela non entra.
* **P061_R_dieci**: da sola bocciata; miscela non entra.

Nessuna delle sei serie passa un esame: la famiglia «indicatori sul prezzo» non apre il periodo chiuso.

Nel conto: 12 prove (3 regole × 2 insiemi, ciascuna da sola e per la miscela).
