# Prova 048: la coppia che rompe da sola il massimo o il minimo di ieri mentre la gemella non lo fa

Scritta il 2 gennaio 2027, prima di ogni calcolo. Area forex. Sviluppo: solo 2016-2024.

## Perché dovrebbe funzionare
Due coppie che di solito si muovono insieme (per esempio euro e sterlina contro dollaro) dovrebbero superare insieme il massimo o il minimo di ieri se la notizia riguarda la valuta che hanno in comune. Se una sola lo supera e poi rientra, è probabile che a spingerla siano stati ordini locali: protezioni scattate appena oltre il livello o una conversione grossa in quella valuta. Finiti quegli ordini il prezzo torna. Paga chi è stato fatto uscire al livello e chi aveva fretta di convertire.

Fonti (video e comunità; i guadagni dichiarati non contano):
* La «divergenza fra mercati gemelli» (in inglese SMT divergence) di M. Huddleston, canale «The Inner Circle Trader»: «London Session SMT Divergence Strategy» (https://www.youtube.com/watch?v=17VBCbXHMXw), «PDH Sweep + SMT Divergence» (https://www.youtube.com/watch?v=eVQsUjs5YdM); date non verificate.
* Regole scritte: https://innercircletrader.net/tutorials/ict-smt-divergence-smart-money-technique/ e https://www.equiti.com/uae-en/news/trading-ideas/ict-smt-divergence-correlated-markets/ (nessuna fonte dà regole uniche: le soglie qui sotto sono nostre, scritte prima).
* Osler, 2005, «Stop-loss orders and price cascades»: gli ordini oltre i livelli.

Parenti, con domanda diversa: forex 40 (finta rottura del massimo o minimo di ieri senza guardare nessun'altra coppia: qui la domanda è se il comportamento della gemella dice quale rottura è finta), forex 33 (il pezzo di movimento che le altre non spiegano, a chiusura di giorno e con copertura), forex 2 (valute gemelle che si allontanano in settimane).

## Dati
`forex/ricerca/dati.py` (minuti HistData 2016-2024), `spese.py`, `coppie.py`, `banche_centrali.csv`, `esame.py`. Ci sono già tutti.

## Gruppo di coppie (deciso prima)
**Giudicate: le 28 di `PRINCIPALI + INCROCI`.** Accanto, senza salvare il gruppo: le altre 20, tutte le 48, ognuna da sola (una da sola passa solo contando nella probabilità tutte le 48).

## La gemella (scelta con il solo passato)
Il primo giorno di ogni mese, per ogni coppia X: variazioni giornaliere (chiusura alle 17:00 di New York) dei 120 giorni di scambio validi finiti prima del mese (almeno 100; 80 in comune). Fra le altre 47 coppie che hanno **una sola valuta in comune** con X, la gemella Y è quella con la correlazione più alta in valore assoluto, se è almeno **0,70**. s = segno della correlazione. Se non c'è, X non scambia quel mese. Per il 2016 i primi mesi usano il 2015 se i file ci sono, altrimenti restano fermi. La gemella può essere una qualunque delle 48 anche se non è nel gruppo.

## La regola
Giorno di scambio dalle 17:00 alle 17:00 di New York; «ieri» è il giorno valido precedente (almeno 600 minuti). Ore **di New York con la sua ora legale**. Candele di 15 minuti allineate all'ora.
1. **Rottura di X**: il primo minuto del giorno in cui X va sotto il minimo di ieri (oppure sopra il massimo di ieri) cade fra le 03:00 e le 10:59. Se la prima rottura è avvenuta prima delle 03:00, quel lato non vale per quel giorno.
2. **Rientro**: la prima candela di 15 minuti, da quella della rottura in poi e che finisce entro le 11:00, che chiude di nuovo dentro (sopra il minimo di ieri, o sotto il massimo).
3. **La gemella non ha rotto**: fra le 17:00 del giorno prima e la fine di quella candela, Y non ha superato il suo livello corrispondente (con s = +1 lo stesso lato; con s = −1 il lato opposto: se X rompe il minimo si guarda il massimo di ieri di Y).
4. **Entrata** a mercato al primo minuto dopo la fine della candela.
5. **Protezione**: oltre l'estremo del giorno della coppia comprata o venduta (fino al momento del segnale), di altri 0,10 A, dove A è la media di (massimo − minimo) dei 20 giorni validi precedenti; mai più vicina di 0,15 A dal prezzo di entrata.
6. **Obiettivo** a 2 volte la distanza della protezione (ordine a limite).
7. **Uscita a tempo**: primo prezzo dalle 15:00 di New York in poi.
8. Per ogni X al massimo un'operazione al giorno (il primo segnale).

## Le versioni (tre)
* **A (FISSATA)**: si scambia **X**, la coppia che ha rotto ed è rientrata, verso l'interno (minimo rotto: si compra).
* **B** (la regola letterale dei video): si scambia **Y**, quella che ha tenuto, nello stesso momento e nella direzione del ritorno moltiplicata per s; protezione oltre il suo estremo del giorno.
* **C**: come A, con candele di 1 ora (rientro entro le 11:00).

Niente altre soglie, ore o coppie dopo aver visto i risultati.

## Quote e leva
* Rischio per operazione **0,05% del conto**: valore = conto × 0,0005 / (distanza della protezione in frazione del prezzo), al massimo **0,5 volte** il conto.
* Somma delle posizioni aperte al massimo **5 volte** il conto; le entrate in più si saltano e si contano (ordine di ora, poi alfabetico).
* Coppia da sola: 1 volta il conto.
* Due coppie con la stessa valuta non sono due scommesse: si scrivono esposizione massima e media per valuta. Due segnali che chiedono la stessa coppia nello stesso giorno (possibile in B) valgono una volta sola.
* Conto 10.000 $; guadagno in dollari con il cambio del giorno prima.

## Spese ed esecuzione (tutte accese)
Prezzo dei file = prezzo di vendita; chi compra paga prezzo × (1 + `spese.differenza`) (commissione compresa), una volta per giro all'ora in cui si compra; `spese.scarto` su ogni ordine a mercato o a stop; differenza del mercato e scarto per 3 nei 5 minuti dopo 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020), 9:30 (prima) e 12:00 di Londra; 13:45 o 14:15 di Francoforte; attorno alle riunioni di `banche_centrali.csv`. Interessi (`spese.notte`) solo se un buco porta oltre le 17:00.
Protezioni e obiettivi minuto per minuto, di chi ha comprato sul prezzo di vendita, di chi ha venduto sul prezzo d'acquisto; se il minuto apre oltre la protezione si esce all'apertura; il limite si riempie solo se superato almeno dello scarto; nel minuto dell'entrata vale la protezione e non l'obiettivo; nello stesso minuto vale lo stop.

## Prezzo mancante
Giorno di ieri non valido per X o per Y, A non calcolabile, o Y con meno di 300 minuti fra le 17:00 e il segnale: niente. Entrata: prezzo entro 5 minuti, altrimenti niente. Uscita: primo prezzo dopo. I saltati si contano per anno.

## Conta dei casi (solo conteggi, 2016-2024)
Una gemella c'è in 3.905 coppie-mese su 5.184. Segnali di A: circa **700 l'anno sulle 28** e 1.190 sulle 48; tre coppie non ne hanno mai.

## Il conto a mente (versione A)
Nessuno studio dà un guadagno medio. Protezione tipica circa 0,13% del prezzo, posizione circa 0,4 volte il conto. Spesa di un giro circa 0,023% × 0,4 = 0,009% del conto; per 700 sono **circa 6% l'anno di spese**. Obiettivo 2 a 1: senza spese si pareggia con circa un obiettivo ogni tre uscite su stop o obiettivo; le spese valgono circa 0,18 volte il rischio a operazione. Con 0,30 volte il rischio lordi l'anno fa circa +4%.
**Come può chiudere in guadagno ogni anno**: circa 60 operazioni al mese su otto valute, se il vantaggio supera le spese con margine. Probabilità stimata di passare l'esame: **4%**.

## Controlli prima del calcolo
A mano almeno un acquisto, una vendita e una protezione, e per tre casi la gemella scelta e i due livelli; controllo «niente futuro» sulla scelta della gemella.

## L'esame
Sul 2016-2024, versione A, gruppo delle 28, serie giornaliera su tutto `dati.calendario()`: netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 contando le tre versioni di questa prova (`esame.py`). Accanto, senza decidere: mesi in guadagno su 100, quota per valuta, differenza doppia, 15 gennaio 2015 (se il file c'è, con le differenze di gennaio 2016), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa, una volta, stesso codice)
Guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Una condizione dell'esame mancata; le rotture solitarie che proseguono quanto le altre; un vantaggio più piccolo delle spese.
