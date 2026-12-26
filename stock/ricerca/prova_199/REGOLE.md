# Prova 199: la strategia della notte senza aste, uscendo al mattino con un ordine limite (regole scritte il 26/12/2026, prima dello scarico)

## Idea
La misura 198 dice che entrare alle 15:58 costa 0,03%, ma uscire a mercato al mattino costa 0,28-0,55% e mangia tutto. Chi esce **a mercato** paga la forbice; chi lascia un **ordine limite** e aspetta non la paga. Il rischio è l'altro: se il prezzo va subito contro, l'ordine non si esegue e si esce dopo, peggio. La prova misura quale dei due pesa di più.
**Perché serve**: se funziona non servono le aste, né 30.000 $, né la risposta di Alpaca, e il conto demo può farla vedere davvero (esegue gli ordini limite quando le quotazioni li toccano).
**Chi paga**: come nella 176 chi ha fretta alla chiusura; al mattino chi ha fretta all'apertura, che attraversa la forbice contro di noi.
**Perché può non funzionare**: la 188 ha misurato che il guadagno della notte si perde durante il giorno: i titoli saliti di notte tendono a scendere dopo l'apertura, cioè proprio contro l'ordine.
**Ripetizioni**: 170 (limite dentro le aste), 182 e 183 (limite di notte per prendere profitto), 122 e 188 (uscite a mercato). L'uscita con limite dopo l'apertura non è mai stata provata.

## Dati
Titoli: la V0 della 197 (10 comprati e 10 venduti, punteggio della 176, elenchi `pulita()`), 2018-2024 e 2025-2026. Per ogni notte: barre al minuto di tutta la borsa dalle 9:30 alle 15:59 del giorno dopo e ora dell'asta d'apertura (Alpaca). Forbice alle 10:30: quotazioni delle 90 notti della misura 198. Titolo senza barre quel giorno: esce al prezzo d'asta peggiorato dell'1%, e si conta.

## Regola
* Entrata: ordine a mercato alle 15:58; prezzo = asta di chiusura peggiorata dello **0,03%** (misura 198). Decisione alle 15:45.
* Uscita: ordine limite inviato al primo minuto intero dopo che l'asta del titolo è uscita, mai prima delle 9:31. Prezzo limite `L` = prezzo ufficiale d'apertura (già noto in quel momento), spostato di δ a nostro favore.
* **Eseguito** solo se una barra al minuto successiva all'invio supera `L` di almeno 0,05% (e di almeno 1 centesimo): toccare non basta. Prezzo ricevuto: `L`, mai meglio.
* Se all'ora T non è eseguito: uscita a mercato al prezzo medio della barra di T, peggiorato della mezza forbice misurata (alle 10:30 quella della misura; alle 15:58 lo 0,05%).
* 10.000 $, leva 1, azioni intere, nessuna commissione, tassa SEC, prestito 3%.

## Versioni: 4
| Versione | δ | T |
|---|---|---|
| **V0 fissata** | 0 | 10:30 |
| V1 | 0 | 15:58 |
| V2 | −0,10% (ci si accontenta di meno per uscire prima) | 10:30 |
| V3 | +0,10% | 10:30 |

## Lettura della V0 (tutte)
1. Nel 2018-2024 **e** nel 2025-2026 rende più dello SPY degli stessi giorni con discesa non superiore.
2. Senza il 2020 e il 2021 rende ancora più dello SPY.
3. Sopra lo SPY in almeno 4 anni su 7.
4. Probabilità di battere lo SPY almeno 0,80, due numeri, con lo sconto per **12 versioni** (4 di qui più le 8 contate dal revisore della 197), 2018-2024.
5. **Spese peggiori**: entrata 0,05% e mezza forbice all'uscita una volta e mezza: batte ancora lo SPY nei due periodi con discesa non superiore.
6. **Esecuzione più severa**: con 0,10% di superamento invece di 0,05% la condizione 1 regge.
7. **Lati mescolati** (200 giri, seme 199): fra i 20 titoli della notte i 10 comprati si scelgono a caso. La condizione 1 passa al massimo 10 volte e la V0 supera il 95° centile.
V1-V3 si riportano con le stesse righe (la 7 solo per la V0) e non sostituiscono la V0.

## Da riportare
Quota di ordini eseguiti e dopo quanti minuti; guadagno medio delle uscite eseguite e di quelle non eseguite rispetto al prezzo d'apertura, per comprati e venduti; quanto si perde in tutto rispetto al prezzo ufficiale.

## Dopo
Se passa: backtest-auditor senza motivazioni. Con il suo PASS si propone al proprietario di provarla sul secondo conto demo (ordini: decide il proprietario). Se non passa: chiusa, e resta solo la strada del prezzo ufficiale.

## Cosa è già stato visto
I due periodi sono già stati visti dalla famiglia: nessuna conferma da qui, solo in avanti.

## Stima (non misura)
Probabilità di passare tutte **0,20**.
