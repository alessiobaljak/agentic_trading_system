# Misura 198: la notte sul piano gratuito di Alpaca (26/12/2026). **Con le quotazioni del mattino perde; con il prezzo ufficiale d'apertura guadagna**
Regole: `REGOLE.md`, scritte prima dello scarico. 90 notti a caso (10 l'anno, 2018-2026), 2.063 titoli-notte, quotazioni di tutta la borsa; 4 senza asta, 2-54 senza quotazione valida secondo il momento.

## Quanto costa davvero, in percentuale del prezzo (V0 della 197, 10 titoli per lato)
| Momento | Media ± errore | Metà dei casi sotto | Comprati | Venduti |
|---|---|---|---|---|
| Entrata alle 15:58 contro l'asta di chiusura | **0,029 ± 0,007** | 0,027 | 0,010 | 0,051 |
| Uscita 0,3 secondi dopo le 9:30 contro l'asta d'apertura | 0,549 ± 0,028 | 0,263 | 0,466 | 0,635 |
| Uscita 0,3 secondi dopo l'asta di quel titolo | **0,351 ± 0,017** | 0,188 | 0,270 | 0,438 |
| Uscita un minuto dopo l'asta | 0,281 ± 0,030 | 0,243 | 0,296 | 0,294 |

Per anno l'uscita dopo l'asta costa fra 0,30% (2020) e 0,42% (2019): non è un problema di un solo periodo. La stima usata nella 197 (0,18%) era troppo bassa.

## Il conto (10.000 $, nessuna commissione)
| | 2018-2024 l'anno | discesa | 2025-2026 l'anno | discesa |
|---|---|---|---|---|
| SPY | 13,5% | −33,8% | 11,9% | −18,8% |
| V0, uscita al **prezzo ufficiale d'apertura** | **47,3%** | −11,1% | **29,2%** | −14,9% |
| V0, uscita alle quotazioni dopo l'asta | −36,0% | −95,7% | −43,3% | −68,2% |
| la stessa con metà del costo | 0,6% | −44,2% | −11,4% | −29,8% |
| V0, uscita un minuto dopo, metà del costo | 9,4% | −33,2% | −3,8% | −21,3% |

## Aggiunta del 28/12/2026: cosa dice la regola scritta di Alpaca
Letta per intero la documentazione degli ordini (https://docs.alpaca.markets/us/docs/orders-at-alpaca, sezione «Order Handling Standards at Alpaca Securities LLC»): «Market and limit order orders are protected on the primary exchange opening print. We do not necessarily route retail orders to the exchange, but will route orders to market makers who will route orders on your behalf to the primary market opening auction. [...] Any market orders received before 9:28 will be filled at the Nasdaq Official Opening Price.» È la regola generale dell'intermediario, non un esempio: **il caso giusto è, con buona probabilità, «prezzo ufficiale»** (prima riga in grassetto della tabella). Resta contro il messaggio del personale sul forum (6/3/2024), più vecchio e informale. La prova definitiva è solo un ordine vero.

## Lettura fissata: il piano gratuito **non è una strada** se l'uscita avviene alle quotazioni
Neanche dimezzando i costi. Resta solo il caso «prezzo ufficiale», che le pagine di Alpaca dicono in un punto (esempio Nasdaq nella documentazione) e negano in un altro (personale nel forum, 6/3/2024). **Una risposta scritta dell'assistenza decide fra +47% e −36%.**

## Cosa abbiamo capito
* Entrare non è il problema: alle 15:58 si paga 0,03%, anche senza le aste.
* Uscire al mattino è tutto il problema: nei primi secondi la forbice di questi titoli è di mezzo punto percentuale.
* Il conto demo, che esegue alle quotazioni, non può far vedere questa strategia: perderebbe anche se quella vera guadagnasse.

## Limiti
* Conto con il costo medio uguale per tutti, non titolo per titolo. Il «prezzo ufficiale» non è mai stato provato con un ordine vero. I limiti della 197 (titoli venduti difficili da prestare, pochi anni buoni) valgono anche qui.
Numeri: `risultati/costi.csv`, `costi_per_anno.csv`, `conto.csv`, `righe.csv.gz`; codice `misura.py`.
