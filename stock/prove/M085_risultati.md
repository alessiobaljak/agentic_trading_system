# Misura 85 — la miscela con la leva: risultati

Calcolato da `python -m stock.prove.m085` il 2026-12-04 02:40 UTC con le regole di `M085_miscela_con_la_leva.md` (committate prima). La serie `serie/P025_miscela.csv` (con i costi, contanti a zero) dal 2016-11-01 al 2024-12-31 (2054 giorni di borsa; la chiusura prima è del 2016-10-31); lo SPY rettificato di Yahoo sugli stessi giorni; il DTB3 di FRED (dal 1954-01-04 al 2026-12-02). Prestito: DTB3 del giorno prima più l'1,5% l'anno, diviso 360, per i giorni di calendario dalla chiusura prima, ogni giorno su tutto (L − 1). È una misura: nessun esame, nessuna serie nel conto, nessuna decisione.

* Il prestito al DTB3 più l'1,5% è costato in media il **3.69% l'anno** per dollaro preso in prestito (il DTB3 da solo 2.17%); al 6% fisso il 6.09% (il 6% diviso 360 per i giorni di calendario).
* Giorni con la miscela a rendimento esattamente zero (tutta in contanti): 0.0%. Il prestito su tutto (L − 1) si paga ogni giorno anche quando solo una parte della miscela è investita.

## La misura (L = 1 è la miscela com'è)

| | L = 1 | L = 1,25 | L = 1,5 | Tenere lo SPY |
|---|---|---|---|---|
| Guadagno totale | +139.4% | +172.4% | +208.3% | +216.7% |
| Guadagno all'anno | +11.28% | +13.06% | +14.78% | +15.16% |
| Volatilità all'anno | 10.4% | 13.0% | 15.6% | 18.2% |
| **Sharpe oltre i contanti** | **0.87** | **0.84** | **0.82** | **0.75** |
| **Perdita massima dal picco** | **-14.6%** | **-18.0%** | **-21.7%** | **-33.7%** |
| Quanto è durata | 129 giorni di borsa (dal 2020-02-19, fino al 2020-08-21) | 130 giorni di borsa (dal 2020-02-19, fino al 2020-08-24) | 389 giorni di borsa (dal 2021-12-27, fino al 2023-07-17) | 120 giorni di borsa (dal 2020-02-19, fino al 2020-08-10) |
| Il periodo più lungo sotto il picco | 368 giorni di borsa (dal 2021-12-27, fino al 2023-06-14) | 387 giorni di borsa (dal 2021-12-27, fino al 2023-07-13) | 389 giorni di borsa (dal 2021-12-27, fino al 2023-07-17) | 489 giorni di borsa (dal 2022-01-03, fino al 2023-12-13) |
| Anno peggiore | -12.4% (2022) | -16.1% (2022) | -19.8% (2022) | -18.2% (2022) |
| Mese peggiore | -6.2% (2022-04) | -7.7% (2022-04) | -9.3% (2022-04) | -12.5% (2020-03) |
| Anni in cui batte lo SPY | 2 su 9 | 4 su 9 | 4 su 9 | — |
| 2020: guadagno dell'anno | +13.7% | +16.5% | +19.3% | +18.3% |
| 2020: perdita massima dentro l'anno | -14.6% | -18.0% | -21.3% | -33.7% |
| 2022: guadagno dell'anno | -12.4% | -16.1% | -19.8% | -18.2% |
| 2022: perdita massima dentro l'anno | -13.7% | -17.7% | -21.6% | -24.5% |
| **Valore finale di 100'000 dollari** | **239'449** | **272'440** | **308'252** | **316'658** |

## Da leggere accanto: la leva 2 e il prestito al 6% fisso

| | L = 2, DTB3 + 1,5% | L = 1,25, 6% fisso | L = 1,5, 6% fisso | L = 2, 6% fisso | Tenere lo SPY |
|---|---|---|---|---|---|
| Guadagno totale | +288.0% | +159.4% | +179.5% | +219.1% | +216.7% |
| Guadagno all'anno | +18.06% | +12.38% | +13.41% | +15.26% | +15.16% |
| Volatilità all'anno | 20.8% | 13.0% | 15.6% | 20.8% | 18.2% |
| **Sharpe oltre i contanti** | **0.80** | **0.80** | **0.75** | **0.68** | **0.75** |
| **Perdita massima dal picco** | **-29.1%** | **-18.3%** | **-22.8%** | **-31.3%** | **-33.7%** |
| Quanto è durata | 498 giorni di borsa (dal 2021-12-27, fino al 2023-12-19) | 387 giorni di borsa (dal 2021-12-27, fino al 2023-07-13) | 518 giorni di borsa (dal 2021-11-19, fino al 2023-12-13) | 542 giorni di borsa (dal 2021-11-19, fino al 2024-01-19) | 120 giorni di borsa (dal 2020-02-19, fino al 2020-08-10) |
| Il periodo più lungo sotto il picco | 498 giorni di borsa (dal 2021-12-27, fino al 2023-12-19) | 387 giorni di borsa (dal 2021-12-27, fino al 2023-07-13) | 518 giorni di borsa (dal 2021-11-19, fino al 2023-12-13) | 542 giorni di borsa (dal 2021-11-19, fino al 2024-01-19) | 489 giorni di borsa (dal 2022-01-03, fino al 2023-12-13) |
| Anno peggiore | -26.9% (2022) | -16.7% (2022) | -20.8% (2022) | -28.7% (2022) | -18.2% (2022) |
| Mese peggiore | -12.3% (2022-04) | -7.8% (2022-04) | -9.4% (2022-04) | -12.6% (2022-04) | -12.5% (2020-03) |
| Anni in cui batte lo SPY | 6 su 9 | 4 su 9 | 3 su 9 | 4 su 9 | — |
| 2020: guadagno dell'anno | +24.6% | +15.3% | +16.8% | +19.5% | +18.3% |
| 2020: perdita massima dentro l'anno | -27.6% | -18.0% | -21.4% | -27.9% | -33.7% |
| 2022: guadagno dell'anno | -26.9% | -16.7% | -20.8% | -28.7% | -18.2% |
| 2022: perdita massima dentro l'anno | -29.0% | -18.2% | -22.6% | -30.7% | -24.5% |
| **Valore finale di 100'000 dollari** | **388'048** | **259'427** | **279'509** | **319'055** | **316'658** |

## Anno per anno

| Anno | L = 1 | L = 1,25 | L = 1,5 | L = 2, DTB3 + 1,5% | L = 1,25, 6% fisso | L = 1,5, 6% fisso | L = 2, 6% fisso | Tenere lo SPY |
|---|---|---|---|---|---|---|---|---|
| 2016 (da novembre) | +2.5% | +3.1% | +3.6% | +4.7% | +2.9% | +3.2% | +4.0% | +5.8% |
| 2017 | +20.0% | +24.8% | +29.7% | +40.0% | +23.7% | +27.4% | +35.1% | +21.7% |
| 2018 | +0.8% | -0.1% | -1.1% | -3.2% | -0.8% | -2.4% | -5.8% | -4.6% |
| 2019 | +16.4% | +19.6% | +22.9% | +29.5% | +18.9% | +21.4% | +26.3% | +31.2% |
| 2020 | +13.7% | +16.5% | +19.3% | +24.6% | +15.3% | +16.8% | +19.5% | +18.3% |
| 2021 | +16.4% | +20.2% | +24.0% | +31.8% | +18.8% | +21.3% | +26.0% | +28.7% |
| 2022 | -12.4% | -16.1% | -19.8% | -26.9% | -16.7% | -20.8% | -28.7% | -18.2% |
| 2023 | +22.2% | +26.2% | +30.3% | +38.6% | +26.4% | +30.7% | +39.4% | +26.2% |
| 2024 | +17.1% | +19.6% | +22.1% | +26.9% | +19.8% | +22.4% | +27.6% | +24.9% |

## Controlli

* L = 1 è la serie della prova 25: differenza massima giorno per giorno 0.0e+00. Lo Sharpe senza togliere i contanti (come la prova 25) è 1.08, lo SPY 0.87 (prova 25: 1,08 e 0,89; la prova 25 usava lo SPY di Alpaca, qui quello di Yahoo: guadagno totale dello SPY +216.7% contro +219,0%).
* Giorni di borsa dello SPY di Yahoo che non sono nella serie della miscela: nessuno.
* Da leggere, fuori dalla regola: tenere la leva costante ogni giorno chiederebbe di ritoccare la posizione di circa L·(L − 1)·|rendimento| del conto al giorno; a 2 punti base per dollaro (lo slittamento della prova 54) costerebbe L = 1,25 circa 0.01%, L = 1,5 circa 0.02%, L = 2 circa 0.05% l'anno, che la tabella non toglie.

## Le scelte dove la regola lascia spazio (la lettura più a sfavore della leva)

* **Il primo giorno.** Il prestito si paga anche sul primo rendimento della serie (dalla chiusura di borsa prima, presa dal calendario dello SPY di Yahoo): «ogni giorno su tutto (L − 1)», a sfavore.
* **La chiusura prima** è il giorno prima nella serie della miscela (controllato: sono gli stessi giorni di borsa dello SPY di Yahoo). Il DTB3 «del giorno prima» è l'ultimo pubblicato con data prima del giorno (come `p054.contanti`).
* **Il 6% fisso** si divide per 360 come il tasso della regola principale (con 365 costerebbe meno: a sfavore).
* **La perdita massima** si conta partendo dai 100'000 iniziali (il capitale del primo giorno è il primo picco: un primo giorno in perdita conta). **Quanto è durata**: dal picco al primo giorno in cui il conto torna al picco, non al punto più basso (la lettura più lunga); se non torna, fino all'ultimo giorno, e si dice.
* **L'anno peggiore** si cerca fra tutti gli anni di calendario della serie, compreso il 2016 (solo novembre e dicembre); gli anni in cui batte lo SPY si contano su tutti e 9 gli anni, 2016 compreso (l'elenco anno per anno è sotto). Il mese peggiore è il mese di calendario. Il 2020 e il 2022: il guadagno dell'anno e la perdita massima dentro l'anno, dal valore alla chiusura dell'anno prima.
* **Il guadagno all'anno** è composto sui giorni di calendario (365,25) dalla chiusura prima del primo giorno all'ultimo giorno. **La volatilità** è la deviazione dei rendimenti giornalieri per √252.
* **Lo Sharpe oltre i contanti**: la serie meno i contanti dello stesso giorno (`riesame_contanti.oltre_i_contanti`, il DTB3 del giorno prima /360, il primo giorno com'è), Sharpe annuo come la prova 35; lo stesso per lo SPY. I contanti della miscela restano a zero, come scritto nelle regole (a sfavore).
* **La leva costante ogni giorno** («L volte il rendimento della miscela» ogni giorno) vorrebbe dire ritoccare la posizione ogni giorno; quei costi non sono nella regola e non sono nella tabella (a favore della leva): sotto ce n'è una stima da leggere.

Nessuna decisione qui: la scelta della leva e del capitale del demo è del proprietario (e ogni cambio al demo passa dal revisore).
