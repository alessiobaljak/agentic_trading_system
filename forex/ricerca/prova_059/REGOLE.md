# Prova 059: il «doppio sette», si compra il minimo di sette giorni dentro la tendenza lunga

Scritta il 2 gennaio 2027, prima di ogni calcolo. Area forex. Sviluppo: solo 2016-2024.

## Perché dovrebbe funzionare
Quando una valuta scende per alcuni giorni contro la sua tendenza lunga, spesso è perché qualcuno aveva fretta di vendere (una copertura, un fondo che esce, protezioni scattate). Chi prende il lato opposto offre denaro quando serve e viene pagato dal rimbalzo. Fra valute di paesi simili non c'è una crescita che spinga da una parte: gli eccessi di pochi giorni hanno un motivo per rientrare. Paga chi ha fretta.

Fonti:
* L. Connors e C. Alvarez, «Short Term Trading Strategies That Work», 2008: la regola dei due sette (nata sulle azioni, qui portata sulle valute nei due versi).
* Quantified Strategies, video e articoli (https://www.youtube.com/@QuantifiedStrategies); prova pubblica della regola su più mercati: https://strategyquant.com/blog/larry-connors-double-7-strategy-tested-on-spy-and-8-other-markets/
* Quantpedia, «How to Build Mean Reversion Strategies in Currencies» (https://quantpedia.com/how-to-build-mean-reversion-strategies-in-currencies/).

Parenti, con domanda diversa: forex 16 (primo ritorno dentro una tendenza forte su candele di ore, con ordini in attesa), forex 19 (bande in giornata senza tendenza), forex 26 (una candela estrema di ore), forex 41 (tre schermi). Qui: chiusure di giorno, sette giorni, uscita quando il prezzo torna al massimo di sette.

## Dati
`forex/ricerca/dati.py` (minuti HistData; il 2015 serve solo da storia per la media di 200 giorni), `spese.py`, `coppie.py`, `banche_centrali.csv`, `esame.py`. Ci sono già tutti.

## Gruppo di coppie (deciso prima)
**Giudicate: le 28 di `PRINCIPALI + INCROCI`.** Accanto, senza salvare il gruppo: le altre 20, tutte le 48, ognuna da sola (una da sola passa solo contando nella probabilità tutte le 48).

## La regola
Il prezzo del giorno è **l'ultimo prezzo prima delle 11:00 di New York** (con la sua ora legale), non la chiusura delle 17:00: a quell'ora la differenza fra i prezzi è bassa e si può agire subito. Serve un prezzo fra le 09:00 e le 10:59, altrimenti quel giorno la coppia non si guarda (né entra né esce a tempo di regola; la protezione resta attiva).
* M200 = media degli ultimi 200 prezzi del giorno, oggi compreso.
* **Compra** se oggi il prezzo è il più basso (o pari) degli ultimi 7 prezzi del giorno ed è **sopra** M200.
* **Vende** se è il più alto (o pari) degli ultimi 7 ed è **sotto** M200.
* **Entrata**: a mercato al primo minuto dalle 11:00.
* **Uscita**: per chi ha comprato, alle 11:00 del primo giorno in cui il prezzo è il più alto (o pari) degli ultimi 7; per chi ha venduto, il più basso degli ultimi 7.
* **Protezione di sicurezza** (ordine a stop, minuto per minuto): a 5 A dal prezzo di entrata, dove A è la media di (massimo − minimo) dei 20 giorni di scambio validi precedenti (17:00-17:00, almeno 600 minuti). Nella regola originale non c'è: la mettiamo per la leva.
* Una posizione per coppia; dopo un'uscita si può rientrare dal giorno dopo. Il fine settimana si tiene.

## Le versioni (tre)
* **A (FISSATA)**: le regole sopra.
* **B**: senza M200 (si compra ogni minimo di sette e si vende ogni massimo; l'uscita resta quella).
* **C** (la versione dello stesso autore con l'indicatore di forza a 2 giorni): entrata se la forza relativa a 2 giorni (media di Wilder sui prezzi del giorno) è sotto 10 sopra M200 (compra) o sopra 90 sotto M200 (vende); uscita quando il prezzo supera la media di 5 giorni (chi ha venduto: va sotto).

## Quote e leva
* Ogni posizione vale **0,25 volte** il conto all'apertura.
* Somma delle posizioni aperte al massimo **5 volte** il conto; le entrate in più si saltano e si contano (ordine alfabetico).
* Per ogni valuta, esposizione netta (somma con segno delle gambe) al massimo **1,5 volte** il conto: l'entrata che la supera si salta.
* Coppia da sola: 1 volta il conto.
* Conto 10.000 $; guadagno in dollari con il cambio del giorno prima; posizioni aperte valutate ogni giorno alle 17:00 di New York.

## Spese (tutte accese)
Differenza intera una volta per giro, all'ora in cui si compra (`spese.differenza`, commissione compresa; per chi ha venduto è l'ora dell'uscita, anche se esce con la protezione); `spese.scarto` su entrata e uscita; per 3 la differenza del mercato e lo scarto nei 5 minuti attorno alle riunioni di `banche_centrali.csv` (l'entrata delle 11:00 non cade nelle ore fisse dei dati); interessi di ogni notte (`spese.notte`, mercoledì triplo, giovedì per USDCAD).

## Prezzo mancante
Entrata: primo minuto fra le 11:00 e le 11:05, altrimenti niente. Uscita di regola: primo prezzo dopo le 11:00, con le notti in più. Servono 200 prezzi del giorno di storia. I giorni saltati si contano per anno.

## Conta dei casi (solo conteggi, 2016-2024, versione A, 28 coppie)
Circa **360 entrate l'anno**, durata media circa 14 giorni di calendario, circa 14 posizioni aperte insieme (prima del limite per valuta).

## Il conto a mente (versione A)
Con 0,25 volte il conto ciascuna la leva media è circa 3,4. Spese dei prezzi: 360 × (0,019% + 0,004%) × 0,25 = circa 2% l'anno. Margine sugli interessi (0,75% l'anno per 3,4) circa 2,6% l'anno, più o meno la differenza dei tassi. Serve un guadagno lordo medio di almeno 0,05% del prezzo a operazione per pareggiare; con 0,12% (un terzo di un movimento di un giorno) l'anno fa circa +6%.
**Come può chiudere in guadagno ogni anno**: molte piccole vincite su incroci diversi; il rischio è l'anno di grande tendenza (2022), attenuato dal filtro M200 e dai limiti per valuta. Probabilità stimata di passare l'esame: **5%**.

## Controlli prima del calcolo
A mano un acquisto, una vendita, una protezione (se ce n'è) e le notti di interessi di un'operazione lunga; controllo «niente futuro» su M200 e sui sette giorni.

## L'esame
Sul 2016-2024, versione A, gruppo delle 28, serie giornaliera su tutto `dati.calendario()`: netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 contando le tre versioni di questa prova (`esame.py`). Accanto, senza decidere: mesi in guadagno su 100, quota per valuta, differenza doppia, 15 gennaio 2015 (con le differenze di gennaio 2016 e senza interessi), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, perdita peggiore dentro il giorno.

## Nel 2025-2026 (solo se passa, una volta, stesso codice)
Guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Una condizione dell'esame mancata; le valute che dopo sette giorni continuano invece di rientrare; un rimbalzo più piccolo di spese e margine sugli interessi.
