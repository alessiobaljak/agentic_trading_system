# Prova 63 — risultati

Calcolato da `python -m stock.prove.p063` il 2026-12-05 03:10 UTC con le regole di `P063_piccole_con_gli_utili.md` (committate prima). L'IJR, l'IWM e lo SPY di Yahoo (chiusure rettificate), DTB3 di FRED dal 1954-01-04 al 2026-12-03 (i contanti al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 138 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 2 della prova).

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **I dati**: le chiusure di Yahoo dell'IJR, dell'IWM e dello SPY dal 1° giugno 2000 al 31 dicembre 2024 (niente del periodo chiuso, niente giorni in avanti: le regole non li nominano). I rendimenti sono quelli della chiusura rettificata per dividendi e frazionamenti (come `p054.spy`); la chiusura come scambiata (Yahoo con i frazionamenti riportati a quelli di allora) serve solo a contare le azioni delle commissioni. I dividendi stanno nella rettificata: il lato comprato riceve quelli dell'IJR, il lato venduto paga quelli dell'IWM.
* **I giorni di borsa** sono quelli in cui l'IJR e l'IWM hanno tutti e due la chiusura; i giorni in un file solo e le righe senza prezzo escono e si contano. Un buco di più di 10 giorni di calendario nel calendario comune, una chiusura d'ingresso che manca, un fondo che non copre dal giugno 2000 al dicembre 2024, un prezzo non positivo o un giorno doppio fermano il programma, come FRED che non risponde: l'esame non si fa con dati monchi. Lo SPY si prende sugli stessi giorni (`p059.sui_giorni`): un giorno senza il suo rendimento esce dal confronto.
* **Il primo mese pieno** è luglio 2000, come scritto: i prezzi partono dal giugno 2000 e la chiusura dell'ultimo giorno di borsa di giugno è l'ingresso. Se la chiusura d'ingresso non è nel giugno 2000 il programma si ferma, invece di spostare il campione.
* **L'inizio dei campioni** (la lettura più prudente): ogni campione ha un conto suo, di 100'000 dollari in contanti, che entra alla chiusura dell'ultimo giorno di borsa prima del primo giorno (il 30 giugno 2000; il 31 dicembre 2015) pagando tutti i costi d'ingresso, tolti dal rendimento del primo giorno del campione. Le prove 54 e 61 tagliavano invece un conto partito prima, senza il costo d'ingresso.
* **L'ultimo giorno del mese** è l'ultimo giorno del calendario comune in quel mese; l'ultimo giorno dei dati conta se nel suo mese non restano giorni feriali (il 31 dicembre 2024). Il ribilanciamento dell'ultimo giorno di ogni campione (il 31 dicembre 2015 e il 31 dicembre 2024) si fa e si paga nel campione anche se serve al mese dopo (la lettura più prudente).
* **Il ribilanciamento**: alla chiusura le due parti tornano al 50% del valore del conto a quella chiusura, prima dei costi; i costi escono dai contanti, quindi subito dopo ogni parte è di poco sopra la metà. Fra due ribilanciamenti le parti seguono i prezzi, senza riportarle a metà ogni giorno. Il valore del conto è contanti più IJR meno IWM; il rendimento di un giorno è il valore alla chiusura (dopo i costi) diviso quello della chiusura prima.
* **I costi**, all'asta di chiusura, per lato su ciascun fondo, sui dollari scambiati: metà dello scarto di 1 punto base (letto come 1 punto base per lato, come l'IWM della prova 62, non mezzo punto: la lettura più prudente) e slittamento di 2 punti base; Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni = dollari scambiati diviso la chiusura come scambiata, **arrotondate per eccesso** (ogni parte scambiata paga almeno il minimo). Il prestito dell'IWM, 0,5% l'anno, sul valore venduto alla chiusura prima, **per giorno di calendario diviso 360** (come i contanti; il simulatore conta le notti di borsa diviso 252: un po' meno). I costi doppi raddoppiano tutto, prestito compreso (`Costi.raddoppiati`); senza costi: niente scarto, slittamento, commissioni e prestito.
* **I contanti al tasso dei buoni del Tesoro**: ogni giorno i contanti alla chiusura prima (compresi i soldi della vendita allo scoperto: dopo un ribilanciamento sono quasi tutto il conto) per il DTB3 del giorno prima /360 per i giorni di calendario (`p054.contanti`), in tutte e tre le versioni. Senza FRED il programma si ferma, prima di Yahoo.
* **Oltre i contanti** (come le prove 59-61, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni (con la miscela e con lo SPY) restano sui rendimenti con i costi. La serie salvata è quella con i costi e i contanti al tasso, sul 2016-2024.
* **L'asticella**: le due serie della prova (la strategia e la miscela nuova) si calcolano prima dell'esame; ogni asticella usa lo stesso conto, cioè le serie salvate prima del lancio (senza le `P063_` di un lancio di prima) più le due della prova, anche per il 2000-2015. La soglia è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza; accanto il valore con tutti i gruppi.
* **I trimestri**: quelli delle finestre di `METODO.md` dal primo giorno del mese del primo giorno del campione (gennaio 2016; luglio 2000) alla fine del campione, che cominciano dal primo giorno della serie in poi (`p054.trimestri`).
* **Le letture accanto**: le tre di `confronti.righe` contro lo SPY (oltre i contanti); la correlazione con lo SPY sui giorni in comune; l'anno per anno; il 2020-2021 e il 2022 come anni di calendario. Il 2000-2015 si legge con lo stesso esame; l'esame della miscela lì non si può fare (la miscela della prova 25 parte nel novembre 2016).

## I dati

* **I fondi di Yahoo**: IJR 2000-06-01 → 2024-12-31 (6185 giorni), IWM 2000-06-01 → 2024-12-31 (6185 giorni), SPY 2000-06-01 → 2024-12-31 (6185 giorni). Righe senza prezzo tolte: IJR 0, IWM 0, SPY 0. Giorni comuni dell'IJR e dell'IWM: 6185; solo nel file IJR: 0; solo nel file IWM: 0.
* **I campioni**: dal 2016-01-04 al 2024-12-31 (ingresso alla chiusura del 2015-12-31, 108 ribilanciamenti) e dal 2000-07-03 al 2015-12-31 (ingresso alla chiusura del 2000-06-30, 186 ribilanciamenti). Giorni senza il rendimento dello SPY (fuori dal confronto): 0 e 0.
* **I contanti**: circa 2.00% l'anno nel 2016-2024 e 1.61% dal luglio 2000 al 2015 (DTB3 di FRED dal 1954-01-04 al 2026-12-03).

## L'esame da sola

| 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31; l'ingresso alla chiusura del 2015-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +24.5% / +21.2% / +18.0% | +235.3% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.07** (senza costi 0.20) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.03; gruppi 45, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 0.22) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -0.06 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 16 su 32 (50%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi | 0.94 / 1.07 / 0.81 | 0.84 |
| Volatilità annua | 2.3% | 17.8% |
| Perdita massima dal picco | -4.9% | -33.7% |
| Correlazione con lo SPY (rendimenti con i costi, giorni in comune) | -0.15 | — |
| Ribilanciamenti; scambiato in media a ognuno (le due parti, sul valore del conto) | 108; 4.73% | — |
| I costi pagati (commissioni; scarto e slittamento; prestito dell'IWM; in rendimento l'anno) | 220 $; 196 $; 2,454 $; 0.30% | — |
| Interessi dei contanti (con 100'000 dollari all'inizio) | 20,054 $ | — |
| Anno per anno | 2016: +2.0% 2017: +0.1% 2018: +3.2% 2019: +0.8% 2020: -3.6% 2021: +4.9% 2022: +4.3% 2023: +4.5% 2024: +3.5% | 2016: +12.0% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): +0.42% l'anno, t 0.58; beta -0.02.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.07 contro 0.73, differenza -0.66, correlazione -0.15, z -1.30 (p a una coda 0.903).
* **Senza il mese migliore** (2016-01, +1.2%): Sharpe 0.02 contro 0.07, t 0.05 contro 0.22; lo SPY senza lo stesso mese 0.77 (con 0.73).

| luglio 2000-2015 (in parte gli anni dello studio: si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 3899 (2000-07-03 → 2015-12-31; l'ingresso alla chiusura del 2000-06-30) | 3899 |
| Guadagno totale senza costi / con i costi / costi doppi | +48.7% / +42.2% / +35.9% | +87.9% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.28** (senza costi 0.40) | 0.22 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.03; gruppi 45, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 1.11) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.16 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 26 su 58 (45%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi | 0.93 / 1.05 / 0.81 | 0.30 |
| Volatilità annua | 2.5% | 20.0% |
| Perdita massima dal picco | -5.1% | -55.2% |
| Correlazione con lo SPY (rendimenti con i costi, giorni in comune) | -0.23 | — |
| Ribilanciamenti; scambiato in media a ognuno (le due parti, sul valore del conto) | 186; 4.57% | — |
| I costi pagati (commissioni; scarto e slittamento; prestito dell'IWM; in rendimento l'anno) | 378 $; 361 $; 5,119 $; 0.29% | — |
| Interessi dei contanti (con 100'000 dollari all'inizio) | 30,353 $ | — |
| Anno per anno | 2000: +8.7% 2001: +5.3% 2002: +4.9% 2003: -2.7% 2004: +2.8% 2005: +4.3% 2006: +3.1% 2007: +4.9% 2008: +2.8% 2009: -1.0% 2010: -0.4% 2011: +2.3% 2012: -0.4% 2013: +0.7% 2014: +0.1% 2015: +0.9% | 2000: -9.2% 2001: -11.8% 2002: -21.6% 2003: +28.2% 2004: +10.7% 2005: +4.8% 2006: +15.8% 2007: +5.1% 2008: -36.8% 2009: +26.4% 2010: +15.1% 2011: +1.9% 2012: +16.0% 2013: +32.3% 2014: +13.5% 2015: +1.2% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 3899 giorni, Newey-West con 9 ritardi): +0.82% l'anno, t 2.03; beta -0.03.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 3899 giorni): 0.28 contro 0.22, differenza +0.06, correlazione -0.22, z 0.15 (p a una coda 0.442).
* **Senza il mese migliore** (2000-10, +2.5%): Sharpe 0.22 contro 0.28, t 0.87 contro 1.11; lo SPY senza lo stesso mese 0.23 (con 0.22).

Gli anni prima del 2016 sono in parte quelli dello studio (fino al 2012): si leggono e basta, non confermano.

## Per entrare nella miscela (2016-2024)

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte 0.04, con i costi doppi -0.08; correlazione con la miscela **-0.26** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.89** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 0.22, senza marzo 2020 0.31** (soglia 1,3 tutti e due); **miscela nuova più alta nel 77% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

Dal luglio 2000 al 2015 l'esame della miscela non si può fare: la miscela della prova 25 esiste solo dal novembre 2016.

## Da leggere accanto (non cambiano l'esito)

* **2020-2021**: la strategia +1.2% (Sharpe oltre i contanti 0.12, perdita massima -4.6%), lo SPY +52.3% (0.95).
* **2022**: la strategia +4.3% (Sharpe oltre i contanti 0.80, perdita massima -2.1%), lo SPY -18.2% (-0.79).

## Esito

* **Da sola (2016-2024): bocciata.** Dal luglio 2000 al 2015 con lo stesso esame (da leggere): bocciata.
* **Per entrare nella miscela (2016-2024): non entra.**

Nessuno dei due esami passa: il periodo chiuso non si apre.

Nel conto: 2 prove (la strategia e la miscela).
