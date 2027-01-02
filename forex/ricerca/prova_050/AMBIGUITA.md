# Prova 50: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 fra le 09:13 e le 09:20 UTC, prima di scrivere il programma e di vedere qualunque guadagno. Letti solo: le regole della prova,
`forex/README.md`, `forex/INCARICHI.md`, gli strumenti comuni, `conta.py` e le prime righe di `conteggio.csv` (conteggi, nessun guadagno).

## Ingressi e uscite
1. "Supera il massimo" e "scende sotto il minimo": stretto (più alto, più basso). "Tocca" della protezione: anche uguale.
2. Prezzo di chi compra: prezzo di vendita x (1 + differenza) x (1 + scarto); di chi vende: prezzo di vendita x (1 - scarto).
3. Due bordi nello stesso primo minuto: comprato a max(massimo, apertura) e venduto a min(minimo, apertura), con le spese (si segna come lato comprato).
4. Se il minuto dell'entrata tocca il bordo opposto, esce lì: a min(minimo, apertura) per chi ha comprato, a max(massimo, apertura) per chi ha venduto.
5. La protezione si guarda sui minuti prima dell'ora di uscita; all'ora di uscita si esce all'apertura del primo minuto disponibile.
6. Se dopo l'ingresso non c'è più nessun prezzo nei dati, si esce all'ultima chiusura (si conta quante volte).
7. Versione C: i 15 minuti di orologio cominciano non prima delle 8:30; la conferma si vede alla fine dei 15 minuti; si entra all'apertura del primo minuto
   presente entro 5 minuti (README, "Prezzo mancante"), che cominci prima delle 12:00. Se manca, la sessione è persa (conta solo la prima conferma).
   Oltre la soglia: stretto.
8. Versione C: i 10 giorni precedenti sono quelli di `dati.giorni` con data prima del giorno della sessione; finché non sono 10 (primi giorni del 2016) la
   sessione si salta.

## Conto
9. La serie è per giorno di scambio (17:00 di New York); i giorni fuori da `calendario()` si sommano al successivo. Ogni quota è sul conto del momento.
10. "Cambio del giorno prima": per le operazioni chiuse nello stesso giorno di scambio entrata e uscita hanno lo stesso cambio e il rapporto è 1. Per quelle
    che passano la notte si usa `dati.guadagno` con il cambio del giorno prima di entrata e di uscita.
11. Operazioni rimaste aperte oltre le 17:00: valutate all'ultimo prezzo di vendita prima delle 17:00 (chi è venduto, con differenza sul riacquisto).
12. Letture: 28 (5/56 a posizione), altre 20 (5/40), tutte 48 (5/96), coppia da sola (0,5 per sessione). Per ogni lettura la probabilità conta le tre
    versioni della stessa lettura. Per la coppia da sola conta i 48 Sharpe delle 48 coppie della stessa versione, come dicono le regole.
13. Quota di ogni valuta: il netto di ogni operazione va metà a ciascuna delle due valute.
14. Perdita peggiore dentro il giorno: sulle chiusure dei minuti, rispetto alle 17:00 del giorno prima. Leva massima: posizioni aperte insieme x quota.
15. 15 gennaio 2015: minuti 2014-2015, spese di gennaio 2016 (`spese.differenza` lo fa da sé), nessuna riunione nel calendario per il 2015; se ci fosse
    una notte non si conta (i tassi partono dal 2016) e si segnala. Per la versione C i giorni precedenti si costruiscono dagli stessi minuti.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Nel calcolo |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `motore.py`, `spese.differenza` una volta per giro, all'ora dell'acquisto |
| Allargamento 16:55-17:00 di New York e commissione 0,007% per giro | dentro `spese.differenza` |
| Scarto di ogni ordine | `motore.py`, `spese.scarto` all'entrata e all'uscita |
| Notizie forti: differenza del mercato e scarto per 3 | `motore.py`, funzione `forti` |
| Interessi della notte (con notte tripla e margine) | `motore.py`, `spese.notte`, solo se l'operazione passa le 17:00 |
| Lira turca: interesse pagato più alto di 20 punti | `calcola.py`, conto in più per le letture con lira |
| Interessi sui contanti fermi | non si contano (README) |
| Differenza doppia (controllo) | `calcola.py`: tutta la differenza, commissione compresa, per 2 |

## Notizie forti
16. Le regole elencano 8:30 e 10:00 di New York, 7:00 (dal 2020), 9:30 (prima) e 12:00 di Londra, e le riunioni. `forex/README.md` aggiunge 14:00 di New York e
    13:45 (fino a giugno 2022) o 14:15 di Francoforte: si mettono anche queste (più spesa, lettura prudente).
17. Finestre: 5 minuti dall'ora (compreso l'inizio, escluso il quinto minuto) per le ore fisse; da 5 minuti prima a 5 dopo per le riunioni di
    `banche_centrali.csv`, applicate a tutte le coppie (prudente).
