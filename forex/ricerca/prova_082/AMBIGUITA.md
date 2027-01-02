# Prova 82: letture scelte e dove sta ogni spesa (2 gennaio 2027, fra le 13:52 e le 15:10 UTC)

Il terreno lascia libero quasi tutto; qui ci sono le letture che servivano per scrivere il programma.

## Letture
1. **Anni**: i dati passano solo da `anni_di_ricerca`, con gli anni `STORIA` (2013 fino a `FINE`). Il conto comincia il 1° gennaio 2016. Il 2013-2015 è stato usato come storia dei segnali e, nella ricerca, anche per vedere se una regola trovata sul 2016-2020 reggeva in anni diversi, con le spese di gennaio 2016 (il terreno dice che non sono misurate prima): quei numeri non giudicano niente.
2. **Candele di un'ora**, dall'inizio della settimana (domenica 17:00 di New York). Una candela vale con almeno 15 minuti; se ne manca una, l'ultimo prezzo vale al massimo per 3 ore, poi niente segnale.
3. **Ordine**: il segnale si conosce alla fine della candela, l'ordine parte al sesto minuto dell'ora dopo (così non cade mai sulle ore forti in punto) e si riempie al primo prezzo entro il trentacinquesimo; se manca si ritenta all'ora dopo. Questo vale anche per le uscite: un'uscita slittata resta aperta e paga le notti. Le uscite slittate si contano in `RISULTATI.md`.
4. **Posizione netta**: più gambe sulla stessa coppia si sommano e si ordina solo la differenza. Nessun ordine per differenze piccole (0,20 volte il conto sulle coppie col dollaro e con la corona, 0,10 sulle emergenti, 0,05 sugli incroci) e solo in multipli di 1.000 unità: è il minimo vero di un conto da 10.000 $.
5. **Leva**: la somma delle posizioni non passa 5 volte il conto quando si apre o si aumenta. Dopo una perdita può salire un poco sopra 5: il massimo raggiunto è scritto nei risultati.
6. **Prezzo di mezzo**: lo usa un solo segnale, quello della gamba G (emergenti), perché le sue finestre di 8 e 12 ore cominciano fra le 15 e le 23 di New York, quando il prezzo di vendita scende solo perché la differenza si allarga. È l'eccezione scritta nella scheda. Tutti gli altri segnali usano il prezzo di vendita e mai la tabella delle differenze.
7. **Giorno del conto**: dall'ultimo prezzo prima delle 17:00 di New York a quello del giorno dopo; un giorno fuori da `calendario()` si somma al giorno dopo.
8. **Perdita dentro il giorno**: ora per ora si prende per ogni coppia il punto peggiore dell'ora, tutti insieme: è un po' peggio del vero, perché i punti peggiori non cadono nello stesso minuto.

## Dove sta ogni spesa di `forex/README.md` (file `ricette.py`)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, commissione compresa, pagata intera da chi compra all'ora in cui compra | `spese_ore` → `spese.differenza`; in `_conto` solo quando la quantità sale |
| Scarto per ogni ordine, 0,002% o 0,01% con un'emergente | `spese_ore` → `spese.scarto`; in `_conto` su ogni ordine |
| Per 3 entro 5 minuti dalle ore forti e dalle riunioni (mai la commissione) | `forti` → passato a `spese.differenza` e moltiplicato sullo scarto |
| Interessi della notte col margine, notte tripla mercoledì o giovedì | `notti` → `spese.notte`, sull'ultima ora del giorno di scambio |
| Allargamento fra le 16:55 e le 17:00 | dentro `spese.differenza`; nessun ordine in quei minuti né nelle ore 17 e 18 |
| Guadagno nella seconda valuta riportato in dollari al cambio del momento | `dollari` e `_conto` |
| Lira turca: conto con l'interesse più alto di 20 punti per chi vende lire | `calcola(..., lira_extra=0.20)`, riportato in `RISULTATI.md` |
