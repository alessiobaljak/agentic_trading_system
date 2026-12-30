# Prova 256: il rimbalzo di fine seduta su un paniere di fondi (regole scritte prima del calcolo, 30 dicembre 2026)

Variante di una strategia del paper (il «rimbalzo del Nasdaq», prova 35, versione fissata: QQQ, soglia 0,10, uscita alla chiusura di t+2). Entra, se mai, **accanto**: l'originale resta com'è.

## Cosa cambia e perché
L'originale guarda un fondo solo e sta quasi sempre in contanti. La variante applica **la stessa regola** a più fondi, per avere più occasioni e usare di più il conto. Soglia, giorno d'entrata e giorno
d'uscita non si toccano. Cambiano: i fondi, come si divide il conto, la leva.

**Detto onestamente**: l'idea nasce dal piano di miglioramento, cioè conoscendo l'originale e i risultati della prova 35 (che ha già guardato SPY, QQQ e IWM uno per uno). Non è una strategia nuova scritta
al buio. I nove fondi di settore e DIA, con questa regola, non risultano provati.

## I fondi (scelti con un criterio meccanico, non dai risultati)
I quattro grandi indici (SPY, QQQ, IWM, DIA) e i nove fondi di settore SPDR nati nel 1998 (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY). In tutto 13. XLRE e XLC, nati dopo, restano fuori. Nessun fondo si
aggiunge o si toglie dopo il calcolo.

## La regola
* IBS(t) = (chiusura − minimo) / (massimo − minimo) del giorno t, sui prezzi non corretti (se massimo = minimo il giorno non conta).
* Segnale: IBS(t) < 0,10. Comprato all'apertura di t+1, venduto alla chiusura di t+2. Un fondo già tenuto non si ricompra.
* **Due posti.** All'apertura di t+1 ogni posto libero prende il fondo con segnale che ha l'IBS più basso (a parità, nell'ordine scritto sopra). Un posto che si libera alla chiusura di un giorno è libero
  dall'apertura del giorno dopo. I segnali senza posto si perdono.
* Ogni posto compra per **valore del conto alla chiusura di t × leva / 2**, a quote intere (conte sul prezzo non corretto; il rendimento sui prezzi corretti per dividendi e frazionamenti). Nessun ribilancio
  durante la tenuta. Base: 10.000 $.

## Le versioni (tre, tutte qui)
| Versione | Leva | |
|---|---|---|
| **V0** | 1,5 | **fissata** |
| V1 | 1 | accanto |
| V2 | 2 | accanto |

La fissata resta V0 anche se un'altra fa meglio. Solo V0 decide.

## Spese (`stock/README.md`)
Commissione 0. Scarto 0,02% per lato su tutti i fondi (più severo dello zero delle aste; lo stesso dell'originale); accanto, solo come informazione, 0,05%. Tassa SEC 20,60 $ per milione venduto e tassa FINRA
0,000166 $ per azione (massimo 8,30 $ a ordine) sulle vendite. Debito al 6,75% l'anno su 360 giorni, giorni di calendario, sulla parte comprata oltre il valore del conto, dalla chiusura di un giorno alla
seduta dopo. Contanti non usati: rendimento del buono del Tesoro (`stock/ricerca/contanti.py`), per la variante, per l'originale e per il confronto «oltre gli interessi». Margine: ogni chiusura il conto deve
coprire il 30% del valore dei fondi; sotto, chiusura forzata a quella chiusura.

## Dati e periodo
Yahoo giornaliere (apertura, massimo, minimo, chiusura, chiusura corretta) dei 13 fondi, **solo fino al 31 dicembre 2024**; SPY a rendimento totale da `dati/SPY.csv`. Nessuna richiesta ad Alpaca o alla SEC.
Controlli prima del calcolo: buchi, giorni doppi, massimo e minimo coerenti con apertura e chiusura.
Esame: **4 gennaio 2016 - 31 dicembre 2024**, conto fermo in contanti fino al primo segnale. Accanto, solo come informazione (fuori dall'esame), 2000-2015.

## La lettura, scritta prima (tutte, sulla V0, 2016-2024)
1. Rende l'anno (composto) **più dello SPY** degli stessi giorni, con la discesa più grande **non peggiore**.
2. Rende **più dell'originale** (QQQ, stesse regole, stesse spese, stessa leva 1,5, ricalcolato nella prova) e ha lo Sharpe oltre i contanti più alto del suo. L'originale a leva 1 si riporta accanto.
3. Le due probabilità di battere lo SPY, tutte e due almeno 0,80, con `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=` delle tre versioni, `n_versioni=3`): lo Sharpe sopra quello dello SPY, e la
   serie differenza con lo sconto per le 3 versioni.
4. **Segnale rimescolato**: 100 giri (seme 256) in cui, fondo per fondo e anno per anno, i giorni di segnale diventano altrettanti giorni presi a caso; stessi posti, spese e leva (a parità di posto, ordine a
   caso). Al massimo 5 giri su 100 rendono l'anno quanto la V0 o di più.
5. **Esame intero** con `ricerca/giudizio.py`: al massimo un anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80.

Si riportano anche, senza decidere: gli anni col guadagno composto (se gli anni col composto in perdita sono più di uno, la prova **non passa**), il t con i giorni efficaci limitati ai giorni veri, il numero
di operazioni, i giorni con 0, 1 e 2 posti occupati, il rendimento senza i 5 giorni migliori, marzo 2020 da solo.

## Il periodo chiuso
Si apre solo se passano **tutte** le cinque condizioni e il revisore scrive PASS; una volta sola, con lo stesso codice. Cosa deve succedere nel 2025-2026: la V0 rende più dello SPY degli stessi giorni con
discesa non peggiore **e** rende più dell'originale alla stessa leva. Solo allora va nel paper, accanto all'originale. Il periodo del QQQ con questa regola è già stato visto una volta con il paper
dell'originale: per quel pezzo non è una conferma pulita, e il revisore controlla se altri dei 13 fondi sono stati visti.

## Quando è fallita
Manca una sola delle cinque condizioni. Niente ritocchi a fondi, soglia, posti o leva dopo il risultato.
