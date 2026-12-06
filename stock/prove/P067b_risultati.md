# Prova 67b — risultati

Calcolato da `python -m stock.prove.p067b` il 2026-12-06 02:49 UTC con le regole di `P067b_sconto_coperto_davvero.md` (committate prima; per il resto quelle della prova 67). Dal 2016-02-01 al 2024-12-31. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 148 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 2 della variante).

**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):

* **Tutto ciò che non è la copertura** è la prova 67 con le sue ambiguità chiuse (`P067_sconto_dei_fondi_chiusi.md`, la costante AMBIGUITA di `p067.py`, ripetuta in `P067_risultati.md`): le stesse funzioni (`p067.calcola_con`) sugli stessi file fuori dal repository, quindi gli stessi fondi scelti a ogni decisione, gli stessi costi dei fondi e di PCEF, gli stessi contanti.
* **Il rendimento di un giorno** (dei fondi, dello SPY e di PCEF): la chiusura rettificata di Yahoo del giorno diviso quella della seduta prima del calendario dello SPY, meno 1; servono le righe di tutti e due i giorni (un rendimento non si allunga sopra un giorno senza riga). **Il paniere** di un giorno: la media semplice dei rendimenti che ci sono quel giorno fra i fondi scelti a T (la lista dei 20 della prova 67, anche un fondo scelto che resta un posto vuoto perché senza la chiusura di T); se nessuno ha il rendimento, il giorno non c'è.
* **Le 252 sedute che finiscono a T−1** sono le righe del calendario dello SPY da T−252 a T−1 comprese (il rendimento della prima usa la chiusura della seduta prima); i giorni buoni sono quelli con il paniere, lo SPY e PCEF; con almeno 200 giorni buoni i minimi quadrati con l'intercetta (`numpy.linalg.lstsq` su 1, SPY, PCEF). La regressione «non si può fare» anche quando la matrice non ha rango 3 o un coefficiente non è un numero finito: allora b_SPY = 0 e b_PCEF = 1, si conta.
* **Un coefficiente sotto zero vale zero** senza rifare la regressione con l'altro da solo (la regola alla lettera); i due si contano a parte. Nessun tetto: b_SPY + b_PCEF può superare 1 (le vendite più grandi del lato comprato).
* **Il lato comprato** è la metà del valore del conto alla chiusura di T, prima dei costi (come nella prova 67, dove PCEF era venduto per metà conto anche con un posto vuoto): lo SPY venduto per b_SPY × metà conto, PCEF per b_PCEF × metà conto; senza nessun fondo scelto niente vendite. A ogni decisione le compravendite nell'ordine fondi, PCEF, SPY, tutte alla stessa chiusura; alla chiusura del 31 dicembre 2024 si chiude tutto, le due vendite comprese, pagando i costi d'uscita (come la prova 67).
* **I costi dello SPY**: «metà scarto di 1 punto base» letto come la prova 63 (1 punto base per lato, la lettura prudente) e 2 punti base di slittamento per lato; Interactive Brokers «fisso» sulle azioni = dollari diviso la chiusura come scambiata dello SPY di Yahoo, arrotondate per eccesso; il prestito, 0,5% l'anno, sul valore venduto alla chiusura prima, per giorno di calendario diviso 360 (come PCEF). Lo scarto dello SPY non si misura: le regole lo fissano. Costi doppi: tutto raddoppiato (`Costi.raddoppiati`: il prestito dello SPY all'1%, di PCEF al 2%); senza costi: niente.
* **Le letture**: b_SPY e b_PCEF di ogni anno sono quelli usati (dopo lo zero e dopo la regola senza regressione), con la media, il minimo e il massimo delle decisioni dell'anno, e l'R² della regressione accanto (da leggere). «Contro quelle della prova 67»: la prova 67 ricalcolata nello stesso lancio con le sue funzioni (stessi dati, stesse decisioni), con accanto la differenza dalla serie salvata `P067_sconto_fondi_chiusi`; le correlazioni sui rendimenti con i costi, nei giorni in comune (con la miscela della prova 25 come nell'esame). Le letture della prova 67 che le regole della variante non chiedono (la scala, la regola semplice, il prestito di PCEF al 3%, lo scarto, il ricambio dei fondi) non si rifanno: la copertura non le cambia (sono in `P067_risultati.md`).
* **L'asticella** usa le serie salvate prima del lancio (le due della prova 67 comprese, senza le `P067b_` di un lancio di prima) più le 2 della variante; soglia 0,80. Le serie salvate: `P067b_sconto_coperto` (con i costi e i contanti al tasso) e `P067b_miscela` (tre quarti la miscela della prova 25, un quarto la variante, sui giorni in comune).

## I dati

* **I dati della prova 67** (l'elenco del Nasdaq scaricato il 2026-12-06; DTB3 di FRED dal 1954-01-04 al 2026-12-03): 194 fondi nella prova, 135 ammessi almeno una volta, 107 decisioni dal 2016-01-29 al 2024-11-29; i dettagli in `P067_risultati.md`. Lo SPY di Yahoo: la rettificata per i rendimenti e la regressione, la chiusura come scambiata per le azioni delle commissioni.
* **Il conto**: posti vuoti 0; fondi spariti in mano 0; compravendite all'ultima chiusura che c'era 0; contanti circa 2.01% l'anno.

## L'esame da sola (2016-2024)

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; l'ingresso alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +30.3% / +17.3% / +5.3% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-0.07** (senza costi 0.37) | 0.77 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.10; gruppi 48, di cui 14 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -0.20) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -0.51 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 14 su 32 (44%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi | 0.67 / 1.10 / 0.23 | 0.89 |
| Volatilità annua | 2.7% | 17.8% |
| Perdita massima dal picco | -5.7% | -33.7% |
| Correlazione con lo SPY (rendimenti con i costi, giorni in comune) | 0.08 | — |
| Anno per anno | 2016: -1.1% 2017: +0.7% 2018: +0.7% 2019: +0.6% 2020: -0.3% 2021: -0.2% 2022: +5.5% 2023: +4.5% 2024: +6.0% | 2016: +17.9% 2017: +21.7% 2018: -4.6% 2019: +31.2% 2020: +18.3% 2021: +28.7% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -0.35% l'anno, t -0.46; beta 0.01.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -0.07 contro 0.77, differenza -0.84, correlazione 0.08, z -1.85 (p a una coda 0.968).
* **Senza il mese migliore** (2019-01, +1.7%): Sharpe -0.14 contro -0.07, t -0.41 contro -0.20; lo SPY senza lo stesso mese 0.73 (con 0.77).

## Per entrare nella miscela

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -0.04, con i costi doppi -0.47; correlazione con la miscela **-0.01** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.87** contro 0.87 della miscela e 0.75 del tenere lo SPY; **t dello Sharpe della parte -0.20, senza marzo 2020 -0.26** (soglia 1,3 tutti e due); **miscela nuova più alta nel 41% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Da leggere accanto (non cambiano l'esito)

* **Le quote delle vendite** (b_SPY e b_PCEF usati a ogni decisione: la media dell'anno e, fra parentesi, il minimo e il massimo; l'R² medio della regressione): 2016: b_SPY 0.36 (0.24–0.44), b_PCEF 1.08 (0.88–1.25), R² 0.85; 2017: b_SPY 0.25 (0.09–0.39), b_PCEF 0.82 (0.74–0.95), R² 0.76; 2018: b_SPY 0.19 (0.00–0.30), b_PCEF 0.86 (0.77–0.94), R² 0.85; 2019: b_SPY 0.38 (0.25–0.50), b_PCEF 1.04 (0.95–1.14), R² 0.87; 2020: b_SPY 0.08 (0.00–0.29), b_PCEF 1.21 (0.72–1.46), R² 0.94; 2021: b_SPY 0.25 (0.00–0.44), b_PCEF 0.87 (0.60–1.48), R² 0.86; 2022: b_SPY 0.20 (0.06–0.34), b_PCEF 0.78 (0.68–0.94), R² 0.89; 2023: b_SPY 0.32 (0.21–0.43), b_PCEF 0.75 (0.65–0.83), R² 0.92; 2024: b_SPY 0.30 (0.05–0.48), b_PCEF 0.75 (0.60–0.90), R² 0.85.
* **Su tutte le 107 decisioni**: b_SPY 0.26 (0.00–0.50), b_PCEF 0.91 (0.60–1.48), le due vendite insieme 1.17 (0.75–1.69) volte il lato comprato; **b_SPY messo a zero 5 volte, b_PCEF 0 volte; regressione che non si è potuta fare 0 volte** (b_SPY = 0, b_PCEF = 1); giorni buoni nella regressione da 252 a 252; il coefficiente più basso prima dello zero: SPY -0.10, PCEF +0.60.

**La 67b contro la prova 67** (2016-2024):

| | Guadagno totale con i costi | Sharpe oltre i contanti con i costi | Con i costi doppi | Volatilità annua | Perdita massima | Correlazione con lo SPY | Correlazione con la miscela della prova 25 | Beta contro lo SPY |
|---|---|---|---|---|---|---|---|---|
| La 67b (questa prova) | +17.3% | -0.07 | -0.51 | 2.7% | -5.7% | 0.08 | -0.01 | 0.01 |
| La prova 67 (ricalcolata) | +50.0% | 0.84 | 0.48 | 3.1% | -4.5% | 0.50 | 0.40 | 0.09 |

Le correlazioni sono sui rendimenti con i costi, nei giorni in comune; quella con la miscela è la stessa dell'esame (-0.01 per la 67b, soglia 0,3). La correlazione fra la 67b e la 67: 0.80. Controllo: la prova 67 ricalcolata in questo lancio contro la serie salvata `P067_sconto_fondi_chiusi`: 2245 giorni in comune su 2245, differenza massima di un giorno 0.00e+00.

* **Anno per anno, la prova 67 ricalcolata** (con i costi): 2016: +2.2% 2017: +2.8% 2018: +1.8% 2019: +5.0% 2020: +5.3% 2021: +3.2% 2022: +7.0% 2023: +6.5% 2024: +7.8%.
* **2020**: la 67b -0.3% (Sharpe oltre i contanti -0.08, perdita massima -4.9%); la 67 +5.3% (0.86, -4.5%); lo SPY +18.3% (0.66).
* **2022**: la 67b +5.5% (Sharpe oltre i contanti 1.43, perdita massima -1.0%); la 67 +7.0% (1.83, -1.0%); lo SPY -18.2% (-0.79).
* **I costi pagati** (dollari, capitale 100,000): i fondi: commissioni 2,494, scarto e slittamento 2,806 (scambiato 3,099,325); PCEF: commissioni 167, scarto e slittamento 348, prestito 4,234 (scambiato 525,479); lo SPY: commissioni 108, scarto e slittamento 95, prestito 608 (scambiato 315,180); in tutto commissioni 2,769, scarto e slittamento 3,249, prestiti 4,842; interessi dei contanti 20,195. **In rendimento 1.18% l'anno** (la prova 67: 1.09%); con i costi doppi prestiti 9,195, commissioni 5,414, scarto e slittamento 6,161.

## Esito

* **Da sola: bocciata.**
* **Per entrare nella miscela: non entra.**

Nessuno dei due esami passa: il periodo chiuso non si apre.

Nel conto: 2 prove (la strategia da sola e la miscela con lei), 163 in tutto.
