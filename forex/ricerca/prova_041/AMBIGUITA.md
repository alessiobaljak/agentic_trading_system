# Prova 041: ambiguità chiuse prima di ogni rendimento

Scritto il 1° gennaio 2027 alle 18:12 UTC, prima di qualunque calcolo di guadagno. Regole al commit ddf4b766. Nessuna cambia la domanda.

## Letture scelte
1. **Giorni e tendenza**: storia dal 2015; la tendenza di una giornata viene dagli ultimi due giorni validi (almeno 60 minuti, lunedì-venerdì) PRIMA di quella giornata.
2. **Alla chiusura di una candela** vale la tendenza in vigore in quell'istante in avanti: per la candela che finisce alle 17:00 di New York è quella del giorno che comincia.
3. **Solo nel verso del primo schermo**: se al momento dell'entrata la tendenza del giorno non è più quella dell'attesa (candela delle 17:00 mancante, fine settimana), non si entra e l'attesa si annulla.
4. **Candele non valide**: fuori dalla serie. Le 5 candele dello stocastico e le "due candele prima" sono le ultime valide. I minuti di una candela non valida possono comunque riempire l'ordine già in attesa o toccare la protezione.
5. **Ordine alla chiusura di una candela**: prima l'annullamento, poi il nuovo livello, poi (se non c'è attesa) l'apertura; la stessa candela può annullare un'attesa e aprirne una opposta.
6. **Candele che contano**: aprono un'attesa solo le candele dal 1° gennaio 2016 (il 2015 dà solo storia).
7. **Incasso**: vale anche per la candela d'entrata, se chiude con lo stocastico già oltre la soglia.
8. **Vendita, prezzo d'acquisto**: dove la regola dice "massimo × (1 + differenza)" per toccare protezione o pareggio, la differenza è quella di quel minuto (per 3 nelle finestre delle notizie). La "differenza dell'entrata" che fissa il livello S è quella di tabella, senza il per 3.
9. **Notizie per 3**: la differenza si paga una volta sola per giro (all'entrata di chi compra, all'uscita di chi vende); lo scarto a ogni ordine. In ciascuna esecuzione il per 3 si applica a quello che quella esecuzione paga. Le finestre valgono per tutte le coppie, comprese quelle di tutte le banche centrali del file. Finestra: fino a 5 minuti prima e dopo, estremi compresi.
10. **Pareggio**: la protezione passa al prezzo d'entrata (quello scritto nella regola, senza altro) dal minuto dopo.
11. **Tendenza girata**: uscita al primo prezzo dalle 18:00 di New York di quel giorno; di venerdì dalle 18:00 di domenica. Fra le 17 e le 18 la protezione resta attiva. La protezione di chi ha venduto resta attiva anche nella fascia 16:55-18:00 (la regola vieta solo le entrate).
12. **Nello stesso minuto** di un'uscita a mercato e della protezione vale la protezione.
13. **Limiti**: conto = quello delle 17:00 del giorno prima; si sommano i valori in dollari di apertura delle posizioni aperte; una posizione che esce nello stesso minuto di un'entrata conta ancora aperta. Controllo letterale: dopo una discesa del conto anche la sesta posizione su una valuta può essere rifiutata.
14. **Entrata saltata**: l'attesa si annulla; può riaprirsi dalla chiusura della candela in corso.
15. **Valore a fine giornata**: ultimo prezzo prima delle 17:00; per chi ha venduto il prezzo per (1 + differenza di tabella dell'ora di entrata), così la spesa si vede dal giorno dell'entrata.
16. **31 dicembre 2024**: si chiude all'ultimo prezzo prima delle 17:00 di New York; dopo non si entra.
17. **Coppia da sola**: posizione 1 volta il conto. Gli Sharpe per la sua probabilità sono quelli di tutte le 48 coppie per le tre versioni (144).
18. **Quota per valuta**: metà del guadagno di ogni operazione a ciascuna delle due valute.
19. **15 gennaio 2015**: calcolo a parte con dati 2014-2015; differenze di gennaio 2016 (lo fa già `spese.differenza`). `tassi.csv` comincia il 28 dicembre 2015: per le notti del 2015 si usano i primi tassi disponibili.
20. **Lira**: sulle 48, chi è comprato di USDTRY o EURTRY (cioè venduto in lire) paga 20 punti l'anno in più per notte.

21. (18:13 UTC, prima di ogni rendimento) Il limite per valuta ferma solo un'entrata che fa crescere l'esposizione di una valuta oltre 1,5 volte; un'entrata che la riduce non si salta.

## Dove sta ogni spesa del metodo (`forex/README.md`) nel calcolo (`forex/ricerca/prova_041/motore.py`)
| Spesa o vincolo | Dove |
|---|---|
| Differenza acquisto-vendita (misurata, per coppia, mese, giorno, ora) | `spese.differenza` su ogni minuto; pagata da chi compra (entrata dell'acquisto, uscita della vendita) |
| Allargamento 16:55-17:00 | dentro `spese.differenza` |
| Ricarico 0,01% a giro | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto`, a ogni entrata e uscita |
| Notizie e salti: per 3 | finestre calcolate in `motore.py` (dati fissi e `banche_centrali.csv`) |
| Interessi della notte, con margine e notte tripla | `spese.notte`, una per ogni passaggio delle 17:00 |
| Lira, 20 punti in più | lettura separata sulle 48 |
| Dollaro di Singapore | già in `tassi.csv` |
| Contanti fermi | non contati |
| Ordine a stop: livello o apertura se ha saltato, più lo scarto | entrata e protezione |
| Niente acquisti in attesa 16:55-18:00 | nessuna entrata in quella fascia |
| Valuta del guadagno | cambio del giorno prima |
