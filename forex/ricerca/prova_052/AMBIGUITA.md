# Prova 52: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 09:16 UTC, con le regole al salvataggio c2f36927, prima di leggere qualunque prezzo per un conto.

## Letture scelte
1. **Orari** (Pechino è 8 ore avanti su Greenwich, senza ora legale): fotografia del dollaro alle 01:00 di Greenwich; entrata 01:20; uscita 08:30 (A e B), 02:20 (C). Il giorno di scambio è la data del cambio fissato.
2. **Prezzo alle 9:00 di Pechino**: chiusura dell'ultimo minuto cominciato fra le 00:30 e le 00:59 di Greenwich (il minuto delle 01:00 non è ancora finito). Se per il giorno del cambio fissato di oggi o di quello precedente manca, quella valuta si toglie dalla media; servono almeno 3 valute.
3. **Regressione**: minimi quadrati con costante sui 250 giorni di cambio fissato precedenti (oggi escluso), usando quelli con `v` e `D` validi, almeno 120. Soglie: mediana dei valori assoluti nei 250 giorni di cambio fissato precedenti, almeno 60 validi; serve strettamente maggiore. `s` o `v` uguali a zero: niente operazione. Senza `D` la versione A e la C non entrano; la B sì.
4. **Giorni fuori dal calendario** (25 dicembre, 1° gennaio, fine settimana): l'operazione, se i prezzi ci sono, si somma al giorno di calendario dopo.
5. **Entrata e uscita**: apertura del primo minuto da 01:20 a 01:25 compreso (altrimenti si salta); uscita all'apertura del primo minuto dall'ora fissata in poi. Se si passano le 17:00 di New York si contano le notti con `spese.notte`.
6. **Guadagno in dollari degli incroci**: la scheda dice «cambio del giorno prima»; con lo stesso cambio all'entrata e all'uscita il guadagno in frazione è quello del prezzo, senza correzione.
7. **Se una sola delle due coppie del gruppo ha i prezzi**, si apre solo quella, a 1,5 volte il conto.
8. **Quote delle altre letture**: le altre 10 coppie 0,5 volte ciascuna (massimo 5); le 12 coppie 5/12; coppia da sola 1 volta. Le altre letture e le coppie da sole si calcolano solo per la versione A. Nella probabilità: il gruppo conta le tre versioni; ogni coppia da sola i 12 Sharpe delle 12 coppie (come scritto nelle regole); le letture a 10 e a 12 coppie, che non decidono, contano una versione sola (la A), perché B e C non si calcolano lì.
9. **Verso**: nelle coppie con la valuta australiana o neozelandese davanti, «vendere» la valuta è vendere la coppia; in EURAUD, GBPAUD, EURNZD, GBPNZD è comprare la coppia.
10. **Il cambio fissato stesso** (9:15, cinque minuti prima dell'entrata) non è nelle ore con la spesa per 3 della scheda né è una riunione di banca centrale: l'entrata non si triplica per questo.
11. **Differenza doppia**: si raddoppia tutto il risultato di `spese.differenza` (commissione compresa); lo scarto resta com'è. È un conto a parte, non una versione.

## Dove sta ogni spesa della scheda
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita | `spese.differenza`, una volta per giro, all'ora in cui si compra (entrata se comprata, uscita se venduta) |
| Commissione 0,007% per giro | dentro `spese.differenza`, mai triplicata |
| Allargamento fra 16:55 e 17:00 di New York | dentro `spese.differenza` (qui non capita, salvo buchi) |
| Scarto di ogni ordine a mercato | `spese.scarto`, all'entrata e all'uscita (`motore.py`) |
| Notizie forti e salti, per 3 | `motore.forti`: 8:30, 10:00, 14:00 di New York; 12:00 di Londra; 7:00 di Londra dal 2020 e 9:30 prima; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; tutte le riunioni di tutte le banche di `banche_centrali.csv`; entro 5 minuti. Triplica la differenza di mercato (se è l'ora di acquisto) e lo scarto dell'ordine |
| Interessi della notte, notte tripla | `spese.notte`, solo se si passano le 17:00 di New York |
| Lira turca, ordini in attesa, protezioni e obiettivi, Singapore | non si applicano: niente lire, niente ordini in attesa, nessuna protezione |
| Leva | 1,5 volte per coppia del gruppo, al massimo 3; si scrive il massimo |
