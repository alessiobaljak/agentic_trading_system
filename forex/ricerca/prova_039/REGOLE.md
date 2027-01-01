# Prova 039: il «vuoto» lasciato da una candela forte, comprato o venduto al ritorno (candele di 1 e 4 ore, tutte le 48 coppie)

Scritta il 1° gennaio 2027 (giro delle 17:40 UTC), prima di ogni calcolo e senza guardare nessun rendimento. I dati sono stati usati solo per contare i casi (2019 e 2022).

Idea del proprietario, 1° gennaio 2027: «Ma anche di tutti i pair possibile tra le varie valute a fare proprio trading candele, proprio pure day trading?», «Prova candele da 1 ora a 4».

## Perché dovrebbe funzionare
* Tre candele di fila: quella di mezzo è così forte che fra la prima e la terza resta una fascia di prezzo attraversata in un verso solo. Lì chi voleva scambiare una grossa quantità non ha finito: quando il prezzo torna nella fascia, completa l'ordine e il prezzo riparte. Paga chi vende il ritorno pensando che il movimento sia finito.
* Fonte: comunità e video di chi scambia in giornata, dove si chiama «fair value gap»: per esempio https://www.youtube.com/watch?v=yFPrP6nJRYQ («Fair Value Gap Trading Strategy (Tested 1001+ Times)») e https://www.youtube.com/watch?v=NEyTAjWfsV8 («Fair Value Gaps Explained, Then Tested: About 1 in 5 Trades Won»), letti dai soli titoli e riassunti di ricerca il 1° gennaio 2027 (autori e date non verificati). Le soglie scritte qui sono nostre. I guadagni dichiarati non contano.
* **Onestà**: non c'è uno studio serio; la probabilità che passi è bassa (stima 0,05). Si prova perché è una regola molto usata, mai provata qui, con decine di migliaia di casi: la risposta sarà netta.
* Parenti (domanda diversa): forex 9 (finta rottura), forex 11 (cifre tonde), forex 16 (ritorno dentro una tendenza), forex 17 (candela di rifiuto). Qui il livello nasce solo dalla forma di tre candele.

## Dati e coppie
* Minuti di HistData 2016-2024 (`forex.ricerca.dati.minuti`), spese `spese.py`, esame `esame.py`. Disponibili per tutte le 48.
* **Tutte le 48 coppie** di `coppie.TUTTE`. **Gruppo principale, su cui si giudica: le 28 coppie** `coppie.PRINCIPALI + coppie.INCROCI`. Le altre 20 sono il secondo gruppo, accanto. Poi ognuna delle 48 da sola.
* Esposizione: le 28 coppie ripetono 8 valute. Si riporta il netto per valuta massimo raggiunto.

## Le candele
Griglia dalle 17:00 di New York (ora legale compresa), candele di 1 ora o di 4 ore. Valgono con almeno 15 minuti presenti per ora. Una candela si conosce solo alla sua fine. Le tre candele devono essere valide e consecutive.

## Il vuoto (candele 1, 2, 3)
* `m` = media del (massimo - minimo) delle 20 candele valide che precedono la candela 2.
* La candela 2 è forte: (massimo - minimo) almeno `1,5 × m`.
* **In su**: minimo della 3 meno massimo della 1 almeno `0,25 × m`, e candela 2 chiusa sopra la sua apertura.
* **In giù**: minimo della 1 meno massimo della 3 almeno `0,25 × m`, e candela 2 chiusa sotto la sua apertura.
* La fascia va dal massimo della 1 al minimo della 3 (in su), o dal massimo della 3 al minimo della 1 (in giù). Il segnale è noto alla fine della candela 3.

## Ordine, uscita (versione A, fissata: candele di 1 ora, tutto in giornata)
* Vale solo se la candela 3 finisce dalle 3:00 alle 12:00 di New York.
* **Ordine a limite a metà della fascia**: in su si compra, in giù si vende. Si mette 5 minuti dopo la fine della candela 3; se in quel momento il prezzo è già alla metà o oltre (dal lato dell'esecuzione), niente ordine. Scade alle 14:00 di New York.
* L'ordine si toglie se, prima di essere eseguito, il prezzo arriva all'obiettivo.
* **Protezione**: in su, minimo della candela 1 meno `0,1 × m`; in giù, massimo della candela 1 più `0,1 × m`.
* **Obiettivo** (ordine a limite): a 2 volte la distanza fra entrata e protezione.
* Uscita a mercato alle 15:50 di New York se non è uscita prima. Se manca il prezzo, al primo dopo (con la notte se passano le 17:00).
* Una sola posizione o un solo ordine per coppia alla volta: finché c'è, i vuoti nuovi di quella coppia si ignorano.
* Esecuzione degli ordini, protezioni e obiettivi: le regole di `forex/README.md` («Ordini in attesa» e «Le scelte fisse»), minuto per minuto; se stop e obiettivo cadono nello stesso minuto vale lo stop.

## Le tre versioni (non se ne aggiungono)
* **A (fissata)**: come sopra.
* **B**: candele di 4 ore, a tutte le ore della settimana; ordine valido per 6 candele; uscita per tempo dopo 30 candele di 4 ore dall'entrata, con le notti contate; stessa protezione e stesso obiettivo.
* **C**: come A, ma solo nel verso della tendenza: si compra solo se la chiusura della candela 3 è sopra la media delle ultime 120 chiusure di 1 ora, si vende solo se è sotto.

## Quote
* Ogni posizione **0,2 volte il conto** (10.000 $). Al massimo 25 posizioni aperte (leva 5): un ordine che si riempirebbe oltre le 25 si considera non messo; a pari minuto vale l'ordine alfabetico. Lo stesso per il secondo gruppo, conto separato. Coppia da sola: 1 volta il conto.

## Spese
* `spese.differenza` all'ora in cui si compra (sulle 28, di giorno: da circa 0,017% a 0,04% a giro; le emergenti fino a 0,10%), con le finestre per 3; `spese.scarto` sugli ordini a mercato e a stop; `spese.notte` per ogni notte (solo B, o se un buco obbliga A e C).

## Conto a mente
* Casi contati (mediana per coppia): circa 230 vuoti l'anno con la candela 3 fra le 3:00 e le 12:00 (versione A), circa 95 sulle 4 ore. Se circa metà degli ordini viene eseguita: sulle 28 coppie circa **3.000 operazioni l'anno** in A (meno col tetto di una per coppia).
* La distanza dalla protezione è intorno a 0,15%. Se la regola vincesse 4 volte su 10 con obiettivo doppio della protezione (+0,2 volte il rischio, circa 0,035%), meno circa 0,028% di spese: 0,007% × 0,2 × 3.000 = **circa 4% l'anno**. Con 1 su 3, che è il caso, si perde la spesa.
* Per chiudere in guadagno ogni anno: tantissime operazioni nei due versi; serve un vantaggio piccolo ma vero sopra la spesa.

## Esame (2016-2024, versione A, gruppo delle 28)
* Guadagno netto dopo tutte le spese positivo; **nessun anno del 2016-2024 in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 sulla sola serie della strategia, contando solo le tre versioni (`esame.esame`). Una coppia da sola passa solo contando nella probabilità tutte le 48.
* Accanto: secondo gruppo; le 48 per coppia; mesi in guadagno su 100; guadagno medio per operazione prima e dopo le spese; quante volte su 100 si tocca obiettivo, protezione, ora; conto con differenza doppia; anni senza il 2023 a parte (buchi nei dati); 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è fuori dal periodo: «non calcolato»); perdita peggiore dentro il giorno.
* **Controllo a mano** prima del calcolo intero: un acquisto, una vendita, una protezione e, in B, una notte di interessi.

## 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice, versione A, dal 1° gennaio 2025 al 30 ottobre 2026: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Guadagno medio prima delle spese intorno a zero o non oltre la spesa; un anno in perdita; guadagno fatto solo da esecuzioni a fine giornata o solo dal secondo gruppo; differenza doppia che cancella tutto.
