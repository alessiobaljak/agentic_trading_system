# Prova 075: la settimana salita a strappi torna indietro, quella scesa a strappi risale (28 coppie)

Regole scritte il 2 gennaio 2027, prima di ogni calcolo di rendimento. Finora sui prezzi 2015-2024 si sono solo contati i casi.

## Perché dovrebbe funzionare
* Dato mai usato così: la **forma** del movimento dentro la settimana, cioè quanto della variabilità dei 5 minuti viene dalle salite e quanto dalle discese.
* Idea: un movimento fatto di pochi strappi (ordini forzati, chiusure a catena, ore con poco mercato) è spesso una spinta di chi ha fretta, che paga chi gli fa da controparte, e in parte torna indietro.
* Fonte: Bollerslev, Li, Zhao, «Good Volatility, Bad Volatility, and the Cross Section of Stock Returns», Journal of Financial and Quantitative Analysis, 2020. Sulle **azioni** chi ha la differenza fra variabilità in salita e in discesa più bassa rende di più la settimana dopo. Citata a memoria: il 2 gennaio 2027 il file dell'articolo non si apriva.
* Sulle valute non c'è uno studio che provi questa regola. Vicini, e da dire: Lee e Wang (Georgia Tech) legano i salti in salita e in discesa ai rendimenti delle valute (https://www.scheller.gatech.edu/directory/research/finance/lee/pdf/leewang17.pdf); Raza, Marshall, Visaltanachoti (2014) trovano che sulle valute a 1-4 settimane i movimenti tendono a **continuare**, cioè il contrario del ritorno (https://www.sciencedirect.com/science/article/abs/pii/S0261560614000400).
* Chi paga: chi scambia di fretta o di forza e muove il prezzo a strappi.

## Dati
Prezzi a un minuto di HistData già scaricati (`forex/ricerca/dati.py`, `dati.minuti(coppia, range(2015, 2025))`, ora di Greenwich, prezzo di vendita). Il 2015 serve solo da storia per il segnale. Spese: `forex/ricerca/spese.py`. Regole comuni di `forex/README.md`.

## Gruppo (deciso prima)
Le **28 coppie** fra otto valute (le 7 principali e i 21 incroci: `coppie.PRINCIPALI + coppie.INCROCI`). Le altre 20 si calcolano con la stessa regola della versione A come controllo, e ogni coppia delle 48 da sola (posizione pari a 1 volta il conto; passa solo contando nella probabilità tutte le 48).

## Il segnale
* **Blocchi di 5 minuti** di ora di Greenwich: di ogni blocco si tiene la chiusura dell'ultimo minuto presente. Si tolgono i blocchi che cadono fra le **16:00 e le 18:00 di New York** (lì la differenza si allarga e il prezzo di vendita fa strappi finti).
* Rendimento `r` = differenza dei logaritmi fra due chiusure di blocchi **attaccati** (distanza esatta di 5 minuti); gli altri salti, fine settimana compreso, non si contano.
* **Giorno di scambio** dalle 17:00 alle 17:00 di New York, data in cui finisce; la settimana è l'insieme dei giorni da lunedì a venerdì.
* **Squilibrio della settimana**: `S = (somma r² con r>0 − somma r² con r<0) / somma r²`. Settimana valida con almeno 800 rendimenti.
* **Segnale (versione A)**: se `|S|` supera la mediana dei `|S|` delle **52 settimane valide precedenti** della stessa coppia (quella corrente esclusa; ne servono almeno 26), la posizione è `−segno(S)`: salita a strappi, si vende; scesa a strappi, si compra. Altrimenti la coppia sta ferma.
* Il segnale è noto il venerdì alle 17:00 di New York.

## Entrata, uscita, quote
* Si decide e si scambia il **lunedì alle 8:05 di Londra** (con l'ora legale di Londra), al primo prezzo entro 5 minuti. Se il lunedì manca, si prova alle 8:05 di Londra del giorno dopo, fino al venerdì; se manca tutta la settimana, la posizione resta com'era.
* La posizione si tiene fino al cambio di decisione della settimana dopo. Se il segno resta lo stesso, non si chiude e non si riapre (nessuna spesa). Chi passa a ferma o a segno opposto chiude in quel momento.
* Spese: una differenza intera per giro, pagata quando si compra (all'entrata per chi compra, alla chiusura per chi ha venduto), scarto a ogni ordine, interessi di ogni notte con la notte tripla (`spese.notte`).
* **Quota A**: 3/28 del conto per ogni coppia con posizione, quindi al massimo 3 volte il conto (in media circa 1,5). Nessuna protezione. Conto 10.000 $.
* Posizioni valutate ogni giorno alle 17:00 di New York; guadagni in dollari al cambio di quel momento; serie su `dati.calendario()`. Se alla fine del 2024 ci sono posizioni aperte, si valutano all'ultimo prezzo.

## Versioni (tre, la A è fissata)
* **A (fissata)**: come sopra, ogni coppia per conto suo, a settimana.
* **B**, fra valute: per ognuna delle otto valute (USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD) il punteggio è la media di `S` sulle sue 7 coppie, con il segno girato quando la valuta sta al secondo posto. Si comprano le 2 col punteggio più basso contro le 2 col più alto: 4 coppie, 0,75 del conto ciascuna (3 volte in tutto). Stessi orari di A, tutte le settimane. Il giro si paga solo sulle coppie che cambiano.
* **C**, a giorni: `S` di un solo giorno di scambio (almeno 150 rendimenti); posizione `−segno(S)` se `|S|` sta nel terzo più alto dei 250 giorni validi precedenti della coppia (ne servono 125); si scambia alle 8:05 di Londra del giorno di scambio dopo e si tiene fino alle 8:05 del successivo. Quote come A.

## Casi contati (solo conteggio)
470 settimane, quasi tutte valide (la coppia peggiore 99,8%). Versione A: 6.520 posizioni-settimana (circa 720 l'anno, in media 14 coppie insieme) e circa 550 aperture l'anno. Il prezzo delle 8:05 di Londra del lunedì c'è in media 98 volte su 100, al minimo 97,9.

## Il conto a mente
* **Ipotesi nostra** (le azioni dello studio rendono molto di più, le valute si muovono meno): 0,045% lordo a posizione e settimana. 720 × 3/28 × 0,045% = 3,5% l'anno.
* Spese: 550 aperture × 3/28 × circa 0,025% = 1,5% l'anno. Margine sugli interessi: 0,75% × 1,5 volte = 1,1% l'anno. **Netto circa 1% l'anno** (da 0 a 3).
* Come può chiudere in guadagno ogni anno: 28 coppie lunghe e corte, senza un verso fisso sul dollaro; serve però un effetto più forte dell'ipotesi. Probabilità che passi: **circa 3 su 100**. Si prova perché il dato è nuovo, non perché renda molto.

## Controlli sui dati, prima dei rendimenti (se uno fallisce ci si ferma)
1. Per ognuna delle 28 coppie almeno il **98%** delle 470 settimane di segnale 2015-2024 è valido, e il prezzo del lunedì alle 8:05 di Londra (entro 5 minuti) c'è in almeno il **95%** dei lunedì.
2. Le posizioni-settimana della versione A stanno fra **6.350 e 6.700**.
3. Controllo a mano su una coppia e una settimana: `S` ricalcolato dai blocchi, nessun blocco fra le 16 e le 18 di New York, entrata dopo la fine della settimana del segnale, un acquisto, una vendita e una notte di interessi.

## Esame (2016-2024)
Sulla serie della versione fissata: guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 contando le tre versioni di questa prova (`forex/ricerca/esame.py`). Accanto: 15 gennaio 2015 escluso (fuori periodo), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; quota di guadagno per valuta; differenza doppia.

## Cosa deve succedere nel 2025-2026 (solo se passa esame e revisore)
Stesso codice, versione A, dal 1° gennaio 2025 al 30 ottobre 2026: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; t sotto 3; netto non positivo anche se il lordo lo è. Se A perde già prima delle spese, i movimenti a strappi continuano invece di tornare: la prova è chiusa e non si rifà a rovescio su questi anni.
