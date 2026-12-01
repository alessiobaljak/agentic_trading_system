# Prova 59 — risultati

Calcolato da `python -m stock.prove.p059` il 2026-12-01 02:59 UTC con le regole di `P059_condor_sull_indice.md` (committate prima). CNDR, PUT, WPUT, BXM, SPX e VIX della CBOE, SPY rettificato di Yahoo, DTB3 di FRED dal 1954-01-04 al 2026-11-27 (il valore del giorno prima, /360 per giorno di calendario). Periodo che decide dal 2016-01-04 al 2024-12-31; da leggere dal 1994-01-03 al 2015-12-31. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4, dalla prova 59). Nel conto dell'asticella: 120 serie, tutte oltre i contanti.

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **I giorni di borsa** sono quelli del file del CNDR, come le regole. **Il giorno del cambio** è il terzo venerdì del mese; se nel file non c'è, il giorno del file prima (lo stesso della settimana). **Un terzo venerdì che manca nel file del CNDR ma c'è nel file dello SPX** (un buco del file, non una festa; il 16 ottobre 2020) resta il giorno del cambio, come il regolamento della CBOE (`CAMBIO_NEI_BUCHI = True`, ambiguità chiusa dalla sessione principale il 1° dicembre 2026 prima del calcolo, scritta nelle regole): le chiusure sono quelle del giorno del file prima e il costo si toglie dal primo rendimento del file dopo, che comprende il venerdì. I cambi toccati, e perché, sono elencati sotto.
* **Le chiusure del giorno di borsa prima**: S è la chiusura dello SPX e σ quella del VIX divisa 100 del giorno del file del CNDR prima del giorno del cambio. Se il file dello SPX o del VIX non ha quel giorno, si prende la sua ultima chiusura prima (contate sotto).
* **T** = i giorni di calendario dal giorno del cambio al giorno del cambio del mese dopo, diviso 365. Per l'ultimo cambio di un pezzo (dicembre 2024, prima del periodo chiuso; l'ultimo dei giorni in avanti) il cambio dopo non è nei giorni letti: si usa il terzo venerdì del mese dopo dal calendario, senza controllare le feste (per il dicembre 2024 il 17 gennaio 2025: solo la data, nessun valore del periodo chiuso).
* **I prezzi d'esercizio** sono quelli del delta esatto, senza arrotondarli al passo delle opzioni (formula chiusa: d1 = Φ⁻¹(1 − 0,20) e Φ⁻¹(1 − 0,05) per le put, Φ⁻¹(0,20) e Φ⁻¹(0,05) per le call; K = S·exp(−d1·σ√T + σ²T/2)). Con una sola σ l'ala delle call è sempre la più larga: W è quella.
* **Il costo** si toglie dal rendimento del giorno del cambio, (r − costo), come parte del valore del conto alla chiusura prima; con i costi doppi, (r − 2 × costo). Il primo giorno di un campione la posizione è già aperta: il cambio del mese prima non si paga (come la prova 54); l'ultimo giorno nessuna chiusura forzata.
* **Tenere lo SPY** è lo SPY rettificato di Yahoo con i prezzi presi sui giorni del file del CNDR (ogni rendimento sullo stesso intervallo di quello della strategia); i giorni senza prezzo dello SPY escono (contati sotto).
* **Oltre i contanti**: ogni serie passa da `oltre_i_contanti` sul suo calendario, così com'entra nel conto (il primo giorno di ogni serie resta com'è, come la funzione). Per l'esame della miscela le serie (la miscela, la parte, la miscela nuova e lo SPY) si prendono sui giorni in comune e poi oltre i contanti: così la miscela nuova oltre i contanti è esattamente 3/4 e 1/4 delle due, come nei campionamenti; il t dello Sharpe della parte è su tutto il 2016-2024, come le prove prima. I trimestri sono quelli di `p054.trimestri` (le finestre di `METODO.md`) sulla serie oltre i contanti. Le correlazioni restano sui rendimenti (le regole contano oltre i contanti solo Sharpe, t, asticella e trimestri).
* **La miscela nuova** è 3/4 la miscela della prova 25 e 1/4 la strategia con i costi, ogni giorno, sui giorni in comune, come le prove prima; i giorni della miscela che mancano nel file del CNDR restano fuori.
* **«Lo Sharpe senza costi e con i contanti a zero (come le prove prima della 54)»** si legge come due righe: lo Sharpe senza costi oltre i contanti, e lo Sharpe con i contanti a zero nel conto dello Sharpe, cioè sui rendimenti grezzi (con l'interesse dei buoni del Tesoro che è dentro l'indice: toglierlo si può solo con il DTB3, e sarebbe lo Sharpe dell'esame), con i costi, senza costi e con i costi doppi; per lo SPY lo Sharpe grezzo.
* **«La parte del premio»**: il premio è l'incasso netto del condor nello stesso modello (le due opzioni vendute meno le due ali, prezzi di Black), come parte del conto (diviso 10 × W); i costi e il premio di un anno sono le somme sui cambi pagati nell'anno. Accanto il guadagno dell'anno senza costi e con i costi e i contanti.
* **I condor XSP**: un condor XSP vuole un conto di 10 × W × 100 / 10 dollari; servirebbero 100'000 dollari diviso quel conto, media (e minimo e massimo) sui cambi del campione, con il capitale fisso di 100'000.
* **PUT, WPUT e BXM lordi** (senza costi): i rendimenti sui giorni del file del CNDR, dal primo giorno dopo l'ultimo buco del loro file più lungo di 10 giorni di calendario (il PUT ha solo qualche punto sparso prima del 2007: fuori); accanto il CNDR senza costi sugli stessi giorni.
* **Il 1994-2015 con lo stesso esame**: le stesse quattro condizioni con le stesse funzioni, l'asticella con lo stesso conto delle serie (del 2016-2024), i trimestri dalle finestre che avanzano dal 1994. L'esame della miscela non si può fare (la miscela della prova 25 parte nel novembre 2016).
* **Il mese peggiore** è il mese di calendario con il guadagno composto più basso, con i costi. Febbraio 2018, marzo 2020 e il 2022 sono i mesi e l'anno di calendario. **La prova 52** è la sua serie salvata (`P052_svxy`, con i suoi costi e i contanti a zero), sui giorni in comune, con lo Sharpe oltre i contanti per tutte e due.
* **I giorni in avanti** partono dal rendimento del 1° ottobre 2026 (dalla chiusura del CNDR del 30 settembre, l'unico valore del periodo chiuso usato), con i costi dei cambi di ottobre e novembre; lo SPY di Yahoo e i contanti sugli stessi giorni.

## I dati e i cambi

* Giorni del file del CNDR dal 1994 al 2024: 7800. Giorni di borsa dello SPX che mancano nel file del CNDR: 1997-01-31, 2018-12-03, 2019-07-05, 2020-10-16; giorni del CNDR senza lo SPX: 1999-12-31. Giorni senza il rendimento dello SPY di Yahoo (fuori dal confronto): nessuno.
* **I cambi spostati** (il terzo venerdì non è nel file del CNDR): 2000-04-20 (festa), 2003-04-17 (festa), 2008-03-20 (festa), 2014-04-17 (festa), 2019-04-18 (festa), 2020-10-16 (buco del file), 2022-04-14 (festa). Cambi con una chiusura dello SPX o del VIX presa dal giorno prima: 0.
* **2016-2024**: 108 cambi; W in media 163.6 punti (4.7% dello SPX), σ in media 18.6%, T in media 30.5 giorni; **costo medio per cambio 0.109% del conto** (con i costi doppi il doppio), premio del modello in media 2.11%; **condor XSP che servirebbero con 100'000 dollari: in media 7.9** (da 2.0 a 18.3).
* **1994-2015**: 264 cambi; W in media 59.6 punti (5.1% dello SPX), σ in media 20.2%, T in media 30.4 giorni; **costo medio per cambio 0.177% del conto** (con i costi doppi il doppio), premio del modello in media 2.10%; **condor XSP che servirebbero con 100'000 dollari: in media 22.4** (da 4.7 a 83.4).

## L'esame da sola

| 2016-2024 (decide) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2261 (2016-01-04 → 2024-12-31) | 2261 |
| Guadagno totale senza costi / con i costi / costi doppi | +1.2% / -10.0% / -20.1% | +235.3% |
| I contanti sugli stessi giorni (DTB3) | +19.7% | — |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-0.40** (senza costi -0.22) | 0.73 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 0.98; gruppi 41, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -1.19) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -0.57 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 15 su 32 (47%) | — |
| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con i costi / senza costi / costi doppi | -0.12 / 0.06 / -0.30 | 0.85 |
| Volatilità annua | 7.3% | 17.8% |
| Perdita massima dal picco | -23.1% | -33.7% |
| Il mese peggiore (con i costi) | 2018-12 -5.1% | 2020-03 -12.5% |
| Correlazione giornaliera con lo SPY | 0.24 | — |
| Anni in guadagno / sopra i contanti | 2 / 1 su 9 | 7 su 9 |
| **Esito da sola** | **bocciata** | |

| 1994-2015 (gli anni degli studi: si legge) | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 5539 (1994-01-03 → 2015-12-31) | 5539 |
| Guadagno totale senza costi / con i costi / costi doppi | +231.3% / +107.3% / +29.6% | +555.7% |
| I contanti sugli stessi giorni (DTB3) | +77.4% | — |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.13** (senza costi 0.41) | 0.41 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 0.98; gruppi 41, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 0.61) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -0.15 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 48 su 84 (57%) | — |
| Sharpe con i contanti a zero (sui rendimenti grezzi, con l'interesse dei buoni dentro; come le prove prima della 59): con i costi / senza costi / costi doppi | 0.47 / 0.75 / 0.19 | 0.54 |
| Volatilità annua | 7.6% | 19.2% |
| Perdita massima dal picco | -22.2% | -55.2% |
| Il mese peggiore (con i costi) | 2001-09 -8.5% | 2008-10 -16.5% |
| Correlazione giornaliera con lo SPY | 0.38 | — |
| Anni in guadagno / sopra i contanti | 14 / 12 su 22 | 18 su 22 |
| **Esito da sola (da leggere: non decide)** | **bocciata** | |

## Per entrare nella miscela (2016-2024)

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2051), tutto oltre i contanti: Sharpe della parte -0.42, con i costi doppi -0.59; correlazione con la miscela **0.24** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.71** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte -1.19, senza marzo 2020 -1.05** (soglia 1,3 tutti e due); **miscela nuova più alta nel 2% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: bocciata**

Nel 1994-2015 l'esame della miscela non si può fare: la miscela della prova 25 esiste solo dal novembre 2016.

## Da leggere accanto (non cambiano l'esito)

Gli altri indici della CBOE che vendono opzioni, senza le ali (PUT: put mensili; WPUT: put settimanali; BXM: l'S&P 500 con le call vendute), lordi (al prezzo medio, senza costi):

| Indice lordo | Periodo | Giorni | Sharpe oltre i contanti | Guadagno totale | Perdita massima | CNDR senza costi sugli stessi giorni: Sharpe oltre i contanti |
|---|---|---|---|---|---|---|
| PUT | 1994-2015 (dal 2007-01-04) | 2265 | 0.41 | +67.6% | -37.1% | 0.09 |
| PUT | 2016-2024 (dal 2016-01-04) | 2261 | 0.50 | +97.4% | -28.9% | -0.22 |
| WPUT | 1994-2015 (dal 2006-02-01) | 2497 | 0.42 | +71.8% | -28.6% | 0.16 |
| WPUT | 2016-2024 (dal 2016-01-04) | 2261 | 0.11 | +26.1% | -25.9% | -0.22 |
| BXM | 1994-2015 (dal 2002-03-25) | 3469 | 0.32 | +94.4% | -40.1% | 0.29 |
| BXM | 2016-2024 (dal 2016-01-04) | 2261 | 0.44 | +85.9% | -30.3% | -0.22 |

I costi e il premio del modello, anno per anno (somme sui cambi pagati nell'anno; la strategia e i contanti composti):

| Anno | Cambi | Costi (del conto) | Premio del modello | Costi / premio | Senza costi | Con i costi | Contanti |
|---|---|---|---|---|---|---|---|
| 1994 | 12 | 5.00% | 25.86% | 19% | +14.1% | +8.5% | +4.4% |
| 1995 | 12 | 4.66% | 25.96% | 18% | +9.4% | +4.4% | +5.7% |
| 1996 | 12 | 3.09% | 25.58% | 12% | +11.3% | +7.9% | +5.2% |
| 1997 | 12 | 2.05% | 25.04% | 8% | +9.8% | +7.6% | +5.3% |
| 1998 | 12 | 1.70% | 24.78% | 7% | +1.7% | -0.0% | +5.0% |
| 1999 | 12 | 1.51% | 24.78% | 6% | +13.5% | +11.8% | +4.8% |
| 2000 | 12 | 1.53% | 25.01% | 6% | +20.8% | +19.0% | +6.1% |
| 2001 | 12 | 1.55% | 24.66% | 6% | -4.9% | -6.4% | +3.5% |
| 2002 | 12 | 1.67% | 24.57% | 7% | +0.1% | -1.5% | +1.6% |
| 2003 | 12 | 1.97% | 25.09% | 8% | +7.5% | +5.4% | +1.0% |
| 2004 | 12 | 2.18% | 25.62% | 9% | +10.1% | +7.7% | +1.4% |
| 2005 | 12 | 2.43% | 25.90% | 9% | +10.0% | +7.4% | +3.2% |
| 2006 | 12 | 2.34% | 25.91% | 9% | +13.7% | +11.0% | +4.9% |
| 2007 | 12 | 1.86% | 25.43% | 7% | +4.9% | +3.0% | +4.5% |
| 2008 | 12 | 1.42% | 23.92% | 6% | -4.0% | -5.3% | +1.4% |
| 2009 | 12 | 1.58% | 24.16% | 7% | +12.6% | +10.8% | +0.1% |
| 2010 | 12 | 1.76% | 24.98% | 7% | -4.9% | -6.5% | +0.1% |
| 2011 | 12 | 1.59% | 24.73% | 6% | +1.7% | +0.1% | +0.1% |
| 2012 | 12 | 1.80% | 25.42% | 7% | -3.0% | -4.8% | +0.1% |
| 2013 | 12 | 1.88% | 25.76% | 7% | -0.7% | -2.6% | +0.1% |
| 2014 | 12 | 1.72% | 25.72% | 7% | -5.2% | -6.8% | +0.0% |
| 2015 | 12 | 1.56% | 25.57% | 6% | +10.4% | +8.7% | +0.1% |
| 2016 | 12 | 1.56% | 25.59% | 6% | -2.0% | -3.6% | +0.3% |
| 2017 | 12 | 1.67% | 25.97% | 6% | +1.5% | -0.2% | +0.9% |
| 2018 | 12 | 1.40% | 25.56% | 5% | -5.3% | -6.6% | +2.0% |
| 2019 | 12 | 1.40% | 25.69% | 5% | +1.3% | -0.1% | +2.1% |
| 2020 | 12 | 1.12% | 24.37% | 5% | -6.1% | -7.2% | +0.4% |
| 2021 | 12 | 1.15% | 25.24% | 5% | +1.1% | -0.1% | +0.0% |
| 2022 | 12 | 1.08% | 24.67% | 4% | -1.1% | -2.1% | +2.0% |
| 2023 | 12 | 1.21% | 25.50% | 5% | +2.6% | +1.4% | +5.2% |
| 2024 | 12 | 1.17% | 25.60% | 5% | +10.1% | +8.9% | +5.2% |

Anno per anno, la strategia con i costi (lo SPY e i contanti fra parentesi):

* 1994-2015: 1994 +8.5% (+0.4%; +4.4%), 1995 +4.4% (+38.0%; +5.7%), 1996 +7.9% (+22.5%; +5.2%), 1997 +7.6% (+33.5%; +5.3%), 1998 -0.0% (+28.7%; +5.0%), 1999 +11.8% (+20.4%; +4.8%), 2000 +19.0% (-9.7%; +6.1%), 2001 -6.4% (-11.8%; +3.5%), 2002 -1.5% (-21.6%; +1.6%), 2003 +5.4% (+28.2%; +1.0%), 2004 +7.7% (+10.7%; +1.4%), 2005 +7.4% (+4.8%; +3.2%), 2006 +11.0% (+15.8%; +4.9%), 2007 +3.0% (+5.1%; +4.5%), 2008 -5.3% (-36.8%; +1.4%), 2009 +10.8% (+26.4%; +0.1%), 2010 -6.5% (+15.1%; +0.1%), 2011 +0.1% (+1.9%; +0.1%), 2012 -4.8% (+16.0%; +0.1%), 2013 -2.6% (+32.3%; +0.1%), 2014 -6.8% (+13.5%; +0.0%), 2015 +8.7% (+1.2%; +0.1%).
* 2016-2024: 2016 -3.6% (+12.0%; +0.3%), 2017 -0.2% (+21.7%; +0.9%), 2018 -6.6% (-4.6%; +2.0%), 2019 -0.1% (+31.2%; +2.1%), 2020 -7.2% (+18.3%; +0.4%), 2021 -0.1% (+28.7%; +0.0%), 2022 -2.1% (-18.2%; +2.0%), 2023 +1.4% (+26.2%; +5.2%), 2024 +8.9% (+24.9%; +5.2%).

* **febbraio 2018**: la strategia con i costi +1.4% (senza costi +1.5%; il giorno peggiore -3.6% il 2018-02-08), tenere lo SPY -3.6%, SVXY della prova 52 -39.5%.
* **marzo 2020**: la strategia con i costi -4.0% (senza costi -4.0%; il giorno peggiore -3.2% il 2020-03-09), tenere lo SPY -12.5%, SVXY della prova 52 +0.0%.
* **il 2022**: la strategia con i costi -2.1% (senza costi -1.1%; il giorno peggiore -4.0% il 2022-05-18), tenere lo SPY -18.2%, SVXY della prova 52 -21.6%.
* **La prova 52 (SVXY) sugli stessi giorni** (2016-01-04 → 2024-12-31, 2261 giorni): Sharpe oltre i contanti il condor -0.40, SVXY 0.56; guadagno totale -10.0% contro +312.8%; perdita massima -23.1% contro -61.3%; il mese peggiore 2018-12 -5.1% contro 2018-02 -39.5%; correlazione giornaliera 0.19.

* **I giorni in avanti** (da leggere, dalla chiusura del CNDR del 2026-09-30): dal 2026-10-01 al 2026-11-30, 42 giorni di borsa, cambi 2 (2026-10-16, 2026-11-20; costo 0.172%). La strategia con i costi **-2.80%** (costi doppi -2.97%, senza costi -2.63%; oltre i contanti -3.47%), tenere lo SPY **-3.90%**, i contanti +0.69%.

## Esito

* **Da sola (2016-2024): bocciata.** Il 1994-2015 con lo stesso esame (da leggere): bocciata.
* **Per entrare nella miscela (2016-2024): bocciata.**

Se passa uno dei due esami: revisore separato, poi la misura a tavolino sui giorni in avanti (la famiglia «volatilità» ha già usato il periodo chiuso); prima del demo servono i prezzi veri delle opzioni XSP per misurare lo scarto. Nel conto: 2 prove (la strategia e la miscela).
