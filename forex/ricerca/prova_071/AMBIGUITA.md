# Prova 071: ambiguità

## Chiuse dalla sessione principale
Aggiunta in fondo a `forex/ricerca/prova_071/REGOLE.md`, salvata in git prima di ogni prezzo (2 gennaio 2027). Alle 10:34 UTC la prova era ferma perché il terzo controllo, scritto male, falliva alla lettera (19,5 ore nelle settimane di festa).
* Controllo 3: nessun ordine prima della pubblicazione prevista, feste comprese, e almeno 40 ore dopo il venerdì ordinario. L'entrata resta il martedì.
* Rapporto del 21 marzo 2023: chiuso. Lutto del 5 dicembre 2018: vale come festa.
* Coppie da sole: nella probabilità contano tutte le 48.
* Una posizione dallo stesso lato non si tocca: la quantità si rimisura solo quando si riapre.

## Letture di chi calcola (fissate nel programma prima del primo rendimento, trascritte qui alle 10:42 UTC)
1. «Giorno senza mercato»: 25 dicembre, 1° gennaio, oppure nessuna delle otto coppie col dollaro ha un prezzo fra le 11:00 e le 11:30; si passa al giorno di scambio dopo (2 entrate spostate).
2. Prezzo dell'entrata: apertura del primo minuto dalle 11:00, entro 30 minuti. Se manca, la coppia resta com'era fino all'entrata seguente, anche se andava chiusa.
3. La prima entrata del 2016 è il 5 gennaio; prima il conto è fermo (il rapporto precedente si entrava nel 2015).
4. Alla sera del 31 dicembre 2024 si chiude tutto, con le spese di chiusura; quella notte non si conta.
5. Conto all'entrata, per misurare le nuove quantità: valore con le posizioni aperte ai prezzi delle 11:00.
6. Coppia da sola: comprata, venduta o ferma secondo il segno di (segnale della prima valuta meno segnale della seconda), 1 volta il conto. Con dati: 29 coppie su 48.
7. Interessi e margine: sul valore della posizione alla chiusura di ogni giorno.
8. Differenza doppia: tutta la differenza raddoppiata, commissione compresa. Registrata come controllo, non come versione, e non entra nel conto delle versioni.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove, in `forex/ricerca/prova_071/motore.py` |
|---|---|
| Differenza fra acquisto e vendita, commissione 0,007% a giro | `spese.differenza` (`D_ENTRATA`, `D_FINE`): una per giro, all'ora in cui si compra (entrata per chi compra, uscita per chi ha venduto) |
| Scarto di ogni ordine | `spese.scarto`, in `parti_di` (entrata) e `chiudi` (uscita) |
| Spesa per 3 con le notizie | nessun ordine cade in quelle ore: alle 11:00 di New York non ce ne sono; 0 ordini entro 5 minuti da una riunione di `forex/ricerca/banche_centrali.csv` |
| Interessi della notte e margine (0,75% e 2% per il peso), notte tripla | `spese.notte`, ciclo «notte delle 17:00»; margine separato dalla media dei due versi |
| Lira turca | non si applica: la lira non è fra le valute |
| Guadagno in dollari | cambio del momento: `Q_ENTRATA`, `Q_CHIUSURA` |
| Prezzo di vendita | chi compra paga prezzo per (1 + differenza + scarto), chi vende riceve prezzo per (1 - scarto) |
