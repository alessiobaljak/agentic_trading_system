# Prova 64 — risultati

Calcolato da `python -m stock.prove.p064` il 2026-12-05 03:10 UTC con le regole di `P064_call_sull_indice.md` (committate prima). SPX e VIX della CBOE, SPY rettificato di Yahoo, DTB3 di FRED dal 1954-01-04 al 2026-12-03 (i contanti: il valore del giorno prima, /360 per giorno di calendario; la formula: il valore del giorno). **I prezzi delle call sono del modello** (Black e Scholes con σ = VIX/100, q = 1.8%), non prezzi veri. Periodo che decide dal 2016-01-04 al 2024-12-31; da leggere dal 1994-01-03 al 2015-12-31. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 140 serie, tutte oltre i contanti.

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **I giorni di borsa** sono quelli con la chiusura dello SPX **e** del VIX della CBOE (`CALENDARIO_COMUNE = True`): un giorno che c'è in un solo file esce (non si inventa una chiusura; il rendimento del giorno dopo copre i due giorni). I giorni tolti sono contati sotto. **Il giorno del cambio** è il primo giorno di questo calendario in ogni mese.
* **Il conto è uno solo**, dal primo giorno di borsa del 1993 (si apre con la prima call) al 31 dicembre 2024; i due campioni sono pezzi dei suoi rendimenti. Il primo giorno di un campione la call è già in mano (comprata il mese prima, fuori dal campione) e il cambio di quel giorno (il 4 gennaio 2016, il 3 gennaio 1994) si paga dentro il campione; l'ultimo giorno nessuna vendita forzata.
* **T** = i giorni di calendario fino alla scadenza diviso 365 (`GIORNI_ANNO`); alla compravendita la call nuova ha T = 91/365. **r** è il DTB3 del giorno diviso 100; se FRED non ha quel giorno (le feste dei titoli di Stato con la borsa aperta), l'ultimo valore prima (i giorni contati sotto). I contanti rendono invece il DTB3 del giorno prima /360 (`p054.contanti`, `METODO.md`).
* **Quante call**: al cambio si vende prima la call vecchia; il valore del conto è allora tutto in contanti, e se ne mette il 10% in call al prezzo del modello: n = 10% del conto / prezzo (`QUANTITA_AL_PREZZO_DEL_MODELLO = True`). Lo scarto e le commissioni dell'acquisto si pagano dai contanti in più: le call sono un po' più del 10% del conto dopo i costi, e i costi si contano su un numero di call un po' più alto (la lettura più cara).
* **I costi**: «a ogni compravendita» vuol dire a ogni acquisto **e** a ogni vendita (`COSTI_A_OGNI_LATO = True`, la lettura più cara): per ogni call SPX max(0,05; 1% del prezzo) punti di mezzo scarto più 0,1 punti di commissione. Il minimo di 0,05 punti è per call SPX, nei punti dell'SPX come il prezzo della formula (lo stesso minimo della prova 59: mezzo tick di 0,01 su ognuna delle 10 opzioni XSP). Con i costi doppi tutto raddoppia, anche il minimo. I costi si tolgono dal conto alla chiusura del cambio.
* **La call che vale zero**: si vende al prezzo del modello meno i costi; se quel ricavo non è positivo nessuno la compra: non si vende, si lascia scadere (ricavo zero, nessun costo; `LASCIA_SCADERE_SENZA_RICAVO = True`) e la call nuova si compra lo stesso per il 10% del conto, come le regole. Questi sono «i mesi con la call a zero»; accanto le call vendute a meno del 10% del prezzo pagato (`QUASI_ZERO`). Se una call arrivasse alla scadenza senza un cambio (un mese intero senza giorni nel calendario) ci si ferma: il calendario è sbagliato.
* **Tenere lo SPY** è lo SPY rettificato di Yahoo (con i dividendi, che chi tiene le call non riceve) con i prezzi presi sui giorni del calendario; i giorni senza il suo rendimento escono dal confronto (contati sotto).
* **Oltre i contanti** come la prova 59 (`p059.esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, i trimestri e l'asticella sui rendimenti meno i contanti dello stesso giorno; le serie salvate restano i rendimenti con i costi e con i contanti. I trimestri sono le finestre di `METODO.md` dal 2016 (dal 1994 per lo studio). **La miscela nuova** è 3/4 la miscela della prova 25 e 1/4 la strategia con i costi, ogni giorno, sui giorni in comune.
* **«Quanto è costata l'assicurazione»**, per campione, con un conto di 100'000 dollari alla chiusura prima del primo giorno: i premi pagati (la call in mano all'inizio al suo valore di quella chiusura, più ogni call comprata nel campione, al prezzo del modello) meno il valore recuperato (ogni call venduta nel campione al prezzo del modello, zero se lasciata scadere, più la call in mano alla fine al valore dell'ultima chiusura); gli scarti e le commissioni a parte; gli interessi dei contanti sono il resto. Anno per anno le stesse somme come parte del conto di ogni cambio.
* **Il 2020 e il 2022** sono gli anni di calendario; **la versione con il 20% in call** è la stessa regola con il 20% al posto del 10%, con i costi e con i costi doppi (da leggere). **Il 1994-2015** ha lo stesso esame con le stesse funzioni (l'asticella con lo stesso conto delle serie); l'esame della miscela non si può fare (la miscela della prova 25 parte nel novembre 2016).

## I dati e i cambi

* Giorni di borsa (SPX e VIX) dal 1994 al 2024: 7801. Giorni con il solo SPX (fuori): 1997-01-31, 1997-11-26 (2); con il solo VIX (fuori): 2004-06-11, 2022-05-30, 2022-06-20, 2022-07-04, 2022-09-05, 2022-11-24, 2023-01-16, 2023-02-20, 2023-05-29, 2023-06-19 e altri 10 (20). Giorni senza il rendimento dello SPY di Yahoo (fuori dal confronto): nessuno. Giorni con il DTB3 della formula preso da un giorno prima: 61.
* **2016-2024**: 108 cambi; σ in media 18.5%; la call a soldi a 91 giorni costa in media 3.69% dell'SPX (da 1.78% a 11.09%); **costi medi per cambio (vendita e acquisto) 0.228% del conto** (con i costi doppi il doppio).
* **1994-2015**: 264 cambi; σ in media 20.4%; la call a soldi a 91 giorni costa in media 4.14% dell'SPX (da 2.00% a 13.34%); **costi medi per cambio (vendita e acquisto) 0.251% del conto** (con i costi doppi il doppio).

## L'esame da sola

| 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +247.7% / +172.1% / +112.8% | +235.3% |
| I contanti sugli stessi giorni (DTB3) | +19.7% | — |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.70** (senza costi 0.89) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.16 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.03; gruppi 45, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.11) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.51 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 21 su 32 (66%) | — |
| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con i costi / senza costi / costi doppi | 0.84 / 1.03 / 0.65 | 0.84 |
| Volatilità annua | 14.5% | 17.8% |
| Perdita massima dal picco | -28.2% | -33.7% |
| Il mese peggiore (con i costi) | 2019-05 -7.9% | 2020-03 -12.5% |
| Correlazione giornaliera con lo SPY | 0.63 | — |
| Anni in guadagno / sopra i contanti | 7 / 6 su 9 | 7 su 9 |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): +3.50% l'anno, t 0.96; beta 0.51.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.70 contro 0.73, differenza -0.03, correlazione 0.63, z -0.10 (p a una coda 0.541).
* **Senza il mese migliore** (2018-01, +19.5%): Sharpe 0.58 contro 0.70, t 1.73 contro 2.11; lo SPY senza lo stesso mese 0.70 (con 0.73).

| 1994-2015 (si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 5537 (1994-01-03 → 2015-12-31) | 5537 |
| Guadagno totale senza costi / con i costi / costi doppi | +47.7% / -23.9% / -60.8% | +555.7% |
| I contanti sugli stessi giorni (DTB3) | +77.4% | — |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-0.19** (senza costi 0.02) | 0.41 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.03; gruppi 45, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -0.88) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -0.39 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 37 su 84 (44%) | — |
| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con i costi / senza costi / costi doppi | -0.01 / 0.19 / -0.22 | 0.54 |
| Volatilità annua | 14.7% | 19.2% |
| Perdita massima dal picco | -79.8% | -55.2% |
| Il mese peggiore (con i costi) | 2008-06 -7.7% | 2008-10 -16.5% |
| Correlazione giornaliera con lo SPY | 0.73 | — |
| Anni in guadagno / sopra i contanti | 12 / 12 su 22 | 18 su 22 |
| **Esito da sola (da leggere: non decide)** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 5537 giorni, Newey-West con 9 ritardi): -7.13% l'anno, t -3.87; beta 0.56.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 5537 giorni): -0.19 contro 0.41, differenza -0.59, correlazione 0.73, z -3.79 (p a una coda 1.000).
* **Senza il mese migliore** (2000-03, +11.5%): Sharpe -0.23 contro -0.19, t -1.06 contro -0.88; lo SPY senza lo stesso mese 0.39 (con 0.41).

## Per entrare nella miscela (2016-2024)

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte 0.81, con i costi doppi 0.63; correlazione con la miscela **0.64** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.93** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 2.11, senza marzo 2020 2.26** (soglia 1,3 tutti e due); **miscela nuova più alta nel 72% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: bocciata**

## Da leggere accanto (non cambiano l'esito)

Quanto è costata l'«assicurazione» (premi pagati meno valore recuperato) e i mesi con la call a zero:

* **2016-2024**, con 100'000 dollari all'inizio: premi pagati 1'843'931 dollari, valore recuperato 2'027'100: **l'assicurazione è costata -183'169 dollari** (premi meno recuperato, ai prezzi del modello); scarti e commissioni 41'688; interessi dei contanti 30'639. Il conto finisce a 272'121 dollari, tenere lo SPY a 335'254. **I mesi con la call a zero** (lasciata scadere, il ricavo non copre i costi): 0 su 108 cambi; vendute a meno del 10% del prezzo pagato: 0; vendute sotto il prezzo pagato: 48 su 108.
* **1994-2015**, con 100'000 dollari all'inizio: premi pagati 3'014'296 dollari, valore recuperato 2'989'526: **l'assicurazione è costata 24'770 dollari** (premi meno recuperato, ai prezzi del modello); scarti e commissioni 74'976; interessi dei contanti 75'872. Il conto finisce a 76'127 dollari, tenere lo SPY a 655'675. **I mesi con la call a zero** (lasciata scadere, il ricavo non copre i costi): 0 su 264 cambi; vendute a meno del 10% del prezzo pagato: 0; vendute sotto il prezzo pagato: 133 su 264.

Anno per anno (le somme sui cambi dell'anno, come parte del conto di ogni cambio; la strategia, lo SPY e i contanti composti):

| Anno | Cambi | Premi pagati (del conto) | Valore recuperato | Premi meno recuperato | Scarti e commissioni | La strategia con i costi | Tenere lo SPY | Contanti |
|---|---|---|---|---|---|---|---|---|
| 1994 | 12 | 119.81% | 105.98% | +13.82% | 3.99% | -12.1% | +0.4% | +4.4% |
| 1995 | 12 | 119.77% | 154.49% | -34.72% | 4.25% | +52.6% | +38.0% | +5.7% |
| 1996 | 12 | 119.81% | 138.08% | -18.27% | 3.60% | +18.7% | +22.5% | +5.2% |
| 1997 | 12 | 119.83% | 135.79% | -15.96% | 3.15% | +23.5% | +33.5% | +5.3% |
| 1998 | 12 | 119.85% | 124.70% | -4.84% | 2.88% | +15.4% | +28.7% | +5.0% |
| 1999 | 12 | 119.86% | 120.89% | -1.02% | 2.76% | +5.5% | +20.2% | +4.8% |
| 2000 | 12 | 119.88% | 102.06% | +17.82% | 2.56% | -19.5% | -9.6% | +6.1% |
| 2001 | 12 | 119.89% | 91.93% | +27.96% | 2.50% | -24.1% | -11.8% | +3.5% |
| 2002 | 12 | 119.89% | 87.74% | +32.15% | 2.55% | -33.9% | -21.6% | +1.6% |
| 2003 | 12 | 119.85% | 119.25% | +0.60% | 2.97% | +10.6% | +28.2% | +1.0% |
| 2004 | 12 | 119.85% | 119.13% | +0.72% | 3.09% | -5.9% | +10.7% | +1.4% |
| 2005 | 12 | 119.85% | 115.26% | +4.59% | 3.09% | -9.7% | +4.8% | +3.2% |
| 2006 | 12 | 119.85% | 119.30% | +0.55% | 3.05% | +6.8% | +15.8% | +4.9% |
| 2007 | 12 | 119.86% | 117.70% | +2.16% | 2.85% | -4.3% | +5.1% | +4.5% |
| 2008 | 12 | 119.90% | 76.62% | +43.29% | 2.34% | -36.6% | -36.8% | +1.4% |
| 2009 | 12 | 119.85% | 126.64% | -6.79% | 2.87% | +5.0% | +26.4% | +0.1% |
| 2010 | 12 | 119.85% | 122.54% | -2.69% | 2.92% | +5.6% | +15.1% | +0.1% |
| 2011 | 12 | 119.86% | 113.81% | +6.05% | 2.80% | -13.2% | +1.9% | +0.1% |
| 2012 | 12 | 119.86% | 119.50% | +0.36% | 2.90% | +0.2% | +16.0% | +0.1% |
| 2013 | 12 | 119.82% | 150.44% | -30.61% | 3.25% | +41.4% | +32.3% | +0.1% |
| 2014 | 12 | 119.84% | 131.19% | -11.34% | 2.99% | +8.4% | +13.5% | +0.0% |
| 2015 | 12 | 119.86% | 114.94% | +4.92% | 2.75% | -12.5% | +1.2% | +0.1% |
| 2016 | 12 | 119.87% | 114.32% | +5.54% | 2.75% | -1.2% | +12.0% | +0.3% |
| 2017 | 12 | 119.83% | 147.79% | -27.96% | 3.15% | +32.7% | +21.7% | +0.9% |
| 2018 | 12 | 119.86% | 128.48% | -8.62% | 2.78% | +1.5% | -4.6% | +2.0% |
| 2019 | 12 | 119.86% | 131.49% | -11.63% | 2.77% | +31.3% | +31.2% | +2.1% |
| 2020 | 12 | 119.86% | 135.52% | -15.67% | 2.71% | +14.2% | +18.3% | +0.4% |
| 2021 | 12 | 119.86% | 137.09% | -17.24% | 2.72% | +15.7% | +28.7% | +0.0% |
| 2022 | 12 | 119.90% | 98.40% | +21.49% | 2.30% | -26.3% | -18.2% | +2.0% |
| 2023 | 12 | 119.87% | 123.84% | -3.97% | 2.59% | +25.3% | +26.2% | +5.2% |
| 2024 | 12 | 119.84% | 148.55% | -28.71% | 2.82% | +27.8% | +24.9% | +5.2% |

* **il 2020**: la strategia con i costi +14.2% (perdita massima -13.8%), con il 20% in call +26.9% (perdita massima -26.1%), tenere lo SPY +18.3% (perdita massima -33.7%), i contanti +0.4%.
* **il 2022**: la strategia con i costi -26.3% (perdita massima -27.4%), con il 20% in call -48.6% (perdita massima -49.8%), tenere lo SPY -18.2% (perdita massima -24.5%), i contanti +2.0%.

* **2016-2024, la versione con il 20% in call**: Sharpe oltre i contanti con i costi 0.68 (costi doppi 0.49; con il 10% 0.70; lo SPY 0.73); guadagno totale +381.8% (con il 10% +172.1%, lo SPY +235.3%); perdita massima -51.9% (con il 10% -28.2%, lo SPY -33.7%).
* **1994-2015, la versione con il 20% in call**: Sharpe oltre i contanti con i costi -0.19 (costi doppi -0.39; con il 10% -0.19; lo SPY 0.41); guadagno totale -79.6% (con il 10% -23.9%, lo SPY +555.7%); perdita massima -97.4% (con il 10% -79.8%, lo SPY -55.2%).

## Esito

* **Da sola (2016-2024): bocciata.** Il 1994-2015 con lo stesso esame (da leggere): bocciata.
* **Per entrare nella miscela (2016-2024): bocciata.**

Se passa uno dei due esami: revisore separato, e prima di tutto i prezzi veri delle opzioni (Alpaca dal 2024) per misurare quanto il modello sbaglia; il periodo chiuso una volta (la famiglia «comprare opzioni» non l'ha mai usato). Nel conto: 2 prove (la strategia e la miscela).
