# Prova 311 — ordine in attesa agganciato al prezzo a pronti: si riempie se il contratto si stacca (idea 343)

Regole scritte il 29 dicembre 2026 da strategy-scout, rilette e adottate dalla sessione principale **prima di ogni calcolo di rendimento**. Riscritte da zero da chi non ha visto risultati di altre prove (la prima bozza è stata scartata). La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor.
Strategia indipendente: chi la calcola non guarda i risultati di altre.

## Fonte e perché
He, Manela, Ross, von Wachter, «Fundamentals of Perpetual Futures» (arXiv 2212.06888): il perpetuo è legato al pronti da un arbitraggio con costi e limiti, quindi può staccarsene e poi torna.
Chi paga: chi è liquidato vende il contratto a mercato a qualunque prezzo. Noi forniamo il prezzo quando nel libro manca. Contro: nei crolli peggiori è il pronti a seguire il contratto.

## Parenti (solo nomi) e domanda diversa
Prova 128, prova 201, idea 102, schede I-016, I-017, I-020, J-009, J-010. Domanda: un ordine già in attesa a distanza fissa **dall'indice** (non dal prezzo del contratto), con uscita quando lo stacco si chiude, guadagna?

## Dati e universo
* Archivio pubblico di Binance, perpetui USDT: `klines` e `indexPriceKlines` a 1 ora e a 1 minuto, funding vero. Niente dopo il 31 dicembre 2024.
* Universo di ogni giorno: le 100 monete con il volume medio in USDT più alto nei 30 giorni fino al giorno prima (servono tutti i 30), rimosse comprese; fuori stablecoin, `non_monete`, `BTCDOMUSDT`, `DEFIUSDT`.
* I minuti si scaricano solo dove un riempimento è possibile (condizione necessaria, non perde casi): in acquisto, minimo orario del contratto sotto `max(massimo orario dell'indice, chiusura dell'indice dell'ora prima) × (1 − d)`; in vendita il contrario.

## L'ordine
* `I` = chiusura dell'indice del minuto prima. `m` = mediana di `contratto/indice − 1` sulle 24 chiusure orarie prima dell'ora in corso.
* Acquisto: `P = I × (1 + min(0, m)) × (1 − d)`. Vendita: `P = I × (1 + max(0, m)) × (1 + d)`. `m` serve a non comprare uno sconto che dura da un giorno (funding molto negativo): quello non è un venditore di fretta.
* Spostato all'inizio di ogni minuto. Se il minuto apre già a `P` o oltre, in quel minuto non c'è ordine (è solo un ordine che resta in libro, mai eseguito a mercato).
* Nessun ordine se manca l'indice, se la sua chiusura è identica da 15 minuti (indice fermo) o se mancano più di 4 delle 24 ore per `m`.
* Riempito se nel minuto il contratto va **oltre** `P` (minimo < `P`; in vendita massimo > `P`), al prezzo `P`.

## Uscita
* Obiettivo con ordine limite al livello normale `I × (1 + min(0, m))` (vendita: `max`), spostato ogni minuto dal minuto **dopo** l'entrata, con `m` fissata all'entrata. Riempito se il prezzo va oltre.
* Stop a mercato al 10% contro il prezzo d'entrata, attivo anche nel minuto d'entrata: eseguito al livello di stop, o all'apertura del minuto se già peggio.
* Tempo massimo: a mercato all'apertura del 61° minuto dopo quello d'entrata. Se nello stesso minuto valgono stop e obiettivo, vale lo stop.
* Moneta senza più dati: ultimo prezzo disponibile. Il 31 dicembre 2024 si chiude tutto alla chiusura dell'ultimo minuto.

## Numeri scelti e perché
* **d = 2%**: circa 40 volte la banda ordinaria del premio prevista dalla formula del funding (0,05%) e più di 20 volte le spese di un giro; un distacco così non è rumore.
* **d = 4%**: il doppio; se il meccanismo è vero, più lontano deve rendere di più per entrata (con meno casi).
* **24 ore per `m`**: coprono tre scadenze del funding. **60 minuti**: una vendita forzata si assorbe in minuti; oltre un'ora non è più uno stacco. **Stop 10%**: cinque volte la distanza principale, serve solo contro il caso estremo.
* **2% del capitale per moneta**: con 100 ordini in libro, anche se si riempiono tutti nello stesso minuto l'esposizione è al massimo il 200%.

## Varianti (tre, fisse, tutte riportate)
* **A** (principale): acquisto, d = 2%. **B**: acquisto, d = 4%. **C**: il lato opposto, vendita, d = 2%.

## Chi entra quando sono insieme, e perdita peggiore
* Entrano **tutti** gli ordini riempiti: nessuna scelta a posteriori. Una sola entrata per moneta al giorno (UTC); mai due posizioni sulla stessa moneta. Lordo aperto massimo 200%.
* Perdita peggiore prevista per un'ondata con tutte le 100 ferme allo stop: circa **20% del capitale** (200% × 10%, più spese). Un salto oltre lo stop può superarla; il limite teorico, contratto a zero, è il 200% (oltre il capitale) e va detto. In vendita il salto non ha limite.
* Da misurare: valore del conto a ogni minuto con posizioni aperte, con tutte le posizioni al loro prezzo peggiore del minuto; si riportano minimo del conto, peggiore ora, peggiore giorno, discesa massima, massimo di posizioni insieme.

## Costi
Limite 0,02%; a mercato 0,05% più scarto 0,01% (BTC, ETH, SOL) o 0,02% (altre); funding vero se la posizione è aperta alla scadenza.

## Controlli (scritti prima, non sono varianti)
1. **Ordine qualunque lontano** (per A e B): stessa distanza, ma `P = chiusura del contratto del minuto prima × (1 − d)`; obiettivo il prezzo di quella chiusura, fermo; stop, tempo, quote uguali. Si confrontano il netto medio per entrata e la serie. Se A non fa meglio del controllo per entrata, si scrive che **l'aggancio all'indice non è dimostrato**, qualunque sia l'esame.
2. **Coda del libro** (tutte le varianti): riempito, in entrata e all'obiettivo, solo se il prezzo passa il livello di almeno 0,10%. Se la variante che passa l'esame qui ha netto non positivo, si dice subito e non va avanti senza il parere del revisore.
3. Descrittivo: netto delle entrate con più di 20 monete nella stessa ora contro le altre; di quanto si è mosso l'indice tra entrata e uscita.

## Cancello prima dei rendimenti (solo conteggi)
Entrate per anno e variante. Sotto 50 entrate in un anno la variante è «non giudicabile»: si calcola e si riporta senza verdetto. Si dichiarano le monete-giorno senza indice.

## Esame
2021-2024, serie giornaliera netta composta (guadagni e perdite al giorno in cui maturano), settimane dal 4 gennaio 2021 al 29 dicembre 2024, `controlla_serie`. Verdetto
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie.

## Il periodo chiuso (scritto ora)
Solo dopo esame e PASS del revisore, stesso codice, una volta sola. Variante: quella che ha passato (se più di una, il t più alto nello sviluppo, scritto prima di aprire).
Passa con netto positivo, Sharpe almeno la metà dello sviluppo, discesa non oltre 1,5 volte, conto mai sotto zero anche ai minimi. Solo allora il paper.

## Limiti da dichiarare
Ordine spostato senza ritardo né rifiuti; candele a 1 minuto senza il libro (non si sa quanto volume c'era a `P`); ordine minimo di Binance su un conto piccolo (il 2% di 1.000 USDT è sotto il minimo di BTC).

## Cosa si consegna
`trecentoundicesima.py`, `RISULTATI_TRECENTOUNDICESIMA.md` (per variante e anno: netto, lordo, spese, funding, t, probabilità, entrate, uscite per tipo, perdite peggiori, controlli), tre varianti in `research/trials/`.
