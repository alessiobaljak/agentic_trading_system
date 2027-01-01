# Prova 010 — La rottura dell'area di rumore in giornata, su 28 coppie (si segue il movimento)

Scritta il 1° gennaio 2027 (giro delle 12:05 UTC), prima di ogni calcolo. Idea del proprietario: «di tutti i pair possibile tra le varie valute a fare proprio trading candele, proprio pure day trading?». Regola di pietra: strategia indipendente, si vede prima il 2016-2024.

## Perché dovrebbe funzionare
* Zarattini, Aziz e Barbon, «Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)», 2024 (SSRN 4824172): finché il prezzo resta dentro il movimento normale per quell'ora è rumore; quando ne esce, c'è uno squilibrio che tende a continuare fino a sera. Scritto su un fondo azionario, **non sulle valute**.
* Motivo proprio delle valute: chi deve cambiare molta moneta in un giorno (importatori, fondi che si coprono, banche per i clienti) spezza l'ordine lungo le ore, e gli ordini di protezione oltre i livelli si eseguono a catena (Osler, «price cascades»; Evans e Lyons 2002 sul flusso degli ordini).
* Chi paga: chi è costretto a scambiare più tardi nella giornata e chi vende liquidità contro il flusso.
* Limite onesto: Neely e Weller, «Intraday technical trading in the foreign exchange market» (2003), con regole tecniche in giornata sui cambi non trovano guadagno dopo le spese.

## Dati
Prezzi a un minuto 2016-2024 (`dati.py`, già sul disco). Niente volume (il prezzo medio del giorno sostituisce il prezzo pesato per il volume dello studio).

## Universo (deciso ora)
`coppie.PRINCIPALI + coppie.INCROCI`: 28 coppie fra otto valute (USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD). La regola si giudica **su tutto il gruppo**. Accanto, senza decidere, il risultato di ogni coppia da sola (il proprietario vuole vederle tutte); nessuna coppia si sceglie dopo.

## La candela e il segnale
Candele di **30 minuti**. La giornata comincia alle **07:00 di Londra** e finisce alle **16:00 di New York** (ore legali di ciascuna città). Prezzo di controllo = ultimo prezzo prima di ogni :00 e :30, noto alla fine della candela.
* `apertura` = primo prezzo dalle 07:00 di Londra; `chiusura di ieri` = ultimo prezzo prima delle 16:00 di New York del giorno prima.
* `sigma(ora)` = media, sui 14 giorni precedenti (almeno 10 validi), di |prezzo alla stessa ora di Londra / apertura di quel giorno − 1|.
* `banda alta` = massimo(apertura, chiusura di ieri) × (1 + k·sigma); `banda bassa` = minimo(apertura, chiusura di ieri) × (1 − k·sigma). k = 1.

## Entrata e uscita (versione A)
* Controlli alle :00 e :30 dalle 08:00 di Londra alle 15:30 di New York. Se il prezzo di controllo è sopra la banda alta: si compra; sotto la banda bassa: si vende. Entrata all'apertura del minuto dopo.
* **Una sola entrata al giorno per coppia** (la prima).
* **Protezione**: ai controlli successivi si esce se, per un acquisto, il prezzo è sotto il maggiore fra la banda alta di quell'ora e il prezzo medio della giornata dalle 07:00 (media semplice dei minuti); specchio per le vendite. Uscita al minuto dopo. Non ci sono ordini dentro la candela, né obiettivo: il caso «stop e obiettivo nello stesso minuto» non esiste.
* **Fine giornata**: tutto chiuso alle 16:00 di New York. Mai la notte: nessun interesse.
* **Prezzo mancante**: manca l'apertura entro le 07:15, la chiusura di ieri o il prezzo di controllo o di entrata (oltre 5 minuti): niente entrata a quel controllo; manca l'uscita: primo prezzo dopo. Si contano i salti.

## Quote e leva
Ogni posizione vale **0,15 volte il conto** in dollari (valuta seconda convertita con il cambio del giorno prima, `dati.in_dollari`). Al massimo 28 posizioni = 4,2 volte. Ogni valuta sta in 7 coppie: esposizione netta al massimo 1,05 volte il conto per valuta; si scrive il massimo raggiunto.

## Spese
`spese.differenza` intera per giro (metà al valore dell'entrata, metà all'uscita), `spese.scarto` (0,002%) su ogni ordine; **per 3** per gli ordini nei primi 5 minuti dopo le 07:00 e le 09:30 di Londra, le 08:30 e le 10:00 di New York e le 14:00 di New York (tutti i giorni).

## Versioni (al massimo tre; fissata la A)
* **A (fissata)**: k = 1, una entrata al giorno.
* **B**: k = 1,5, una entrata al giorno.
* **C**: k = 1, come nello studio: dopo l'uscita si può rientrare, e si può girare dall'altra parte, a ogni controllo.

## Conto a mente
Casi contati con k = 1 (senza rendimenti): **circa 5.520 coppie-giorno l'anno** (da 5.020 a 5.830). Spesa media di un giro circa 0,028% del valore: 5.520 × 0,15 × 0,028% = **circa 23% del conto di spese l'anno**. Lo studio non ha un numero per le valute: **ipotesi**, con un guadagno lordo medio di 0,040% a operazione il netto è 0,012% × 0,15 × 5.520 = circa **+10% l'anno**; sotto 0,028% si perde, e tanto.
Come può chiudere ogni anno in guadagno: solo se in 28 coppie le giornate di tendenza ripagano ogni anno le molte rotture false più 23 punti di spese.

## L'esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie del gruppo, contando le tre versioni (`esame.py`). Serie: un numero per ogni giorno di `calendario()`, 0 nei giorni fermi. Accanto, senza decidere: ogni coppia da sola; quota di guadagno per valuta; lordo prima delle spese; differenza doppia; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è fuori dai dati).

## 2025-2026 (solo se passa esame e revisore)
Stesso codice, versione A, stesse 28 coppie: netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Lordo medio sotto le spese; un anno in perdita; guadagno che viene da una valuta sola o da pochi giorni; differenza fra minuto del segnale ed entrata non rispettata (sguardo avanti: `sigma` usa solo giorni precedenti).

## Parenti
Crypto 321 (area di rumore su Bitcoin ed Ether) e azioni 89 (sullo SPY): stesso studio, altro mercato; qui la domanda è se il flusso spezzato e gli ordini di protezione delle valute bastano a pagare le spese. Prova 5 del forex (giorni di movimento anomalo, ordini a stop): lì soglia sul movimento del giorno, qui soglia che dipende dall'ora e candele di 30 minuti.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* **La differenza si paga una volta sola per giro, dentro i prezzi** (i prezzi del file sono di vendita). Chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`; chi compra con un ordine a un livello paga il livello quando il prezzo d'acquisto, `prezzo × (1 + differenza)`, ci arriva. Quando la spesa va per 3, si aggiungono altre due differenze e due scarti a quell'ordine.
* Lo stop di chi ha comprato scatta sul prezzo di vendita; quello di chi ha venduto sul prezzo d'acquisto. Se il minuto apre già oltre, si esce all'apertura.
* Il guadagno si riporta in dollari con il cambio del giorno prima.
* Il prezzo di controllo, le bande e il prezzo medio sono tutti prezzi di vendita.
* Accanto, per tutte e 28 le coppie, in `per_coppia.csv`: operazioni, guadagno prima e dopo le spese, anni in perdita, t. Informa, non decide.

## Tutte le 48 coppie (il proprietario, 1° gennaio 2027, prima di ogni calcolo: «Sterlina dollaro era un esempio ti ho detto di usare tutti i tipi di pair e monete»)
Il calcolo del gruppo di prima era appena partito ed è stato fermato: nessun file, nessun risultato. Si calcolano **tutte le 48 coppie** di `coppie.TUTTE`, con la versione A e le sue spese vere, e si fanno tre letture, tutte decise adesso:
1. **Gruppo delle 28** (principali e incroci): decide la prova, con le tre versioni, come scritto sopra.
2. **Gruppo delle altre 20** (scandinave, emergenti, Singapore, Hong Kong, corona danese, rand-yen): esame suo, versione A, stesse quote per coppia.
3. **Ogni coppia da sola**, versione A, con una posizione pari a 1 volta il conto: esame intero per ognuna delle 48, ma nella probabilità si contano **tutte le 48** (`sharpe_versioni` = gli Sharpe delle 48 coppie), perché provandone tante qualcuna va bene per caso. Una coppia che passa così va dal revisore come le altre; una che va bene ma non passa resta un numero nella tabella.
Una coppia senza operazioni si scrive lo stesso. In `per_coppia.csv`, per tutte e 48: operazioni, guadagno medio prima e dopo le spese, rendimento l'anno, discesa, anni in perdita, t, probabilità, passa o no.
Le altre 20 a 0,15 per coppia arrivano al massimo a 3 volte il conto.
