# Prova 039: letture scelte prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 17:50 UTC, prima di eseguire qualunque calcolo di rendimento. Regole salvate in git (commit e22e8561), nessuna modifica.

## Candele e segnale
1. Griglia dalle 17:00 di New York. Una candela vale se ha almeno 15 minuti in **ognuna** delle sue ore (4 ore: tutte e quattro), come in README.
2. «Consecutive» = tre caselle adiacenti nel tempo: nessun vuoto a cavallo del fine settimana o di un'ora mancante.
3. «m»: le ultime 20 candele **valide** prima della candela 2 (la candela 1 compresa), anche se non adiacenti.
4. Versione C: media delle ultime 120 chiusure di candele valide di 1 ora, candela 3 compresa; con meno di 120 niente ordine. Il filtro agisce prima della regola «uno per coppia».
5. Versione A e C: «finisce dalle 3:00 alle 12:00» con gli estremi compresi. B: ogni candela.

## Ordine
6. Si mette al primo minuto presente dalle 5 minuti dopo la fine della candela 3, entro 30 minuti dalla fine; se manca, niente ordine (contato). «Prezzo in quel momento» = apertura di quel minuto.
7. Niente ordine se l'apertura è già alla metà o oltre, o già all'obiettivo, dal lato dell'esecuzione.
8. Eseguito quando il lato giusto supera il livello di almeno lo scarto; si paga il livello. Tolto se il prezzo **tocca** l'obiettivo prima (lato vendita per chi compra, acquisto per chi vende). Stesso minuto: tolto se il minuto **apre** all'obiettivo, altrimenti eseguito (e in quel minuto conta solo la protezione).
9. I livelli di protezione di chi ha venduto sono prezzi di acquisto (README): si toccano con vendita x (1 + differenza).
10. Una per coppia: la coppia è occupata finché c'è l'ordine o la posizione; un segnale la cui candela 3 finisce mentre è occupata si ignora.
11. B: l'ordine vale fino alla fine della sesta casella di 4 ore dopo la candela 3; l'uscita per tempo è alla fine della trentesima casella dopo quella in cui si entra. Le caselle si contano sulle 30 settimanali di mercato (domenica 17:00 - venerdì 17:00), feste comprese.
12. Tetto di 25: le uscite nello stesso minuto non liberano posto; a pari minuto ordine alfabetico; un ordine rifiutato lascia la coppia libera da quel minuto (i segnali ignorati prima non si ripescano). Gruppo principale e secondo gruppo hanno conti separati.
13. Se i prezzi finiscono con una posizione aperta si esce all'ultimo prezzo (contato).

## Conto
14. 0,2 volte il conto (del momento) per posizione; coppia da sola 1 volta. Guadagno in dollari: cambio del giorno prima all'uscita diviso quello del giorno prima dell'entrata.
15. Posizioni aperte valutate alle 17:00 di New York sull'ultimo prezzo (chi ha venduto: prezzo di acquisto). Le operazioni del 25 dicembre o del 1° gennaio vanno al giorno di calendario dopo.
16. Perdita peggiore dentro il giorno: sulle chiusure di ogni minuto, contro il valore delle 17:00 del giorno prima, in somma (non composta).
17. «Prima delle spese»: le stesse operazioni eseguite, senza differenza, scarto e interessi (non un nuovo calcolo senza spese).
18. «Differenza doppia»: nuovo calcolo delle stesse versioni con la tabella (ricarico compreso) per 2; scarto invariato. Non è una versione: si registra ma non conta nella probabilità.
19. Secondo gruppo, B e C hanno i numeri dell'esame solo per informazione; si giudica A sulle 28. Coppie da sole: sharpe_versioni = i 48 Sharpe di A.
20. Lira turca (secondo gruppo): conto accanto con 20 punti l'anno in più pagati sulle notti in cui la lira è venduta.

## Dove sta ogni spesa del README (file `prova_039.py`)
| Spesa | Dove |
|---|---|
| Differenza per coppia, mese, giorno e ora, con ricarico 0,01% e chiusura 16:55 | `carica`: `spese.differenza` a ogni minuto; usata in `simula` all'ora in cui si compra |
| Scarto a mercato, a stop e per l'esecuzione dei limiti | `carica`: `spese.scarto`; usato in `simula` |
| Differenza e scarto per 3 (orari fissi, ±5 minuti) | `finestre` in `carica` |
| Banche centrali per 3 (±5 minuti, coppie con quella valuta) | `finestre` con `banche_centrali.csv` |
| Interessi della notte, tripla, margini | `notti`: `spese.notte` per ogni notte attraversata, senza 25/12 e 1/1 |
| Niente acquisti a limite fra 16:55 e 18:00 | `compra_ok` in `carica`, usato in `simula` (acquisto e chiusura a limite di chi ha venduto) |
| Protezione prima dell'obiettivo; nel minuto di entrata solo protezione; apertura oltre la protezione | `simula` |
| Lira turca, 20 punti in più | `notti`, colonna a parte |
