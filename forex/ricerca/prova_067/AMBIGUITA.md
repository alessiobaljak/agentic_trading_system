# Prova 067: letture chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 10:13 UTC, prima di calcolare qualunque movimento di prezzo. Regole: `forex/ricerca/prova_067/REGOLE.md` (salvate in git, ultima versione salvata `3c583fc5`).

## Giorni e prezzi
1. "Primo prezzo dalle 9:00, entro le 9:30": apertura del primo minuto che comincia fra 00:00 (compreso) e 00:30 (escluso) di Greenwich. "Ultimo prezzo prima delle 15:00, dalle 14:30": chiusura dell'ultimo minuto che comincia fra 05:30 e 05:59.
2. La somma del blocco è la somma semplice dei movimenti dei giorni di festa feriali (il 1° gennaio non ha prezzi).
3. Blocco: giorni di fila non lavorativi in Giappone (fine settimana, feste del file, 31 dicembre, 1, 2, 3 gennaio) con almeno una festa feriale contata. Come nel conteggio delle regole, le feste si contano dal 1° gennaio 2016: il blocco che comincia il 31 dicembre 2015 è fuori; il rientro deve essere entro il 31 dicembre 2024.
4. Versione B: tutti e due i prezzi del segnale entro 30 minuti (ultimo minuto fra 14:30 e 14:59 di Tokyo dell'ultimo giorno lavorativo prima del blocco; fra 8:25 e 8:54 di Tokyo del rientro). La frase "il primo entro 30 minuti" si potrebbe leggere anche senza limite sul secondo: scelta la più severa, i casi saltati si contano.
5. I segnali usano i prezzi di vendita così come sono, senza tabella delle differenze, anche per la B la domenica sera.
6. Entrata: apertura del primo minuto fra le 9:00 e le 9:04 di Tokyo. Uscita: apertura del primo minuto dalle 14:50 di Tokyo (A, B) o dalle 16:50 di New York (C) in poi. "Uscita slittata" = più di 5 minuti di ritardo: si contano a parte.
7. Rientro il 25 dicembre (non è nel calendario): il guadagno si somma al giorno di calendario dopo. La notte del 25 dicembre non si conta.

## Conto
8. Guadagno in frazione del valore della posizione, convertito in dollari al cambio dell'uscita (dollari per unità della seconda valuta al momento dell'uscita diviso quello dell'entrata). Nel gruppo ogni coppia con lo yen pesa 0,5; le serie per coppia sono a 1 volta il conto.
9. Controllo sulle 21 coppie senza yen: le regole non dicono la quota. A 0,5 ciascuna sarebbero 10,5 volte il conto, oltre il massimo di 5: si usa la stessa esposizione totale del gruppo (3,5 volte divise per 21). Il confronto che conta è il guadagno medio per operazione, che non dipende dalla quota.
10. Probabilità per una coppia da sola: `sharpe_versioni` = gli Sharpe di tutte le coppie provate da sole (9 con lo yen e 21 di controllo, 30).
11. La scheda del mercato chiede di calcolare le regole su tutte le 48 coppie; le regole della prova fissano 9 coppie con lo yen e 21 di controllo, e si seguono quelle. Le altre 18 non si calcolano.

## Dove sta ogni spesa della scheda (`forex/README.md`), in `forex/ricerca/prova_067/calcola.py`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, una per giro, all'ora in cui si compra | funzione `ordine` e `operazione`: `spese.differenza` all'istante dell'entrata se si compra, dell'uscita se si era venduto |
| Commissione 0,007% a giro | già dentro `spese.differenza` |
| Allargamento 16:55-17:00 di New York | già dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto`, sui due ordini |
| Notizie forti: differenza di mercato e scarto per 3 | funzione `forte`: ore fisse della scheda (5 minuti) e decisioni di `forex/ricerca/banche_centrali.csv` (entro 5 minuti) |
| Interessi della notte | `spese.notte`, solo se l'uscita slitta oltre le 17:00 di New York; pagati e incassati separati |
| Lira turca più alta di 20 punti | non si applica: nessuna coppia con la lira |
| Singapore (tasso stimato) | dentro `spese.notte`, solo in caso di uscita rimandata |
| Ordini in attesa, protezioni, obiettivi | non ce ne sono |
| Interessi sui contanti fermi | non si contano |
| Guadagno in dollari | funzione `cambio` |
| Differenza doppia (informa) | colonna `netto_doppia` |
