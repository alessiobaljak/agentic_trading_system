# Prova 361: risultati (2 gennaio 2027)

**Esito: non passa. Vale solo la condizione 1. L'originale resta com'è, niente periodo chiuso.** La misura dentro la giornata (V0) rende meno e scende di più dell'originale.

Periodo 5 febbraio 2016 - 31 dicembre 2024, 2.241 giorni, 10.000 $, asta di chiusura con commissione per azione e tasse, quote intere. Numeri da `tabella.csv`, `condizioni.json`, `esami.json`, `contro.json`, `diversi.json`, `condizione5.json`, `lungo.json`.

## V0 contro l'originale e lo SPY
| Riga | Guadagno l'anno | Discesa peggiore | Sharpe oltre i contanti | Mesi in guadagno su 100 | Anni col conto in perdita | Anni in perdita oltre gli interessi |
|---|---|---|---|---|---|---|
| **V0, soldi fermi a zero** | 16,49% | −22,2% | 1,02 | 70 | 2022 | 2018, 2022 |
| V0, soldi fermi che rendono | 16,74% | −22,0% | 1,04 | 70 | 2022 | 2018, 2022 |
| Originale, zero | 18,00% | −16,6% | 1,16 | 71 | 2018 | 2018, 2022 |
| Originale, rendono | 18,45% | −16,4% | 1,19 | 71 | 2018 | 2018, 2022 |
| SPY (senza spese) | 15,37% | −33,7% | 0,78 | 73 | 2018, 2022 | 2018, 2022 |
| V1 (21 sedute), zero / rendono | 11,60% / 11,91% | −24,2% / −24,1% | 0,67 / 0,69 | 70 / 71 | 2018, 2022 | 2018, 2022 |
| V2 (dati giornalieri), zero / rendono | 13,86% / 14,13% | −27,0% / −26,8% | 0,87 / 0,89 | 70 | 2018, 2022 / 2022 | 2018, 2022 |

La riga con i soldi fermi che rendono non cambia nessun esito.

## Le sei condizioni (V0)
1. **Contro lo SPY: sì.** 16,49% contro 15,37%, discesa −22,2% contro −33,7%.
2. **Meglio dell'originale: no.** 16,49% contro 18,00%; Sharpe 1,02 contro 1,16; discesa −22,2% contro −16,6%.
3. **Probabilità: no.** Contro l'originale 0,33 (Sharpe sopra) e 0,10 (differenza); contro lo SPY 0,77 e 0,34. Con i soldi fermi a zero: 0,34 / 0,11 e 0,76 / 0,32.
4. **Esame intero: no.** Anni in perdita 2022 (con il guadagno composto anche 2018). t 3,09 con i giorni veri (3,43 con 2.760 giorni efficaci); probabilità con lo sconto 0,996.
5. **Contro il caso: no.** 72 scorrimenti su 1.000 rendono quanto V0 o di più (al massimo 50); mediana 13,4%, massimo 19,5%, V0 16,5%.
6. **Non un anno solo: no.** Vantaggio sull'originale più grande nel 2019 (4,8 punti); senza, 15,23% contro 17,49% (e anche con tutti gli anni V0 è sotto).

## Anno per anno (soldi fermi a zero, %)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V0 | 15,1 | 21,6 | 1,5 | 26,9 | 31,9 | 27,5 | −13,7 | 26,4 | 17,4 |
| Originale | 16,2 | 19,3 | −3,2 | 22,1 | 32,3 | 26,1 | 0,5 | 24,8 | 27,1 |
| SPY | 19,2 | 21,7 | −4,6 | 31,2 | 18,3 | 28,7 | −18,2 | 26,2 | 24,9 |

## I giorni che cambiano
V0 è diverso dall'originale in 217 giorni su 2.241. Nei 161 in cui è dentro solo V0 lo SPY fa in tutto −8,6% (somma dei giorni; −16,4% nel 2022, −6,4% nel 2024); nei 56 in cui è dentro solo l'originale fa +2,8%. V0 sta più dentro (89 giorni su 100 contro 84) e cambia meno (11 volte l'anno contro 17). La misura meno rumorosa dà in quei giorni un segnale peggiore.

## Accanto, senza decidere
* **Quote e spese**: investito quando dentro 99%; spese di V0 circa 5 $ l'anno (originale 9 $). Con 0,02% di scarto per lato: V0 16,23%, originale 17,67%.
* **Ordine un giorno dopo (t+2)**: V0 17,14% e −24,5%; originale 15,60% e −23,3%; V2 17,37%. Un giorno di spostamento muove i risultati di 1-3,5 punti, quanto o più della differenza fra le versioni: sono differenze piccole rispetto al rumore.
* **V2 sul periodo lungo 2008-2024** (solo informazione): 12,08% e −30,9% contro 13,74% e −28,2% dell'originale (SPY 10,60% e −52,3%).

## Parità e controlli
* Originale rifatto contro `prova_034`: 4.279 giorni, differenza 1e-16; conto a quote senza spese uguale a posizione × rendimento (1e-16).
* Barre: 2.264 sedute su 2.264, 18 mezze sedute, mediana 390 barre. Sei giorni con differenza oltre 0,3% fra ultimo prezzo al minuto e chiusura giornaliera: due dividendi che Alpaca non ha (18/3/2016, 15/6/2018) e quattro di marzo 2020.
* Nessun dato dopo il 31/12/2024; nessun VIX mancante; nessuna richiesta di rete nel codice della prova.

## Problemi
* Bloccanti: nessuno. Alti: nessuno.
* Da sapere (medio): anche l'originale, oltre gli interessi e col guadagno composto, ha due anni in perdita dal 2016 (2018 e 2022: nel 2022 fa +0,5% senza interessi, meno dei buoni del Tesoro); `../../paper/CONFRONTO_SPY.md` conta solo il conto sceso e segna il 2018.

## Limiti
Quote calcolate sulla chiusura, che al momento di mandare l'ordine d'asta non si conosce ancora; l'originale è stato scelto fra 18 varianti su questi anni e le versioni nuove no, quindi il confronto lo favorisce.
