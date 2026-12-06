# Prova 69 — risultati

Calcolato da `python -m stock.prove.p069` il 2026-12-06 13:13 UTC con le regole di `P069_paura_pagata_troppo.md` (committate prima). VIX della CBOE, SPY rettificato di Yahoo, DTB3 di FRED dal 1954-01-04 al 2024-12-31 (tagliato prima del 2025) (i contanti: il valore del giorno prima, /360 per giorno di calendario). Periodo che decide dal 2016-01-04 al 2024-12-31; da leggere dal 1994-01-03 al 2015-12-31. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 158 serie, tutte oltre i contanti (10 con giorni dal 2025, già salvate da altre prove: lì i contanti al DTB3 di quei giorni, come le prove 59-68).

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **Il calendario** è quello dello SPY di Yahoo (lo strumento comprato): **il giorno della decisione** è l'ultimo giorno di borsa dello SPY in ogni mese (`p063.ultimi_del_mese`), **l'esecuzione** la chiusura del giorno di borsa dello SPY dopo (il primo del mese nuovo). Il VIX è la chiusura della CBOE dello stesso giorno della decisione; se il file della CBOE non ha quel giorno si prende l'ultima chiusura prima (nota a quell'ora; al massimo 5 giorni di calendario prima, se no ci si ferma): i giorni sono contati sotto. I giorni del solo VIX non servono.
* **La varianza vera** usa la chiusura rettificata di Yahoo (con i dividendi, come i dati delle regole): i 21 rendimenti in logaritmi fino al giorno della decisione compreso (22 chiusure), la media dei loro quadrati (senza togliere la media), per 252. Un giorno senza la chiusura di Yahoo esce dal calendario (il rendimento dopo copre i due giorni; contati sotto).
* **I mesi prima** sono le decisioni prima di questa che hanno la differenza, in ordine: le ultime 60 (o tutte, da 12 a 59); la mediana di un numero pari di mesi è la media dei due centrali; «maggiore o uguale» vuol dire dentro anche alla pari. **Lo SPY di Yahoo parte alla fine di gennaio 1993**: la prima differenza è quella di fine marzo 1993 e la prima decisione con 12 mesi prima quella di fine marzo 1994; fino a lì, per le regole, si sta fuori (i giorni veri e le decisioni sono scritti sotto). Nel 2016-2024 i mesi prima sono sempre 60.
* **Due conti, ognuno in contanti fino alla sua prima esecuzione**, come scrivono le regole per il 2016-2024: il 2016-2024 parte dalla chiusura del 31 dicembre 2015 (la decisione di quel giorno si esegue alla chiusura del 4 gennaio 2016, e il suo costo sta nel rendimento del 4 gennaio), il 1994-2015 dalla chiusura del 31 dicembre 1993 (la decisione di quel giorno, fuori per poca storia, si esegue il 3 gennaio 1994). L'ultimo giorno nessuna vendita forzata. **Il 1994-2007 e il 2008-2015** sono pezzi del conto del 1994-2015 (il 2008 parte con la posizione del dicembre 2007), letti con lo stesso esame.
* **Il 98% e i costi** con la funzione della prova 54 (`p054.conto`, copiata qui per tenere anche gli ordini; i test controllano che i rendimenti siano gli stessi): il 98% vale sul rendimento di ogni giorno (0,98 × lo SPY + 0,02 × i contanti); a ogni cambio lo slittamento di 2 punti base sulla parte comprata o venduta e la commissione di Interactive Brokers «fisso» sulle azioni intere (per difetto) di quella parte, al prezzo rettificato di Yahoo e al valore del conto della chiusura prima, pagati nel rendimento del giorno dell'esecuzione. Con i costi doppi raddoppiano tutti e due. Il prezzo rettificato negli anni lontani è sotto quello scambiato: qualche azione in più e una commissione un po' più alta (la lettura più cara).
* **I contanti** rendono il DTB3 del giorno prima /360 per giorno di calendario (`p054.contanti`), anche il 2% non investito. **Il DTB3 è tagliato al 31 dicembre 2024 per tutto quello che riguarda la prova 69**. Solo l'asticella porta «oltre i contanti» le serie già salvate di altre prove con il DTB3 intero, come le prove 59-68 (alcune hanno giorni del 2025-2026: le aperture del periodo chiuso, risultati già visti, non prezzi): così l'asticella è la stessa delle prove prima (revisione separata del 6 dicembre).
* **Tenere lo SPY** è lo SPY rettificato di Yahoo al 100% sugli stessi giorni. **Oltre i contanti** come la prova 59 (`p059.esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, i trimestri e l'asticella sui rendimenti meno i contanti dello stesso giorno; le serie salvate restano i rendimenti con i costi e con i contanti. I trimestri sono le finestre di `METODO.md` dal 2016 (dal 1994 per il 1994-2015 e il suo primo pezzo, dal 2008 per il secondo). **La miscela nuova** è 3/4 la miscela della prova 25 e 1/4 la strategia con i costi, ogni giorno, sui giorni in comune. Nel 1994-2015 l'esame della miscela non si può fare (la miscela della prova 25 parte nel novembre 2016).
* **I mesi dentro e fuori** sono i periodi fra un'esecuzione e la dopo (dalla chiusura dell'una alla chiusura dell'altra; l'ultimo finisce all'ultimo giorno del campione); il guadagno dello SPY di un mese è composto sui suoi giorni, «oltre i contanti» meno i contanti composti sugli stessi giorni. **La previsione dello studio**: per ogni decisione con la differenza, il guadagno dello SPY dalla chiusura del giorno della decisione a quella della decisione dopo (il mese di calendario dopo, come lo studio) meno i contanti degli stessi giorni, sulla differenza (in varianza annua), con l'errore di Newey-West (pesi di Bartlett, 4·(n/100)^(2/9) ritardi, come `confronti.alfa_beta`); un mese sta nel periodo del giorno in cui finisce (2016-2024: da gennaio 2016 a dicembre 2024). La decisione del dicembre 2024 non ha un mese dopo nei dati.
* **Il 2020 e il 2022** sono gli anni di calendario, **aprile 2020** il mese; accanto, mese per mese, la decisione eseguita al primo giorno di borsa del mese. **La correlazione con la prova 15** è sui rendimenti giornalieri (con i costi, non oltre i contanti, come la correlazione con la miscela) con la serie salvata `P015_SPY` (2016-2024) sui giorni in comune. **I costi pagati** sono in dollari del conto che parte da 100'000 all'inizio del campione.

## I dati e le decisioni

* Giorni di borsa dello SPY dal 1994 al 2024: 7804; il primo giorno dello SPY di Yahoo 1993-01-29; giorni senza la chiusura di Yahoo (fuori): nessuno. Decisioni (l'ultimo giorno di borsa del mese) dal 1993 al 2024: 384; la prima con la differenza 1993-03-31, la prima con almeno 12 mesi prima 1994-03-31. Decisioni con il VIX della chiusura prima (la CBOE non ha il giorno), dal 1994: 1997-01-31, 1999-12-31 (2).
* Le decisioni dal dicembre 2015 al dicembre 2024 (109): il VIX in media 18.6; la varianza attesa in media 0.0396, quella vera 0.0321; la differenza in media 0.0075 (mediana 0.0097), **negativa** (la volatilità vera sopra quella attesa) in 20 mesi; i mesi prima da 60 a 60.
* **2016-2024**: 108 decisioni eseguite nel campione, **50 dentro e 58 fuori** (di cui 0 fuori per meno di 12 mesi di storia); 46 ordini (le volte che la decisione cambia); in mercato il 47% dei giorni.
* **1994-2015**: 264 decisioni eseguite nel campione, **124 dentro e 140 fuori** (di cui 3 fuori per meno di 12 mesi di storia); 97 ordini (le volte che la decisione cambia); in mercato il 47% dei giorni.

## L'esame da sola

| 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2264 (2016-01-04 → 2024-12-31) | 2264 |
| Guadagno totale senza costi / con i costi / costi doppi | +88.4% / +86.5% / +84.7% | +235.3% |
| I contanti sugli stessi giorni (DTB3) | +19.7% | — |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.43** (senza costi 0.44) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.02 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 52, di cui 17 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 1.28) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.42 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 17 su 32 (53%) | — |
| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con i costi / senza costi / costi doppi | 0.57 / 0.58 / 0.57 | 0.84 |
| Volatilità annua | 13.8% | 17.8% |
| Perdita massima dal picco | -33.1% | -33.7% |
| Il mese peggiore (con i costi) | 2020-03 -12.2% | 2020-03 -12.5% |
| Correlazione giornaliera con lo SPY | 0.79 | — |
| Anni in guadagno / sopra i contanti | 6 / 6 su 9 | 7 su 9 |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2264 giorni, Newey-West con 8 ritardi): -2.03% l'anno, t -0.68; beta 0.61.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2264 giorni): 0.43 contro 0.73, differenza -0.30, correlazione 0.79, z -1.39 (p a una coda 0.918).
* **Senza il mese migliore** (2020-11, +10.6%): Sharpe 0.35 contro 0.43, t 1.04 contro 1.28; lo SPY senza lo stesso mese 0.67 (con 0.73).

| 1994-2015 (si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 5540 (1994-01-03 → 2015-12-31) | 5540 |
| Guadagno totale senza costi / con i costi / costi doppi | +405.7% / +392.5% / +379.6% | +555.7% |
| I contanti sugli stessi giorni (DTB3) | +77.4% | — |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.42** (senza costi 0.43) | 0.41 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 52, di cui 17 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 1.98) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.41 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 43 su 84 (51%) | — |
| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con i costi / senza costi / costi doppi | 0.62 / 0.63 / 0.61 | 0.54 |
| Volatilità annua | 13.0% | 19.2% |
| Perdita massima dal picco | -40.2% | -55.2% |
| Il mese peggiore (con i costi) | 1998-08 -13.5% | 2008-10 -16.5% |
| Correlazione giornaliera con lo SPY | 0.69 | — |
| Anni in guadagno / sopra i contanti | 19 / 16 su 22 | 18 su 22 |
| **Esito da sola (da leggere: non decide)** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 5540 giorni, Newey-West con 9 ritardi): +1.86% l'anno, t 1.02; beta 0.47.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 5540 giorni): 0.42 contro 0.41, differenza +0.02, correlazione 0.69, z 0.10 (p a una coda 0.459).
* **Senza il mese migliore** (2011-10, +13.8%): Sharpe 0.38 contro 0.42, t 1.78 contro 1.98; lo SPY senza lo stesso mese 0.38 (con 0.41).

## Per entrare nella miscela (2016-2024)

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte 0.44, con i costi doppi 0.44; correlazione con la miscela **0.68** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.79** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte 1.28, senza marzo 2020 1.93** (soglia 1,3 tutti e due); **miscela nuova più alta nel 19% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: bocciata**

## Da leggere accanto (non cambiano l'esito)

Quanti mesi dentro e quanti fuori sono sopra; il guadagno dello SPY nei mesi dentro e in quelli fuori (i periodi fra un'esecuzione e la dopo):

* **2016-2024**: 50 mesi dentro: lo SPY in media +1.18% al mese, oltre i contanti +1.06% (t 1.46), sopra i contanti nel 64%; 58 mesi fuori: lo SPY in media +1.31% al mese, oltre i contanti +1.10% (t 1.93), sopra i contanti nel 71%.
* **1994-2015**: 124 mesi dentro: lo SPY in media +1.20% al mese, oltre i contanti +0.97% (t 2.31), sopra i contanti nel 65%; 140 mesi fuori: lo SPY in media +0.48% al mese, oltre i contanti +0.28% (t 0.73), sopra i contanti nel 59%.
* **1994-2007**: 78 mesi dentro: lo SPY in media +1.07% al mese, oltre i contanti +0.72% (t 1.62), sopra i contanti nel 63%; 90 mesi fuori: lo SPY in media +0.74% al mese, oltre i contanti +0.43% (t 1.07), sopra i contanti nel 58%.
* **2008-2015**: 46 mesi dentro: lo SPY in media +1.43% al mese, oltre i contanti +1.40% (t 1.65), sopra i contanti nel 67%; 50 mesi fuori: lo SPY in media +0.02% al mese, oltre i contanti +0.01% (t 0.01), sopra i contanti nel 62%.

La previsione dello studio: il guadagno dello SPY del mese dopo, oltre i contanti, sulla differenza (Bollerslev, Tauchen e Zhou la trovano positiva nel 1990-2007):

| Mesi del guadagno | Mesi | Pendenza: guadagno oltre i contanti del mese dopo per 0,01 di differenza | t di Newey-West (ritardi) | R² |
|---|---|---|---|---|
| 2016-2024 (2016-01 → 2024-12) | 108 | -0.16% | -1.78 (4) | 0.042 |
| 1994-2007 (1994-01 → 2007-12) | 168 | +0.20% | 1.47 (4) | 0.008 |
| 2008-2015 (2008-01 → 2015-12) | 96 | +0.26% | 2.94 (3) | 0.094 |

Il 1994-2007 (gli anni dello studio: si legge e basta) e il 2008-2015 (dopo lo studio) a parte, pezzi del conto del 1994-2015:

| Pezzo del 1994-2015 (da leggere) | Sharpe oltre i contanti con i costi | Tenere lo SPY | Sharpe corretto | Costi doppi | Trimestri in guadagno | Guadagno (lo SPY) | Perdita massima (lo SPY) | Mesi dentro / fuori | Esito con lo stesso esame |
|---|---|---|---|---|---|---|---|---|---|
| 1994-2007 | 0.34 | 0.43 | 0.00 | 0.33 | 46% | +179.6% (+297.3%) | -28.7% (-47.5%) | 78 / 90 | bocciata |
| 2008-2015 | 0.56 | 0.38 | 0.06 | 0.55 | 68% | +76.1% (+65.0%) | -36.8% (-51.9%) | 46 / 50 | bocciata |

* **il 2020**: la strategia con i costi -9.7% (perdita massima -33.1%), tenere lo SPY +18.3% (perdita massima -33.7%), i contanti +0.4%. Le decisioni eseguite al primo giorno del mese: gen dentro, feb dentro, mar dentro, apr fuori, mag fuori, giu dentro, lug fuori, ago dentro, set dentro, ott dentro, nov dentro, dic dentro.
* **aprile 2020**: la strategia con i costi -4.4% (perdita massima 0.0%), tenere lo SPY +12.7% (perdita massima -4.7%), i contanti +0.0%. Le decisioni eseguite al primo giorno del mese: apr fuori.
* **il 2022**: la strategia con i costi -1.7% (perdita massima -13.1%), tenere lo SPY -18.2% (perdita massima -24.5%), i contanti +2.0%. Le decisioni eseguite al primo giorno del mese: gen fuori, feb dentro, mar dentro, apr fuori, mag dentro, giu fuori, lug fuori, ago fuori, set dentro, ott dentro, nov fuori, dic fuori.

* **La correlazione con la prova 15 sullo SPY** (`serie/P015_SPY.csv`, i rendimenti giornalieri sui 2240 giorni in comune dal 2016-02-08 al 2024-12-31): **0.68**.

I costi pagati:

* **2016-2024**: 46 ordini all'asta di chiusura; **costi pagati 1'166 dollari** su un conto partito da 100'000 (slittamento 1'075, commissioni 92); in media 0.021% del conto per ordine; con i costi doppi 2'320 dollari.
* **1994-2015**: 97 ordini all'asta di chiusura; **costi pagati 6'588 dollari** su un conto partito da 100'000 (slittamento 5'025, commissioni 1'564); in media 0.027% del conto per ordine; con i costi doppi 12'963 dollari.

Anno per anno, la strategia con i costi (lo SPY fra parentesi):

* 2016-2024: 2016 +5.5% (+12.0%), 2017 +1.7% (+21.7%), 2018 -3.1% (-4.6%), 2019 +12.1% (+31.2%), 2020 -9.7% (+18.3%), 2021 +24.5% (+28.7%), 2022 -1.7% (-18.2%), 2023 +31.0% (+26.2%), 2024 +10.6% (+24.9%).
* 1994-2015: 1994 +9.7% (+0.4%), 1995 +26.1% (+38.0%), 1996 +16.4% (+22.5%), 1997 +15.2% (+33.5%), 1998 +26.8% (+28.7%), 1999 +11.5% (+20.4%), 2000 +0.4% (-9.7%), 2001 -13.1% (-11.8%), 2002 -5.5% (-21.6%), 2003 +7.2% (+28.2%), 2004 +5.6% (+10.7%), 2005 +3.2% (+4.8%), 2006 +6.2% (+15.8%), 2007 +4.3% (+5.1%), 2008 -14.3% (-36.8%), 2009 +12.8% (+26.4%), 2010 +13.0% (+15.1%), 2011 +10.5% (+1.9%), 2012 +21.3% (+16.0%), 2013 +7.6% (+32.3%), 2014 +8.0% (+13.5%), 2015 +3.5% (+1.2%).

## Esito

* **Da sola (2016-2024): bocciata.** Il 1994-2015 con lo stesso esame (da leggere): bocciata.
* **Per entrare nella miscela (2016-2024): bocciata.**

Se passa uno dei due esami: revisore separato, poi il periodo chiuso una volta, con la regola di questa prova (se il revisore la giudica la stessa famiglia della prova 15, che il periodo chiuso l'ha già aperto, la conferma viene solo dai giorni in avanti). Nel conto: 2 prove (la strategia e la miscela).
