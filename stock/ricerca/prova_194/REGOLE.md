# Prova 194: la strategia della notte che sceglie i titoli al netto della commissione per azione (regole scritte il 26/12/2026, prima del calcolo)

## Da dove nasce
La misura 193 mostra che, con la commissione vera del solo piano di Alpaca che usa le aste (0,0040 $ per azione, deposito minimo 30.000 $), la 176 V2 scende da 31,5% a 19,3% l'anno nel 2018-2024 e da 22,9% a 12,4% nel 2025-2026 (SPY 13,5% e 11,9%). La commissione è per azione: su un titolo da 6 $ costa lo 0,14% a notte fra andata e ritorno, su uno da 200 $ lo 0,004%. Il modello non lo sa e sceglie molti titoli da pochi dollari.
**Idea**: togliere la commissione dal punteggio prima di scegliere. Il punteggio della 176 è già un guadagno previsto per una notte, quindi la commissione si sottrae senza nessun numero da tarare.
**Detto prima**: i due periodi della 176 sono già stati visti; questa scelta non è mai stata calcolata. Una conferma vera viene solo in avanti. Nessun nuovo addestramento: stessi punteggi.

## Conto
Come la 193: elenchi completi, prezzo peggiore, azioni intere, **30.000 $**, leva 1, 0,0043 $ per azione per lato, 0,01% per lato di scarto, prestito 3%, tassa SEC, contanti. Decisione alle 15:45 con il prezzo `P1` di quell'ora.
`c` = 2 × 0,0043 / `P1` (andata e ritorno in proporzione).

## Versioni: 4
| Versione | Scelta |
|---|---|
| **V0 fissata** | 25 comprati con `V2 − c` più alto, 25 venduti con `V2 + c` più basso (stessi divieti sui venduti della 176) |
| V1 | come V0, ma un posto si riempie solo se il guadagno previsto resta sopra zero tolte tutte le spese (commissione, scarto, tassa, prestito); i posti vuoti restano contanti |
| V2 | scelta della 176 com'è, solo fra i titoli da almeno 20 $ |
| V3 | come V0 a leva 1,5 |

## Lettura della V0 (tutte)
1. Nel 2018-2024 **e** nel 2025-2026 rende più dello SPY degli stessi giorni con discesa non superiore.
2. **Anni normali**: togliendo il 2020 e il 2021 rende ancora più dello SPY degli stessi giorni.
3. Fa meglio della 176 con commissione: t della differenza notte per notte almeno 2 nel 2018-2024, e differenza positiva nel 2025-2026.
4. Sopra lo SPY in almeno 4 anni su 7.
5. Probabilità di battere lo SPY almeno 0,80 con lo sconto per 4 versioni, due numeri (`prova_001/esame.py`: `prob_batte` e `prob_serie_differenza`, o i nomi corrispondenti), 2018-2024.
Le altre versioni si riportano con le stesse righe e non sostituiscono la V0.
Accanto, senza peso nella lettura: prezzo medio dei titoli scelti, commissione in dollari l'anno, lo stesso conto a 50.000 $ e con 0,02% di scarto.

## Dopo
Se passa: revisore senza motivazioni, poi nel paper accanto alla 176 (mai al suo posto). Se non passa: resta scritto che la strategia della notte, alle spese vere di oggi, non basta a battere lo SPY negli anni normali.

## Stima (non misura)
Recupera metà della commissione (+5 punti l'anno); probabilità di passare tutte e cinque **0,25** (la 2 è la più dura).
