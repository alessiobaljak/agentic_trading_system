# G1 e F5 quando il mercato scende e quando sale (4 dicembre 2026, domanda del proprietario)

Domanda: «sono sempre convinto che performano molto quando il mercato cala come ieri e non quando sale». Settimane della ricerca
(stesso motore del paper, costi veri) divise secondo il Bitcoin della settimana e secondo la media delle monete; script
`g1_f5_mercato_su_giu.py` (solo lettura). In fondo i giorni in avanti del paper di G1 (`ops/results/0802`) contro il Bitcoin del
giorno (candele giornaliere di Binance).

## 57 G1: 300 settimane (dal giorno 18631 al 20724)
correlazione con il Bitcoin -0.10, con la media delle monete -0.12; beta sul Bitcoin -0.046
| mercato (Bitcoin nella settimana) | settimane | media della strategia a settimana | settimane positive | media del Bitcoin |
|---|---|---|---|---|
| giù più del 5% | 59 | +1.94% | 69% | -10.09% |
| giù fra 0 e 5% | 89 | +0.85% | 56% | -2.14% |
| su fra 0 e 5% | 83 | +0.62% | 54% | +2.44% |
| su più del 5% | 69 | +1.03% | 61% | +11.32% |
| tutte le settimane giù | 148 | +1.28% | 61% | -5.31% |
| tutte le settimane su | 152 | +0.80% | 57% | +6.47% |
| mercato (media delle monete nella settimana) | settimane | media della strategia a settimana | settimane positive | media delle monete |
|---|---|---|---|---|
| giù più del 5% | 84 | +1.89% | 71% | -12.60% |
| giù fra 0 e 5% | 52 | +1.15% | 56% | -2.55% |
| su fra 0 e 5% | 66 | +0.20% | 52% | +2.20% |
| su più del 5% | 98 | +0.82% | 56% | +12.88% |

## 24 F5: 302 settimane (dal giorno 18631 al 20738)
correlazione con il Bitcoin -0.09, con la media delle monete -0.14; beta sul Bitcoin -0.043
| mercato (Bitcoin nella settimana) | settimane | media della strategia a settimana | settimane positive | media del Bitcoin |
|---|---|---|---|---|
| giù più del 5% | 59 | +2.16% | 78% | -10.09% |
| giù fra 0 e 5% | 90 | +0.77% | 56% | -2.17% |
| su fra 0 e 5% | 84 | +0.80% | 55% | +2.42% |
| su più del 5% | 69 | +1.00% | 62% | +11.32% |
| tutte le settimane giù | 149 | +1.32% | 64% | -5.31% |
| tutte le settimane su | 153 | +0.89% | 58% | +6.43% |
| mercato (media delle monete nella settimana) | settimane | media della strategia a settimana | settimane positive | media delle monete |
|---|---|---|---|---|
| giù più del 5% | 86 | +2.06% | 76% | -12.45% |
| giù fra 0 e 5% | 52 | +0.92% | 62% | -2.55% |
| su fra 0 e 5% | 66 | +0.47% | 44% | +2.20% |
| su più del 5% | 98 | +0.78% | 60% | +12.88% |

## In avanti: paper di G1, 13 giorni interi dal 20 novembre al 2 dicembre
Correlazione giornaliera con il Bitcoin −0,51. Nei 6 giorni con il Bitcoin giù G1 ha fatto in media +0,86%; nei 7 giorni su −0,81%.
Il 3 dicembre il Bitcoin ha perso il 10,3%; il paper di G1 alle 08:39 di quel giorno segnava +1,67% (giorno non ancora chiuso).

## In breve
Sul passato G1 e F5 guadagnano in tutti e due i casi, ma di più quando il mercato scende: nelle settimane con il Bitcoin giù di oltre
il 5% G1 fa in media +1,94% (69% delle settimane positive) e F5 +2,16% (78%); nelle settimane con il Bitcoin su di oltre il 5% G1 fa
+1,03% e F5 +1,00%. Il legame con il mercato è debole sul passato (correlazione settimanale −0,10 e −0,09), più forte nei 13 giorni in
avanti (−0,51): troppo pochi per dire che è cambiato qualcosa.
