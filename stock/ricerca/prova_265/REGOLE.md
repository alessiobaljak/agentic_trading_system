# Prova 265: la paura a breve con i titoli di Stato al posto dei contanti (regole scritte prima del calcolo, 31 dicembre 2026)

Variante di una strategia del paper (prova 50, versione B3: l'**originale**). Entra, se mai, **accanto**: l'originale resta com'è.

## Cosa cambia
L'originale tiene lo SPY se alla chiusura il VIX9D non supera il VIX, altrimenti sta in contanti. La variante, in quei giorni, tiene i **titoli di Stato a 7-10 anni (IEF)** invece dei contanti. Segnale, giorno di
attesa (deciso alla chiusura di t, ordine all'asta di chiusura di t+1) e giorni di uscita non si toccano.

## Doppioni (cercati per nome prima di scrivere: IEF, titoli di Stato, contanti, obbligazioni, rifugio, VIX9D)
Parenti, per nome: 40 e 42 (un altro segnale sulla paura, con obbligazioni o oro quando fuori), 96 e 108 (altri segnali, con titoli di Stato quando fuori), 121 e 119 (stop e leva sull'originale). Questo segnale
con un rifugio in titoli di Stato non risulta provato.

**Detto onestamente**: l'idea nasce dal piano di miglioramento, conoscendo gli anni dell'originale. La leva sull'originale è già stata calcolata (prove 119 e del secondo demo) e chi scrive l'ha vista: il
confronto si fa **alla stessa leva**, e la leva non conta come miglioramento. Chi scrive sa anche che un rifugio in titoli di Stato lunghi, in una parente, dipendeva dagli anni dei tassi in discesa: per questo
la fissata è la scadenza media.

## Le versioni (tre, tutte qui)
| Versione | Nei giorni fuori dallo SPY | Leva (su SPY e rifugio) | |
|---|---|---|---|
| **V0** | IEF | 1,5 | **fissata** |
| V1 | IEF | 1 | accanto |
| V2 | TLT (oltre 20 anni) | 1,5 | accanto |

Solo V0 decide. Perché 1,5: l'originale senza leva rende meno dello SPY con una discesa più piccola, e cambiare solo il rifugio difficilmente basta a superarlo.

## Spese (`stock/README.md`)
Commissione 0. Scarto 0,02% per lato su SPY, IEF e TLT (più severo dello zero delle aste; accanto, solo come informazione, zero). Tassa SEC 20,60 $ per milione venduto e tassa FINRA 0,000166 $ per azione
venduta (massimo 8,30 $ a ordine). Debito al 6,75% l'anno su 360 giorni, giorni di calendario, sulla parte oltre il valore del conto. Contanti al rendimento del buono del Tesoro
(`stock/ricerca/contanti.py`), per l'originale fuori dallo SPY e per il confronto «oltre gli interessi». Base 10.000 $, quote intere. Si ribilancia alla leva solo quando cambia il segnale; fra un cambio e l'altro
la leva si muove con i prezzi. Margine: a ogni chiusura il conto copre il 30% del valore dei fondi, altrimenti chiusura forzata.

## Dati e periodo
Solo file già in casa, **fino al 31 dicembre 2024**: `dati/SPY.csv`, `dati/p28_yahoo_IEF.csv`, `dati/p28_yahoo_TLT.csv`; VIX9D e VIX caricati come in `prova_050/prova.py` (`carica`, `segnale`, `su_calendario`,
importate senza modifiche). Rendimenti totali (prezzi corretti). Nessuna richiesta ad Alpaca, alla SEC o ad altri.
Controllo prima del calcolo: con contanti a zero, leva 1 e le spese della prova 50, il codice rifà la serie B3 salvata (differenza massima 1e-12, a parte l'ultimo giorno).
Esame: **4 gennaio 2016 - 31 dicembre 2024**. Accanto, solo come informazione (fuori dall'esame), dalla partenza del VIX9D al 2015.

## La lettura, scritta prima (tutte, sulla V0, 2016-2024)
1. Rende l'anno (composto, netto) **più dello SPY** degli stessi giorni, con la discesa più grande non peggiore.
2. Rende **più dell'originale alla stessa leva** (contanti nei giorni fuori, stesso codice e spese), con lo Sharpe oltre i contanti più alto del suo e la discesa al massimo 1 punto peggiore. L'originale a leva 1
   si riporta accanto.
3. **Non è un anno solo**: tolto l'anno in cui la differenza V0 meno originale è più grande, la differenza resta positiva.
4. Le due probabilità di battere lo SPY, tutte e due almeno 0,80, con `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=` delle tre versioni, `n_versioni=3`).
5. **Segnale rimescolato**: 100 giri (seme 265) con la serie dentro/fuori spostata in tondo di un numero di giorni a caso (almeno 63), stesso rifugio, spese e leva. Al massimo 5 su 100 rendono quanto la V0 o
   di più.
6. **Esame intero** con `ricerca/giudizio.py`: al massimo un anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80. Se gli anni in perdita col guadagno composto sono più di uno, non
   passa.

Si riportano anche, senza decidere: anno per anno, il 2022 da solo, quanti giorni sul rifugio e quanti cambi l'anno, il guadagno medio del rifugio nei giorni fuori, il t con i giorni efficaci limitati ai veri.

## Il periodo chiuso
Si apre solo se passano **tutte** le condizioni e il revisore scrive PASS; una volta sola, con lo stesso codice. Cosa deve succedere nel 2025-2026: la V0 rende più dello SPY degli stessi giorni con discesa non
peggiore **e** più dell'originale alla stessa leva. Solo allora va nel paper, accanto all'originale. Il segnale dell'originale nel 2025-2026 è già stato visto: non è una conferma pulita.

## Quando è fallita
Manca una sola condizione. Niente ritocchi a rifugio, leva, attesa o segnale dopo il risultato.
