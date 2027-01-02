# Prova 047: la rottura del campo della notte all'apertura di Londra, seguita

Scritta il 2 gennaio 2027, prima di ogni calcolo. Area forex. Sviluppo: solo 2016-2024.

## Perché dovrebbe funzionare
Fra mezzanotte e le 8 di Londra (le ore di Tokyo) il prezzo delle coppie europee resta in un campo stretto. Appena sopra e sotto si accumulano gli ordini di protezione
e di ingresso di chi ha scambiato di notte. Alle 8 arrivano le banche e le imprese europee, che devono convertire: quando il prezzo esce dal campo, gli ordini a stop
scattano uno dopo l'altro e lo spingono ancora. Paga chi è costretto a chiudere al livello. Notte più stretta del solito: ordini più vicini, giornata con più spazio.

Fonti (i guadagni dichiarati non contano come prova; servono per le regole):
* Osler, «Stop-loss orders and price cascades in currency markets», 2005 (rivista di moneta e finanza internazionale): il meccanismo.
* je-suis-tm, raccolta pubblica `quant-trading`, «London Breakout backtest.py» (https://github.com/je-suis-tm/quant-trading).
* Abdullah Al-murad, «London breakout on six pairs: a positive result, and why the cost per trade decides everything», 17 dicembre 2026 (https://www.mql5.com/en/blogs/post/785120): i limiti 0,10 e 0,80 del campo e l'obiettivo di 1,5 volte il rischio.
* Video: «I Backtested the London Breakout Strategy» (https://www.youtube.com/watch?v=H-jVZx_tAEs), «London Breakout Strategy & Results GBPUSD» (https://www.youtube.com/watch?v=rU5y55539YM); autori e date non verificati.

Parenti, con domanda diversa: forex 9 (dopo la finta rottura si entra dall'altra parte: qui si segue la rottura), forex 10 (area di rumore per ogni mezz'ora), forex 14 (massimo e minimo di ieri dopo una giornata stretta: qui il campo è quello della notte, dello stesso giorno).

## Dati
`forex/ricerca/dati.py` (minuti HistData 2016-2024, prezzo di vendita, ora di Greenwich), `spese.py`, `coppie.py`, `banche_centrali.csv`, `esame.py`. Ci sono già tutti.

## Gruppo di coppie (deciso prima)
* **Gruppo giudicato: le 28 di `PRINCIPALI + INCROCI`.**
* Accanto, senza salvare il gruppo: le altre 20, tutte le 48 insieme, ognuna da sola. Una coppia da sola passa solo se supera l'esame contando nella probabilità tutte le 48 coppie provate.

## La regola
Ore del campo e dell'entrata: **di Londra, con la sua ora legale** (`Europe/London`).
1. **Campo**: massimo H e minimo L del prezzo di vendita nei minuti 00:00-07:59. Servono almeno 300 minuti presenti, altrimenti quel giorno non si entra. W = H − L.
2. **Ampiezza normale**: media di (massimo − minimo) degli ultimi 20 giorni di scambio validi prima di oggi (dalle 17:00 alle 17:00 di New York, almeno 600 minuti). Si chiama A.
3. **Filtro di base**: si scambia solo se 0,10 ≤ W / A ≤ 0,80.
4. **Livelli**: sopra U = H + 0,05 W; sotto D = L − 0,05 W (in prezzo di vendita).
5. **Entrata**, fra le 08:00 e le 11:54 di Londra, con due ordini a stop che si annullano a vicenda:
   * compra quando il massimo di un minuto arriva a U: prezzo = max(U, apertura del minuto) × (1 + differenza di quel minuto) × (1 + scarto);
   * vende quando il minimo arriva a D: prezzo = min(D, apertura del minuto) × (1 − scarto).
   * Se nello stesso minuto si toccano tutti e due, si conta un acquisto a U chiuso subito a D (una perdita piena, con le spese).
6. **Protezione** (ordine a stop), guardata minuto per minuto: per chi ha comprato, prezzo di vendita ≤ D; per chi ha venduto, prezzo d'acquisto ≥ U (cioè vendita ≥ U / (1 + differenza)). Riempimento al livello con lo scarto contro, o all'apertura del minuto se ha saltato.
7. **Obiettivo** (ordine a limite): a 1,5 volte la distanza fra entrata e protezione, dalla parte del guadagno. Eseguito solo se il prezzo del lato giusto lo supera almeno dello scarto. Nel minuto dell'entrata vale la protezione e non l'obiettivo; stop e obiettivo nello stesso minuto: vale lo stop.
8. **Uscita a tempo**: al primo prezzo dalle 16:00 di Londra in poi, a mercato.
9. Una sola operazione per coppia per giorno.

## Quote e leva
* Rischio per operazione **0,05% del conto**: valore della posizione = conto × 0,0005 / (distanza fra entrata e protezione divisa per il prezzo), al massimo **0,5 volte** il conto.
* Somma delle posizioni aperte al massimo **5 volte** il conto: oltre, le entrate nuove si saltano (in ordine di ora; a pari minuto in ordine alfabetico) e si contano i salti.
* Coppia da sola: posizione pari a 1 volta il conto.
* Si scrivono l'esposizione massima e media su ogni valuta (sommando le gambe).
* Conto 10.000 $; guadagno in dollari con il cambio del giorno prima.

## Spese (tutte accese)
Differenza intera una volta per giro, all'ora in cui si compra (`spese.differenza`, commissione compresa); `spese.scarto` su ogni ordine a mercato o a stop; differenza del mercato e scarto per 3 nei 5 minuti dopo le ore fisse della scheda (`forex/README.md`, «Le scelte fisse»: 8:30, 10:00, 14:00 di New York; 7:00 dal 2020, 9:30 prima, 12:00 di Londra; 13:45 o 14:15 di Francoforte) e attorno alle riunioni di `banche_centrali.csv`; interessi della notte (`spese.notte`) solo se per un buco l'uscita passa le 17:00 di New York.

## Prezzo mancante
Campo incompleto o A non calcolabile: niente. Entrata: il primo minuto presente che tocca il livello; se fra quel minuto e il precedente presente passano più di 5 minuti, non si entra quel giorno. Uscita: primo prezzo dopo. I giorni saltati si contano per anno.

## Le versioni (tre)
* **A**: le regole sopra, con il solo filtro di base.
* **B (FISSATA)**: A più: si scambia solo se W è più piccolo della mediana dei W dei 20 giorni validi precedenti (almeno 15).
* **C**: come B, ma invece dell'ordine a stop si aspetta la chiusura di una candela di 15 minuti (fra le 08:00 e le 11:45 di inizio) oltre U o sotto D, e si entra a mercato al primo minuto dopo; protezione sempre D o U, obiettivo 1,5 volte la distanza vera.

Niente altre soglie, ore o coppie dopo aver visto i risultati.

## Conta dei casi (solo conteggi, 2016-2024, 28 coppie)
Circa 235 giorni validi per coppia l'anno; entrate possibili circa 5.300 l'anno in A e **3.200 in B** (campo mediano 0,30% del prezzo su tutti i giorni di A; differenza mediana 0,019%). EURUSD: 2.022 in A e 1.123 in B in nove anni.

## Il conto a mente (versione B)
Nessuno studio dà un guadagno medio affidabile. Campo stretto circa 0,25% del prezzo, quindi posizione circa 0,2 volte il conto. Spesa di un giro circa 0,023% × 0,2 = 0,0046% del conto; per 3.200 operazioni sono **circa 15% l'anno di spese**. Interessi zero.
Serve un guadagno lordo di almeno 0,023% del prezzo a operazione (circa 0,09 volte il rischio). Con 0,15 volte il rischio lordi l'anno fa circa +9%; con zero fa circa −15%.
**Come può chiudere in guadagno ogni anno**: tante operazioni (oltre 3.000) su otto valute diverse, quindi il caso di un anno pesa poco, purché il vantaggio per operazione superi le spese. Probabilità stimata di passare l'esame: **4%**.

## Controlli prima del calcolo
Controllo a mano di almeno un acquisto, una vendita e una protezione (ora di Londra nelle settimane in cui l'ora legale di New York e di Londra non coincide; differenza sul prezzo d'acquisto).

## L'esame
Sul 2016-2024, versione B, gruppo delle 28, serie giornaliera su tutto `dati.calendario()`: guadagno netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando solo le tre versioni di questa prova (`esame.py`). Accanto, senza decidere: mesi in guadagno su 100, quota di guadagno per valuta, stesso conto con differenza doppia, 15 gennaio 2015 (con le differenze di gennaio 2016), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa, una volta, stesso codice)
Guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Una sola condizione dell'esame mancata; le rotture che tornano indietro più spesso di quanto proseguono; un vantaggio più piccolo della differenza fra i prezzi.
