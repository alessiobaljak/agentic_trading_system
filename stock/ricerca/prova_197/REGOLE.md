# Prova 197: la strategia della notte con meno titoli e le spese vere (regole scritte il 26/12/2026, prima del calcolo)

## Idea
La commissione delle aste è per azione, quindi costa una quota fissa del capitale girato, non importa quanti titoli si tengono (misura 193: circa 12 punti l'anno). Per coprirla serve più guadagno **per posizione**. Il modello mette in fila i titoli: i primi 10 per lato sono quelli in cui è più sicuro, il 25° molto meno. Tenerne 10 invece di 25 lascia le spese uguali e alza il guadagno per posizione.
**Chi paga**: come nella 176, chi ha fretta alla chiusura. **Cosa può andare storto**: meno titoli vuol dire notti più storte e più peso ai singoli casi.

## Cosa è già stato visto (detto prima)
Il 24/12 `prova_176/conto_vero.py` ha già calcolato la V2 con 10 per lato, senza commissione né scarto e con gli elenchi di prima: 62,6% l'anno e −8,3% nel 2018-2024, 40,6% e −14,1% nel 2025-2026 (10.000 $). La scelta di 10 nasce anche da quei numeri: **i due periodi non confermano niente**, e lo sconto conta 6 versioni (le 4 di qui più 10 e 25 per lato già viste). Mai calcolati: gli elenchi completi con il prezzo peggiore, la commissione, 15 e 5 per lato.

## Conto
Come la 193: elenchi completi, prezzo peggiore, azioni intere, 30.000 $, leva 1, 0,0043 $ per azione per lato, 0,01% per lato di scarto, prestito 3%, tassa SEC, contanti.

## Versioni: 4
| Versione | Titoli per lato | Punteggio |
|---|---|---|
| **V0 fissata** | 10 | quello della 176 |
| V1 | 10 | tolta la commissione (come la V0 della 194) |
| V2 | 15 | quello della 176 |
| V3 | 5 | quello della 176 |

## Lettura della V0 (tutte)
1. Nel 2018-2024 **e** nel 2025-2026 rende più dello SPY degli stessi giorni con discesa non superiore.
2. Togliendo il 2020 e il 2021 rende ancora più dello SPY degli stessi giorni.
3. Meglio della 176 con commissione (25 per lato): t della differenza notte per notte almeno 2 nel 2018-2024 e differenza positiva nel 2025-2026.
4. Sopra lo SPY in almeno 4 anni su 7.
5. Probabilità di battere lo SPY almeno 0,80 con lo sconto per 6 versioni, due numeri come nella 194, 2018-2024.
6. **Non vive di pochi casi**: togliendo le 10 notti migliori del 2018-2024 rende ancora più dello SPY con tutti i suoi giorni; nessun titolo vale da solo più del 10% del guadagno; notte peggiore non oltre −10%.
7. **Punteggio rimescolato** (200 giri, seme 197): i punteggi si scambiano a caso fra i titoli dello stesso giorno. Le condizioni 1, 2 e 4 insieme passano al massimo 10 volte, e la V0 supera il 95° centile.
V1-V3 si riportano con le stesse righe (la 7 solo per la V0) e non sostituiscono la V0.

## Accanto, senza peso
* Con 0,02% e 0,03% di scarto per lato; con 100.000 $.
* **Il piano gratuito di Alpaca, 10.000 $**: niente commissione, entrata alle 15:58 con 0,044% di mezzo scarto (misura del 25/12), uscita con ordine in coda prima dell'apertura. Due casi, perché le fonti si contraddicono: (a) eseguito al prezzo ufficiale d'apertura (esempio del Nasdaq in https://docs.alpaca.markets/us/docs/orders-at-alpaca); (b) eseguito al primo denaro o lettera dopo l'apertura (personale di Alpaca, 6/3/2024, https://forum.alpaca.markets/t/frustration-with-the-execution-of-pre-market-orders/13787), contato 0,18% per lato d'uscita.

## Dopo
Se passa: backtest-auditor senza motivazioni; con il suo PASS entra nel paper **accanto** alla 176 con la stessa lettura in avanti. Se non passa: chiusa, e non si provano altri numeri di titoli.

## Stima (non misura)
35% l'anno nel 2018-2024 e 20% nel 2025-2026 dopo le spese; probabilità di passare tutte **0,35**.
