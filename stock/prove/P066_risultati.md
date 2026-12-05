# Prova 66 — risultati

Calcolato da `python -m stock.prove.p066` il 2026-12-05 13:41 UTC con le regole di `P066_obbligazioni_a_fine_mese.md` (committate prima). IEF, TLT e SPY di Yahoo (chiusure rettificate), DTB3 di FRED dal 1954-01-04 al 2026-12-03 (i contanti al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 144 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 2 della prova).

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **I dati**: le chiusure di Yahoo di IEF, TLT e SPY dal 1° luglio 2002 al 31 dicembre 2024 (`p063.fondo_yahoo`, che chiede dal giugno 2000: i giorni prima del luglio 2002 si tagliano appena letti; niente del periodo chiuso). I rendimenti sono quelli della chiusura rettificata per dividendi e frazionamenti; la chiusura come scambiata serve solo a contare le azioni delle commissioni. Le cedole mensili stanno nella rettificata: il conto le riceve solo se tiene il fondo il giorno dello stacco.
* **Il calendario** sono i giorni con la chiusura di IEF (tutte e due, rettificata e come scambiata); le righe senza prezzo che arrivano al programma escono e si contano (`yahoo.prezzi` ne toglie già alcune prima: per questo il calendario di IEF si confronta con quello dello SPY, e un giorno di borsa dello SPY che manca a IEF negli ultimi 4 giorni di borsa di un mese ferma il programma, perché sposterebbe T o T−3; gli altri si contano nei risultati). Un buco di più di 10 giorni di calendario nei giorni di IEF o di TLT, una chiusura d'ingresso che manca, un fondo che non copre dal luglio 2002 (entro il 31 luglio) al 31 dicembre 2024 (l'ultimo giorno deve essere quello), un prezzo non positivo o un giorno doppio fermano il programma, come FRED che non risponde: l'esame non si fa con dati monchi. Lo SPY si prende sugli stessi giorni (`p059.sui_giorni`): un giorno senza il suo rendimento esce dal confronto.
* **T e T−3, e nessuno sguardo nel futuro**: T è l'ultimo giorno del mese nel calendario (`p063.ultimi_del_mese`: l'ultimo giorno dei dati conta solo se nel suo mese non restano giorni feriali); T−3 è il quarto giorno contando all'indietro da T, T compreso, nello stesso calendario. La decisione di comprare alla chiusura di T−3 usa **solo il calendario, mai un prezzo**: nella realtà l'ultimo giorno di borsa del mese è noto in anticipo dal calendario della borsa (le feste sono fissate prima). Solo una chiusura imprevista negli ultimi quattro giorni di un mese sposta T−3 rispetto a quello che allora si sapeva: l'uragano Sandy (29 e 30 ottobre 2012, dentro l'agosto 2002-2015 che si legge e basta): se i dati non hanno quei due giorni, il programma compra alla chiusura del 24 ottobre invece che del 26. Nel 2016-2024 l'unica chiusura imprevista (il 5 dicembre 2018, il lutto per Bush) cade a inizio mese. I giorni a orario ridotto (chiusura alle 13) sono giorni di borsa come gli altri.
* **Il primo mese pieno** è agosto 2002, come scritto: la chiusura dell'ultimo giorno di borsa di luglio 2002 è l'inizio del conto del campione da leggere. Se non è nel luglio 2002 il programma si ferma, invece di spostare il campione.
* **L'inizio dei campioni**: ogni campione ha un conto suo, di 100'000 dollari in contanti alla chiusura dell'ultimo giorno di borsa prima del primo giorno (deve essere nel mese prima: il 31 luglio 2002; il 31 dicembre 2015); i rendimenti contano dal primo giorno. Si comprano solo le finestre intere dentro il campione (T−3 e T tutti e due dentro): il primo acquisto è a T−3 di agosto 2002 e di gennaio 2016, l'ultima vendita è il 31 dicembre 2015 e il 31 dicembre 2024.
* **Il conto**: alla chiusura di T−3 la parte in IEF diventa il 98% del valore del conto a quella chiusura, prima dei costi; i costi escono dai contanti, quindi subito dopo la parte è di poco sopra il 98%. Fra T−3 e T la parte segue la rettificata, senza riportarla al 98% ogni giorno; alla chiusura di T si vende tutto. Il rendimento di un giorno è il valore del conto alla chiusura (dopo i costi) diviso quello della chiusura prima: il costo d'acquisto sta nel giorno T−3, quello di vendita nel giorno T.
* **I costi**, all'asta di chiusura, per lato (all'acquisto e alla vendita), sui dollari scambiati: metà dello scarto di 1 punto base (letto come 1 punto base per lato, come la prova 63: la lettura più prudente) e slittamento di 2 punti base; Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni = dollari scambiati diviso la chiusura come scambiata, **arrotondate per eccesso**, con il conto delle prove (100'000 dollari all'inizio di ogni campione, poi quello che vale). Niente prestito: si compra soltanto. I costi doppi raddoppiano tutto (`Costi.raddoppiati`); senza costi: niente scarto, slittamento e commissioni.
* **I contanti al tasso dei buoni del Tesoro**: ogni giorno i contanti alla chiusura prima (tutto il conto fuori dalle finestre, circa il 2% dentro) per il DTB3 del giorno prima /360 per i giorni di calendario (`p054.contanti`), in tutte e tre le versioni. Senza FRED il programma si ferma, prima di Yahoo.
* **Oltre i contanti** (come le prove 59-65, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni (con la miscela e con lo SPY) restano sui rendimenti con i costi. La serie salvata è quella con i costi e i contanti al tasso, sul 2016-2024.
* **L'asticella**: le due serie della prova (la strategia e la miscela nuova) si calcolano prima dell'esame; ogni asticella usa lo stesso conto, cioè le serie salvate prima del lancio (senza le `P066_` di un lancio di prima) più le due della prova, anche per l'agosto 2002-2015. La soglia è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza; accanto il valore con tutti i gruppi.
* **I trimestri**: quelli delle finestre di `METODO.md` dal primo giorno del mese del primo giorno del campione (gennaio 2016; agosto 2002) alla fine del campione, che cominciano dal primo giorno della serie in poi (`p054.trimestri`).
* **IEF nei 3 giorni e negli altri giorni del mese** (da leggere): per ogni mese con la finestra intera nel campione, IEF intero (la rettificata, non il 98% del conto), prima dei costi, dalla chiusura di T−3 a quella di T, meno i contanti degli stessi giorni (composti); gli altri giorni del mese sono dalla chiusura di T del mese prima (per il primo mese, la chiusura d'inizio del conto, che è lo stesso giorno) a quella di T−3, nello stesso modo. Per ciascuno: la media dei mesi, il t (media diviso il suo errore, `p032.t_di`) e la quota dei mesi in guadagno; accanto la media al giorno, perché gli altri giorni sono circa 18 e non 3.
* **I pezzi**: il 2016-2018 contro il 2019-2024 e prima contro dal 14 gennaio 2021: i mesi di IEF secondo il loro T, i giorni della strategia e dello SPY secondo la data (nessuna finestra attraversa un taglio). Il 2022 e l'anno per anno come anni di calendario.
* **TLT con la stessa regola** (da leggere): lo stesso conto, con le stesse finestre (dal calendario di IEF), gli stessi costi e contanti, con TLT al posto di IEF; un giorno di IEF senza la chiusura di TLT prende quella prima (i giorni si contano nei dati). Si legge e basta: niente asticella, non conta nel conto delle prove, non decide. Lo stesso per i due campioni.
* **IEF tenuto sempre** (da leggere): `METODO.md`, sezione 1, chiede di confrontare una strategia anche con chi compra e tiene gli stessi titoli; l'esame scritto nelle regole non lo prevede, quindi si legge e basta: IEF comprato e tenuto in tutti e due i campioni, oltre i contanti, senza costi.
* **Le letture accanto**: le tre di `confronti.righe` contro lo SPY (oltre i contanti), per tutti e due i campioni; la correlazione con lo SPY sui giorni in comune. L'agosto 2002-2015 si legge con lo stesso esame; l'esame della miscela lì non si può fare (la miscela della prova 25 parte nel novembre 2016).

## I dati

* **I fondi di Yahoo**: IEF 2002-07-30 → 2024-12-31 (5645 giorni), TLT 2002-07-30 → 2024-12-31 (5645 giorni), SPY 2002-07-01 → 2024-12-31 (5665 giorni). Righe senza prezzo tolte: IEF 0, TLT 0, SPY 0. Giorni di IEF (il calendario): 5645; giorni di IEF senza TLT (presi con la chiusura prima): 0; giorni di borsa dello SPY che mancano a IEF (nessuno negli ultimi 4 giorni di un mese, altrimenti il programma si ferma): 0.
* **I campioni**: dal 2016-01-04 al 2024-12-31 (il conto parte alla chiusura del 2015-12-31, 108 finestre, la prima 2016-01-26 → 2016-01-29, l'ultima 2024-12-26 → 2024-12-31) e dal 2002-08-01 al 2015-12-31 (dalla chiusura del 2002-07-31, 161 finestre, la prima 2002-08-27 → 2002-08-30). Giorni senza il rendimento dello SPY (fuori dal confronto): 0 e 0.
* **I contanti**: circa 2.00% l'anno nel 2016-2024 e 1.30% dall'agosto 2002 al 2015 (DTB3 di FRED dal 1954-01-04 al 2026-12-03).

## L'esame da sola

| 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31; il conto parte in contanti alla chiusura del 2015-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +50.6% / +39.9% / +30.0% | +235.3% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.77** (senza costi 1.13) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.16 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.09; gruppi 47, di cui 14 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.31) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.41 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 22 su 32 (69%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi | 1.64 / 1.99 / 1.28 | 0.84 |
| Volatilità annua | 2.3% | 17.8% |
| Perdita massima dal picco | -3.0% | -33.7% |
| Correlazione con lo SPY (rendimenti con i costi, giorni in comune) | 0.02 | — |
| Finestre (acquisti a T−3, vendite a T); giorni in IEF | 108, 108; 324 | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 1,170 $; 7,377 $; 0.82% | — |
| Interessi dei contanti (con 100'000 dollari all'inizio) | 19,308 $ | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): +1.74% l'anno, t 2.39; beta 0.00.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.77 contro 0.73, differenza +0.04, correlazione 0.02, z 0.08 (p a una coda 0.466).
* **Senza il mese migliore** (2022-06, +1.6%): Sharpe 0.71 contro 0.77, t 2.11 contro 2.31; lo SPY senza lo stesso mese 0.80 (con 0.73).

| agosto 2002-2015 (gli anni dello studio: si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 3379 (2002-08-01 → 2015-12-31; il conto parte in contanti alla chiusura del 2002-07-31) | 3379 |
| Guadagno totale senza costi / con i costi / costi doppi | +64.0% / +46.7% / +31.2% | +192.1% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.63** (senza costi 0.96) | 0.44 |
| **2.** Sharpe corretto (soglia 0.80) | 0.05 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.09; gruppi 47, di cui 14 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.32) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.30 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 31 su 49 (63%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi | 1.15 / 1.47 / 0.82 | 0.51 |
| Volatilità annua | 2.5% | 19.6% |
| Perdita massima dal picco | -6.1% | -55.2% |
| Correlazione con lo SPY (rendimenti con i costi, giorni in comune) | -0.14 | — |
| Finestre (acquisti a T−3, vendite a T); giorni in IEF | 161, 161; 483 | — |
| I costi pagati (commissioni; scarto e slittamento; in rendimento l'anno) | 2,136 $; 11,993 $; 0.83% | — |
| Interessi dei contanti (con 100'000 dollari all'inizio) | 17,257 $ | — |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 3379 giorni, Newey-West con 8 ritardi): +1.74% l'anno, t 2.63; beta -0.02.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 3379 giorni): 0.63 contro 0.44, differenza +0.19, correlazione -0.14, z 0.47 (p a una coda 0.319).
* **Senza il mese migliore** (2008-11, +2.4%): Sharpe 0.58 contro 0.63, t 2.10 contro 2.32; lo SPY senza lo stesso mese 0.48 (con 0.44).

Gli anni prima del 2016 sono dentro il campione dello studio (1990-2018) e il revisore dell'idea li ha già guardati: si leggono e basta, non confermano e non valgono come secondo periodo chiuso.

## Per entrare nella miscela (2016-2024)

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte 0.71, con i costi doppi 0.36; correlazione con la miscela **0.02** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.92** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.31, senza marzo 2020 2.17** (soglia 1,3 tutti e due); **miscela nuova più alta nel 98% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: entra (prima il revisore)**

Dall'agosto 2002 al 2015 l'esame della miscela non si può fare: la miscela della prova 25 esiste solo dal novembre 2016.

## Da leggere accanto (non cambiano l'esito)

**IEF comprato e tenuto sempre** (`METODO.md`, sezione 1; non era nell'esame scritto: si legge):

* **IEF tenuto sempre, 2016-2024 (decide)**: Sharpe oltre i contanti **-0.18** contro 0.77 della strategia con i costi; guadagno totale +5.0% (la strategia +39.9%), perdita massima -23.9% (la strategia -3.0%); correlazione con la strategia 0.35.
* **IEF tenuto sempre, agosto 2002-2015 (gli anni dello studio: si legge)**: Sharpe oltre i contanti **0.61** contro 0.63 della strategia con i costi; guadagno totale +103.8% (la strategia +46.7%), perdita massima -10.4% (la strategia -6.1%); correlazione con la strategia 0.37.

**IEF (e TLT) nei 3 giorni e negli altri giorni del mese**, prima dei costi, oltre i contanti:

* **IEF, 2016-2024 (decide)** (108 mesi): nei 3 giorni **+0.219% al mese** oltre i contanti (t **3.64**, mesi in guadagno 63%; al giorno +7.32 punti base); negli altri giorni del mese -0.321% al mese (t -1.78, mesi in guadagno 43%; al giorno -1.79 punti base).
* **TLT, 2016-2024 (decide)** (108 mesi): nei 3 giorni **+0.346% al mese** oltre i contanti (t **2.87**, mesi in guadagno 62%; al giorno +11.59 punti base); negli altri giorni del mese -0.516% al mese (t -1.37, mesi in guadagno 46%; al giorno -2.82 punti base).
* **IEF, agosto 2002-2015 (gli anni dello studio: si legge)** (161 mesi): nei 3 giorni **+0.206% al mese** oltre i contanti (t **3.74**, mesi in guadagno 61%; al giorno +6.87 punti base); negli altri giorni del mese +0.146% al mese (t 1.06, mesi in guadagno 52%; al giorno +0.83 punti base).
* **TLT, agosto 2002-2015 (gli anni dello studio: si legge)** (161 mesi): nei 3 giorni **+0.388% al mese** oltre i contanti (t **3.54**, mesi in guadagno 63%; al giorno +12.96 punti base); negli altri giorni del mese +0.141% al mese (t 0.50, mesi in guadagno 56%; al giorno +0.82 punti base).

**I pezzi del 2016-2024** (il 2016-2018 è dentro il campione dello studio, il 2019-2024 è il vero «dopo»; dal 14 gennaio 2021 l'ora dell'indice è le 16:00):

* **2016-2018 (dentro il campione dello studio)**: IEF nei 3 giorni +0.226% al mese (t 2.82, mesi in guadagno 72% di 36; negli altri giorni -0.180%, t -0.81); la strategia +9.1% (Sharpe oltre i contanti 1.09, perdita massima -1.0%), lo SPY +30.1% (0.66).
* **2019-2024 (dopo lo studio)**: IEF nei 3 giorni +0.216% al mese (t 2.66, mesi in guadagno 58% di 72; negli altri giorni -0.391%, t -1.58); la strategia +28.3% (Sharpe oltre i contanti 0.68, perdita massima -3.0%), lo SPY +157.7% (0.77).
* **2016 – 13 gennaio 2021 (prima dell'ora dell'indice alle 16:00)**: IEF nei 3 giorni +0.257% al mese (t 3.85, mesi in guadagno 70% di 60; negli altri giorni +0.022%, t 0.13); la strategia +18.1% (Sharpe oltre i contanti 1.28, perdita massima -1.2%), lo SPY +105.2% (0.79).
* **14 gennaio 2021 – 2024 (dopo)**: IEF nei 3 giorni +0.173% al mese (t 1.61, mesi in guadagno 54% di 48; negli altri giorni -0.749%, t -2.25); la strategia +18.5% (Sharpe oltre i contanti 0.43, perdita massima -2.2%), lo SPY +63.4% (0.65).
* **2022 (il crollo delle obbligazioni)**: IEF nei 3 giorni +0.345% al mese (t 1.13, mesi in guadagno 58% di 12; negli altri giorni -1.828%, t -2.34); la strategia +5.3% (Sharpe oltre i contanti 0.87, perdita massima -2.2%), lo SPY -18.2% (-0.79).

**Anno per anno (2016-2024)**:

| Anno | La strategia (con i costi) | Sharpe oltre i contanti | IEF nei 3 giorni oltre i contanti: media dei mesi (in guadagno) | TLT, stessa regola | Lo SPY |
|---|---|---|---|---|---|
| 2016 | +3.5% | 1.66 | +0.334% (7 su 12) | +5.2% | +12.0% |
| 2017 | +0.9% | 0.00 | +0.070% (9 su 12) | +3.0% | +21.7% |
| 2018 | +4.5% | 1.40 | +0.275% (10 su 12) | +7.5% | -4.6% |
| 2019 | +4.5% | 1.45 | +0.268% (7 su 12) | +9.0% | +31.2% |
| 2020 | +3.6% | 1.67 | +0.337% (9 su 12) | +2.1% | +18.3% |
| 2021 | -0.1% | -0.03 | +0.062% (6 su 12) | +2.9% | +28.7% |
| 2022 | +5.3% | 0.87 | +0.345% (7 su 12) | +3.2% | -18.2% |
| 2023 | +5.1% | -0.03 | +0.062% (5 su 12) | +6.1% | +26.2% |
| 2024 | +7.1% | 0.82 | +0.223% (8 su 12) | +8.8% | +24.9% |

**Il 2022 a parte**:

* **2022 (il crollo delle obbligazioni)**: IEF nei 3 giorni +0.345% al mese (t 1.13, mesi in guadagno 58% di 12; negli altri giorni -1.828%, t -2.34); la strategia +5.3% (Sharpe oltre i contanti 0.87, perdita massima -2.2%), lo SPY -18.2% (-0.79).

**TLT con la stessa regola** (si legge, non decide):

* **TLT con la stessa regola, 2016-2024 (decide)**: Sharpe oltre i contanti con i costi **0.68** (senza costi 0.84, costi doppi 0.51; t 2.03); trimestri in guadagno 19 su 32 (59%); guadagno totale +59.1%, perdita massima -8.1%; correlazione con la strategia su IEF 0.91.
* **TLT con la stessa regola, agosto 2002-2015 (gli anni dello studio: si legge)**: Sharpe oltre i contanti con i costi **0.74** (senza costi 0.91, costi doppi 0.58; t 2.73); trimestri in guadagno 33 su 49 (67%); guadagno totale +93.4%, perdita massima -12.4%; correlazione con la strategia su IEF 0.92.

**Anno per anno (agosto 2002-2015, si legge)**:

| Anno | La strategia (con i costi) | Sharpe oltre i contanti | IEF nei 3 giorni oltre i contanti: media dei mesi (in guadagno) | TLT, stessa regola | Lo SPY |
|---|---|---|---|---|---|
| 2002 | +4.4% | 2.77 | +0.837% (4 su 5) | +5.4% | -2.3% |
| 2003 | +0.6% | -0.14 | +0.036% (6 su 12) | +1.3% | +28.2% |
| 2004 | +0.6% | -0.32 | +0.008% (6 su 12) | +0.6% | +10.7% |
| 2005 | +4.1% | 0.41 | +0.142% (6 su 12) | +7.3% | +4.8% |
| 2006 | +5.1% | 0.15 | +0.089% (7 su 12) | +4.3% | +15.8% |
| 2007 | +7.2% | 1.21 | +0.288% (9 su 12) | +11.0% | +5.1% |
| 2008 | +5.8% | 1.16 | +0.442% (7 su 12) | +8.0% | -36.8% |
| 2009 | -0.6% | -0.24 | +0.010% (8 su 12) | +0.0% | +26.4% |
| 2010 | +5.0% | 1.69 | +0.473% (10 su 12) | +11.6% | +15.1% |
| 2011 | +1.7% | 0.53 | +0.212% (8 su 12) | +5.6% | +1.9% |
| 2012 | +3.3% | 1.45 | +0.339% (7 su 12) | +5.1% | +16.0% |
| 2013 | -0.4% | -0.31 | +0.032% (5 su 12) | +0.8% | +32.3% |
| 2014 | +1.7% | 1.11 | +0.213% (9 su 12) | +5.6% | +13.5% |
| 2015 | +0.8% | 0.31 | +0.132% (7 su 12) | +1.6% | +1.2% |

## Esito

* **Da sola (2016-2024): bocciata.** Dall'agosto 2002 al 2015 con lo stesso esame (da leggere): bocciata.
* **Per entrare nella miscela (2016-2024): entra (prima il revisore).**

Passa un esame: prima il revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la famiglia «obbligazioni del Tesoro a fine mese» è nuova e non l'ha mai usato (regole, sezione «La famiglia e il periodo chiuso»).

Nel conto: 2 prove (la strategia e la miscela).
